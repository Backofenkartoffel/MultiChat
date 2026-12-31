"""Installieren, Aktualisieren und Entfernen von MultiChat (nur Windows).

Installiert ist MultiChat ein Ordner: MultiChat.exe und daneben _internal mit Python und den Seiten, damit sich beim Start
nichts entpacken muss. MultiChat-Setup.exe ist dasselbe Programm in einer Datei, mit dieser MultiChat.exe darin (windows.spec).
"""
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import obs
import popout
import sprache
import verknuepfung
from sprache import tr
from version import DOWNLOAD, LATEST, REPO, VERSION

ASSET = "MultiChat-Setup.exe"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MultiChat"
MAX_SIZE = 200_000_000
INNER = "_internal"
HALF = ("MultiChat.neu", INNER + ".neu", INNER + ".alt")  # Reste einer abgebrochenen Installation


def frozen():
    return bool(getattr(sys, "frozen", False))


def default_dir():
    return Path(os.environ["LOCALAPPDATA"]) / "Programs" / "MultiChat"


def home():
    """Ordner der installierten App, sonst der uebliche. Im Assistenten kann man einen anderen waehlen."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as k:
            found = Path(winreg.QueryValueEx(k, "InstallLocation")[0])
        if (found / "MultiChat.exe").is_file():
            return found
    except OSError:
        pass
    return default_dir()


def usable(folder):
    """Prueft einen ausgesuchten Ordner und legt ihn an. MultiChat muss dort ohne Administratorrechte schreiben koennen."""
    folder = Path(str(folder).strip().strip('"'))
    if not folder.is_absolute():
        raise OSError(tr("Bitte einen vollständigen Ordner angeben, zum Beispiel D:\\Programme\\MultiChat."))
    if folder.name.lower() != "multichat":  # eigener Unterordner, damit nichts zwischen fremden Dateien liegt
        folder /= "MultiChat"
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=folder):
            pass
    except OSError:
        raise OSError(tr("In diesen Ordner darf MultiChat nicht schreiben: {0}\n\nNimm bitte einen anderen, zum Beispiel den vorgeschlagenen.", folder))
    return folder


def message(text, error=False):
    ctypes.windll.user32.MessageBoxW(None, text, "MultiChat", 0x40010 if error else 0x40040)


def _spawn(args):
    # Ohne RESET_ENVIRONMENT wuerde die neue EXE die entpackten Dateien der alten benutzen.
    env = {k: v for k, v in os.environ.items() if not k.startswith("_PYI")}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    subprocess.Popen(args, env=env, cwd=tempfile.gettempdir(), close_fds=True)


# ---------- Updates ----------

def _get(url, timeout=20):
    return urllib.request.urlopen(urllib.request.Request(
        url, headers={"User-Agent": "MultiChat", "Accept": "application/vnd.github+json"}), timeout=timeout)


def _version(text):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", str(text))
    return tuple(map(int, m.groups())) if m else None


def find_update():
    """Neueste Version auf GitHub, oder None wenn diese hier aktuell ist."""
    try:
        with _get(LATEST) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise OSError(tr("GitHub antwortet mit Fehler {0}", e.code))
    new = _version(d.get("tag_name"))
    if not new or new <= _version(VERSION):
        return None
    for a in d.get("assets", []):
        url, digest = str(a.get("browser_download_url")), str(a.get("digest"))
        if (a.get("name") == ASSET and re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
                and re.fullmatch(DOWNLOAD, url)):
            return {"version": ".".join(map(str, new)), "url": url, "sha256": digest[7:]}
    return None


def start_update(update, show=True):
    """Laedt die neue Version, prueft sie und startet deren Setup. Danach muss sich die App beenden."""
    if not getattr(sys, "frozen", False):
        raise OSError(tr("Updates gehen nur in der EXE. Im Quellcode bitte 'git pull' benutzen."))
    path = Path(tempfile.mkdtemp(prefix=COPY)) / ASSET  # raeumt tidy() beim naechsten Start weg
    h, size = hashlib.sha256(), 0
    try:
        with _get(update["url"], 60) as r, open(path, "wb") as f:
            while chunk := r.read(1 << 16):
                size += len(chunk)
                if size > MAX_SIZE:
                    raise OSError(tr("Update-Datei ist unerwartet groß"))
                h.update(chunk)
                f.write(chunk)
        if h.hexdigest() != update["sha256"]:
            raise OSError(tr("Update-Datei ist beschädigt und wurde verworfen"))
    except Exception:
        shutil.rmtree(path.parent, ignore_errors=True)
        raise
    _spawn([str(path), "--install", "--update", "--ziel", str(Path(sys.executable).parent),
            "--sprache", sprache.lang, *([] if show else ["--still"])])


# ---------- Installation ----------

def shortcuts(where):
    verknuepfung.create(where, home() / "MultiChat.exe")


def _quit_running(port):
    """Bittet eine laufende App, sich zu beenden."""
    try:
        urllib.request.urlopen(urllib.request.Request(
            f"http://localhost:{port}/api/quit", data=b"{}", headers={"X-MultiChat": "1"}), timeout=5).read()
    except OSError:
        pass


progress = lambda part: None  # setzt assistent.with_progress(): 0 bis 1 fuer den Ladebalken


def _own():
    """Woraus dieses Programm besteht: MultiChat.exe und der Ordner mit dem Rest."""
    inner = Path(sys._MEIPASS)
    packed = inner / "app" / "MultiChat.exe"  # nur im Setup
    return packed if packed.is_file() else Path(sys.executable), inner


def _copy(exe, inner, to_exe, to_inner, end):
    """Kopiert das Programm in Stuecken und meldet den Fortschritt bis end."""
    _drop(to_inner)
    files = [(exe, to_exe)]
    for folder, folders, names in os.walk(inner):
        if Path(folder) == Path(inner):
            folders[:] = [f for f in folders if f != "app"]
        files += [(Path(folder) / n, to_inner / Path(folder).relative_to(inner) / n) for n in names]
    size, done = max(1, sum(a.stat().st_size for a, _ in files)), 0
    for src, dst in files:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(src, "rb") as a, open(dst, "wb") as b:
            while chunk := a.read(1 << 20):
                b.write(chunk)
                done += len(chunk)
                progress(end * done / size)


def _swap(target):
    """Setzt die fertig kopierte Fassung an die Stelle der alten. PermissionError, solange die alte noch laeuft: dann bleibt alles, wie es war."""
    exe, inner = target / "MultiChat.exe", target / INNER
    new_exe, new, old = (target / n for n in HALF)
    if exe.exists():
        with open(exe, "r+b"):  # gesperrt, solange sie laeuft
            pass
    _drop(old)
    had = inner.is_dir()
    if had:
        os.replace(inner, old)
    try:
        os.replace(new, inner)
        try:
            os.replace(new_exe, exe)
        except OSError:
            os.replace(inner, new)
            raise
    except OSError:
        if had:
            os.replace(old, inner)
        raise
    shutil.rmtree(old, ignore_errors=True)


def _register(target):
    """Traegt MultiChat in die Liste der Apps von Windows ein. InstallLocation liest auch das OBS-Plugin."""
    import winreg
    exe = target / "MultiChat.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as k:
        for name, value in (("DisplayName", "MultiChat"), ("DisplayVersion", VERSION),
                            ("Publisher", REPO.split("/")[0]), ("DisplayIcon", str(exe)),
                            ("InstallLocation", str(target)),
                            ("UninstallString", f'"{exe}" --uninstall'),
                            ("ModifyPath", f'"{exe}" --setup')):  # Windows-Einstellungen, Apps, "Aendern"
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)
        for name, value in (("NoModify", 0), ("NoRepair", 1)):  # Reparieren steckt hinter "Aendern"
            winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, value)


def install(target, update, port, links=True, show=True, register=False):
    """register: in Windows eintragen, auch wenn dort bisher nichts installiert war."""
    target = Path(target) if target else home()
    exe = target / "MultiChat.exe"
    target.mkdir(parents=True, exist_ok=True)
    _copy(*_own(), target / HALF[0], target / HALF[1], .4)
    _quit_running(port)
    for attempt in range(60):  # die alte EXE ist gesperrt, bis sie sich beendet hat
        try:
            _swap(target)
            break
        except PermissionError:
            _quit_running(port)  # das OBS-Plugin koennte sie inzwischen neu gestartet haben
            if attempt == 59:
                (target / HALF[0]).unlink(missing_ok=True)
                _drop(target / HALF[1])
                raise OSError(tr("MultiChat läuft noch. Bitte das Fenster schließen und Setup nochmal starten."))
            time.sleep(0.5)
    progress(.6)
    kept = default_dir()  # beim Entfernen behaltene Einstellungen und Anmeldungen, siehe remove()
    if not (target / "daten.json").exists() and (kept / "daten.json").is_file() and not (kept / "MultiChat.exe").exists():
        if (kept / popout.FOLDER).is_dir() and not (target / popout.FOLDER).exists():
            try:
                shutil.move(kept / popout.FOLDER, target / popout.FOLDER)
            except OSError as e:  # dann eben neu anmelden
                print("Popout-Anmeldung:", e)
        shutil.move(kept / "daten.json", target / "daten.json")
        try:
            kept.rmdir()  # nur wenn leer
        except OSError:
            pass
    if register or target.resolve() == home().resolve():
        _register(target)
        if links and not update:  # bei Updates geloeschte Verknuepfungen nicht wieder anlegen
            verknuepfung.create(verknuepfung.FOLDERS, exe)
    if show:  # sonst startet das OBS-Plugin MultiChat selbst wieder
        _spawn([str(exe)])


def installed_version():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as k:
            found = winreg.QueryValueEx(k, "DisplayVersion")[0]
        return _version(found) if (home() / "MultiChat.exe").is_file() else None
    except OSError:
        return None


def install_for_obs(port):
    """MultiChat-OBS-Setup.exe: das Plugin und, falls noetig, MultiChat selbst ohne Verknuepfungen."""
    obs.check()
    have = installed_version()
    if not have or have < _version(VERSION):
        install(None, False, port, links=False, show=False)
    obs.install()
    message(tr("Fertig. Starte OBS neu, dann erscheint MultiChat dort als eigenes Fenster.\n\nSpäter findest du es im Menü „Docks“."))


def remove(port, data):
    """Entfernt MultiChat und die OBS Tools. data: auch Einstellungen und Anmeldungen. Laeuft nie aus der installierten EXE."""
    import winreg
    target, usual = home(), default_dir()
    exe = target / "MultiChat.exe"
    _quit_running(port)
    for attempt in range(60):  # gesperrt, bis die App sich beendet hat
        try:
            exe.unlink(missing_ok=True)
            break
        except PermissionError:
            _quit_running(port)
            if attempt == 59:
                raise OSError(tr("MultiChat läuft noch. Bitte das Fenster schließen und Setup nochmal starten."))
            time.sleep(0.5)
    for name in (INNER, *HALF[1:]):
        _drop(target / name)
    verknuepfung.remove(exe)
    obs.remove()
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY)
    except FileNotFoundError:
        pass
    (target / HALF[0]).unlink(missing_ok=True)
    if data:  # auch, was von einer frueheren Installation im ueblichen Ordner liegt, ausser dort ist noch ein MultiChat
        for folder in {target, usual} if not (usual / "MultiChat.exe").exists() else {target}:
            _drop(folder / popout.FOLDER)
            for name in ("daten.json", "daten.tmp", "daten.unlesbar", "daten.json.vorher", "daten.unlesbar.vorher"):
                (folder / name).unlink(missing_ok=True)
    if (target / "daten.json").is_file() and target.resolve() != usual.resolve():  # dort sucht install() danach
        usual.mkdir(parents=True, exist_ok=True)
        shutil.move(target / "daten.json", usual / "daten.json")
        if (target / popout.FOLDER).is_dir():
            _drop(usual / popout.FOLDER)
            shutil.move(target / popout.FOLDER, usual / popout.FOLDER)
    for folder in (target, usual):
        try:
            folder.rmdir()  # nur wenn leer: fremde Dateien bleiben erhalten
        except OSError:
            pass


DATA = ("daten.json", "daten.unlesbar")


def _drop(folder):
    """Loescht einen Ordner. Browser und Programm geben ihre Dateien erst kurz nach dem Beenden frei."""
    for _ in range(20):
        if not folder.is_dir():
            return
        shutil.rmtree(folder, ignore_errors=True)
        time.sleep(0.25)


COPY = "multichat-setup-"


def clone():
    """Kopiert das installierte Programm in einen eigenen Ordner bei den temporaeren Dateien und gibt die neue EXE zurueck."""
    exe, inner = _own()
    folder = Path(tempfile.mkdtemp(prefix=COPY))
    shutil.copyfile(exe, folder / ASSET)
    shutil.copytree(inner, folder / INNER, ignore=lambda at, _: ["app"] if Path(at) == inner else [])
    return folder / ASSET


def tidy():
    """Raeumt alte Kopien aus clone() und geladene Updates weg. Laeuft eine noch, laesst sich ihr Ordner nicht umbenennen, dann bleibt sie ganz."""
    for p in Path(tempfile.gettempdir()).glob("multichat-*"):
        old = re.fullmatch(r"multichat-[a-z0-9_]{8}", p.name) and [x.name for x in p.glob("*")] == [ASSET]  # Updates bis 3.1.5
        if p.is_dir() and p != Path(sys.executable).parent and (old or p.name.startswith(COPY)):
            try:
                if not p.name.startswith(COPY + "weg-"):
                    p = p.replace(p.with_name(COPY + "weg-" + p.name[len(COPY):]))
                shutil.rmtree(p, ignore_errors=True)
            except OSError:
                pass


def start_move(folder):
    """Aus der laufenden App: Der Umzug laeuft in einer Kopie, weil eine laufende EXE sich nicht loeschen kann."""
    if not frozen() or Path(sys.executable).parent.resolve() != home().resolve():
        raise OSError(tr("Diese MultiChat.exe ist nicht installiert. Zum Umziehen den Ordner einfach selbst verschieben."))
    target = usable(folder)
    if target.resolve() == home().resolve():
        raise OSError(tr("MultiChat liegt schon in diesem Ordner."))
    _spawn([str(clone()), "--umzug", str(target), "--sprache", sprache.lang])


def move(folder, port):
    """Zieht mit Einstellungen und Anmeldungen um. Erst wenn am neuen Ort alles liegt, verschwindet das Alte."""
    old, target = home(), usable(folder)
    exe, new = old / "MultiChat.exe", target / "MultiChat.exe"
    made = []
    try:
        made += [new, target / INNER]
        _copy(exe, old / INNER, new, target / INNER, .4)
        for attempt in range(60):  # erst wenn die App zu ist, stehen ihre Daten fest
            _quit_running(port)
            try:
                with open(exe, "r+b"):
                    break
            except PermissionError:
                if attempt == 59:
                    raise OSError(tr("MultiChat läuft noch. Bitte das Fenster schließen und Setup nochmal starten."))
                time.sleep(0.5)
        progress(.5)
        for name in DATA:
            if (old / name).is_file():
                if (target / name).exists():  # von einer frueheren Installation dort
                    os.replace(target / name, target / (name + ".vorher"))
                shutil.copy2(old / name, target / name)
                made.append(target / name)
        if (old / popout.FOLDER).is_dir():
            _drop(target / popout.FOLDER)
            for attempt in range(20):
                try:
                    shutil.copytree(old / popout.FOLDER, target / popout.FOLDER, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*Cache*", "lockfile"))
                    break
                except (OSError, shutil.Error):  # der Browser gibt seine Dateien erst kurz nach dem Beenden frei
                    if attempt == 19:
                        raise OSError(tr("MultiChat läuft noch. Bitte das Fenster schließen und Setup nochmal starten."))
                    time.sleep(0.5)
        _register(target)
        verknuepfung.move(exe, new)
    except (OSError, subprocess.SubprocessError):
        for p in made:
            _drop(p) if p.is_dir() else p.unlink(missing_ok=True)
        if (old / popout.FOLDER).is_dir():
            _drop(target / popout.FOLDER)
        _register(old)
        _spawn([str(exe)])
        raise
    progress(.7)
    _spawn([str(new)])
    for name in (popout.FOLDER, INNER, *HALF[1:]):
        _drop(old / name)
    for p in (exe, *(old / n for n in (*DATA, "daten.tmp", "MultiChat.neu"))):
        try:
            p.unlink(missing_ok=True)
        except OSError:
            pass  # bleibt liegen, stoert aber nicht mehr
    try:
        old.rmdir()  # nur wenn leer
    except OSError:
        pass


def handle(argv, port):
    """Fuehrt Setup-Aufgaben aus. True, wenn die App danach nicht starten soll."""
    if not getattr(sys, "frozen", False):
        return False
    is_setup = Path(sys.executable).stem.lower().startswith(("multichat-setup", "multichat-obs-setup"))
    if not is_setup and not {"--install", "--uninstall", "--setup", "--nur-obs"} & set(argv):
        return False
    try:
        import assistent
        if is_setup:
            sprache.lang = argv[argv.index("--sprache") + 1] if "--sprache" in argv else "de" if assistent.german() else "en"
        for_obs = Path(sys.executable).stem.lower().startswith("multichat-obs-setup")
        if "--nur-obs" in argv:
            install_for_obs(port)
        elif "--umzug" in argv:
            folder = argv[argv.index("--umzug") + 1]
            assistent.adopt(home())
            assistent.with_progress(port, tr("MultiChat zieht um"), lambda: move(folder, port))
        elif not is_setup and "--install" not in argv:  # aus den Windows-Einstellungen
            assistent.from_copy("remove" if "--uninstall" in argv else "manage")
        elif "--install" not in argv:
            page = argv[argv.index("--seite") + 1] if "--seite" in argv else "obs" if for_obs else ""
            if not assistent.show(port, page):  # kein Fenster moeglich: wie frueher ohne Fragen
                if page in ("remove", "manage"):
                    raise OSError(tr("Meist fehlt die Microsoft Edge WebView2-Laufzeit."))
                install_for_obs(port) if for_obs else install(None, False, port)
        else:  # Updates aus der App laufen ohne Fragen
            target = argv[argv.index("--ziel") + 1] if "--ziel" in argv else None
            show, update = "--still" not in argv, "--update" in argv
            if show and update:
                assistent.adopt(target or home())
                assistent.with_progress(port, tr("MultiChat wird auf {0} aktualisiert", VERSION), lambda: install(target, True, port))
            else:
                install(target, update, port, show=show)
    except (OSError, IndexError, subprocess.SubprocessError) as e:
        message(tr("Das hat nicht geklappt: {0}", e), error=True)
    return True
