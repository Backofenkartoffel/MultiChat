"""Installations-Assistent (nur Windows): installieren, reparieren, OBS Tools dazu oder weg, entfernen.

Das Fenster zeigt web/setup.html, die Arbeit macht installer.py. Updates aus der App laufen ohne ihn, siehe installer.handle.
"""
import ctypes
import json
import re
import subprocess
import sys
import threading
import time
import urllib.request
from ctypes import wintypes
from pathlib import Path

import ablage
import installer
import obs
import sprache
from sprache import tr

WEB = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "web"


class Bridge:
    """Was die Seite aufrufen darf."""

    def __init__(self, port, page):
        self._closed = False
        self._port, self._page, self._window = port, page, None
        self._steps, self._busy, self._error, self._shown = [], False, "", False

    def info(self, lang=""):
        self._shown = True
        if lang in sprache.LANGS:
            sprache.lang = lang
        have, reason = installer.installed_version(), ""
        try:
            obs.check()
        except OSError as e:
            reason = str(e)
        old, new = have or (0,), installer._version(installer.VERSION)
        return {"lang": sprache.lang, "texts": sprache.EN if sprache.lang == "en" else {}, "version": installer.VERSION, "page": self._page,
                "installed": ".".join(map(str, have)) if have else "", "compare": (new > old) - (new < old),
                "folder": str(installer.home()), "obs": not reason, "obs_reason": reason, "tools": obs.installed()}

    def run(self, action, options=None):
        if self._busy:
            return False
        o = options or {}
        jobs = {"install": lambda: self._install(bool(o.get("tools")), bool(o.get("desktop")), bool(o.get("app", True)), o.get("folder")),
                "repair": lambda: self._install(obs.installed(), None, True),
                "tools": lambda: self._step(tr("OBS Tools installieren"), obs.install),
                "no_tools": lambda: self._step(tr("OBS Tools entfernen"), obs.remove),
                "remove": lambda: self._remove(bool(o.get("data")))}
        if action not in jobs:
            return False
        self._steps, self._error, self._busy = [], "", True
        threading.Thread(target=self._work, args=(jobs[action],), daemon=True).start()
        return True

    def pick(self, folder):
        """Ordner aussuchen. Gibt den neuen zurueck oder den alten, wenn abgebrochen."""
        import webview
        start = Path(folder)
        while not start.is_dir() and start != start.parent:
            start = start.parent
        found = self._window.create_file_dialog(webview.FileDialog.FOLDER, directory=str(start))
        if not found:
            return folder
        found = Path(found if isinstance(found, str) else found[0])
        return str(found if found.name.lower() == "multichat" else found / "MultiChat")

    def state(self):
        return {"steps": self._steps, "busy": self._busy, "error": self._error}

    def close(self, start=False):
        if self._closed:  # ein zweiter Klick darf MultiChat nicht noch einmal starten
            return
        self._closed = True
        if start:
            installer._spawn([str(installer.home() / "MultiChat.exe"), "--sprache", sprache.lang])
            until = time.monotonic() + 12  # die Seite zeigt so lange, dass MultiChat startet. Sonst stuende ein paar Sekunden gar nichts da
            while time.monotonic() < until and not ready(self._port):
                time.sleep(0.2)
        self._window.hide()  # sofort weg, das Aufraeumen dahinter braucht einen Moment
        self._window.destroy()

    def _work(self, job):
        try:
            job()
        except (OSError, subprocess.SubprocessError) as e:
            self._error = str(e)
        self._busy = False

    def _step(self, text, run):
        self._steps = [*self._steps, {"text": text, "done": False}]
        run()
        self._steps = [*self._steps[:-1], {"text": text, "done": True}]

    def _install(self, tools, desktop, app, folder=None):
        """desktop None: Verknuepfungen so lassen, wie sie sind, und nur das Startmenue wiederherstellen."""
        if tools:
            obs.check()  # vor der ersten Aenderung
        target = installer.usable(folder) if folder else installer.home()
        self._step(tr("MultiChat installieren"), lambda: installer.install(target, False, self._port, links=False, show=False, register=True))
        if app:
            self._step(tr("Verknüpfungen anlegen"), lambda: installer.shortcuts(["Programs", "Desktop"] if desktop else ["Programs"]))
        if tools:
            self._step(tr("OBS Tools installieren"), obs.install)

    def _remove(self, data):
        self._step(tr("MultiChat beenden und entfernen"), lambda: installer.remove(self._port, data))


def german():
    return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x07


def mouse():
    """Wo die Maus gerade ist."""
    at = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(at))
    return at


def center(window):
    """Mitten auf den Bildschirm, auf dem die Maus ist. Von selbst setzt Windows das Fenster jedes Mal an eine andere Stelle."""
    user = ctypes.windll.user32
    user.MonitorFromPoint.argtypes, user.MonitorFromPoint.restype = [wintypes.POINT, wintypes.DWORD], wintypes.HMONITOR
    user.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.c_void_p]
    info = (wintypes.DWORD * 10)(40)  # Laenge, ganzer Bildschirm, Flaeche ohne Taskleiste, Merkmale
    handle, box = wintypes.HWND(window.native.Handle.ToInt64()), wintypes.RECT()
    if user.GetMonitorInfoW(user.MonitorFromPoint(mouse(), 2), ctypes.byref(info)) and user.GetWindowRect(handle, ctypes.byref(box)):
        left, top, right, bottom = (ctypes.c_long(v).value for v in info[5:9])
        user.SetWindowPos(handle, None, (left + right - box.right + box.left) // 2, (top + bottom - box.bottom + box.top) // 2, 0, 0, 0x15)  # nur verschieben


def show(port, page=""):
    """Zeigt den Assistenten bis zum Schliessen. False, wenn das Fenster gar nicht erst aufging."""
    import webview
    sprache.lang = "de" if german() else "en"
    bridge = Bridge(port, page)
    bridge._window = webview.create_window("MultiChat Setup", html=(WEB / "setup.html").read_text("utf-8"), js_api=bridge,
                                           width=640, height=670, resizable=False, background_color="#000000")

    def closing():
        return not bridge._busy  # mitten in der Arbeit nicht schliessen
    bridge._window.events.closing += closing
    bridge._window.events.before_show += center
    try:
        webview.start(gui="edgechromium")
    except Exception as e:  # meist fehlt WebView2
        print("Assistent:", e)
    return bridge._shown


accent, moves = "#a970ff", None


def adopt(folder):
    """Sprache, Akzentfarbe und ob sich etwas bewegen soll: aus den gespeicherten Einstellungen fuer das Ladefenster uebernehmen."""
    global accent, moves
    try:
        raw = json.loads((Path(folder) / "daten.json").read_text("utf-8"))
        cfg = json.loads(ablage.unlock(raw["daten"]))["cfg"]
        moves = cfg.get("anim") if isinstance(cfg.get("anim"), bool) else None
        if cfg.get("lang") in sprache.LANGS:
            sprache.lang = cfg["lang"]
        if re.fullmatch(r"#[0-9a-f]{6}", str(cfg.get("accent"))):
            accent = cfg["accent"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print("Einstellungen nicht lesbar:", e)  # dann bleibt es bei den Vorgaben


def ready(port):
    """Antwortet das neue MultiChat schon?"""
    try:
        with urllib.request.urlopen(f"http://localhost:{port}/api/status", timeout=1) as r:
            return json.load(r).get("version") == installer.VERSION
    except (OSError, ValueError):
        return False


def with_progress(port, text, job):
    """Fuehrt job aus und zeigt dabei ein kleines Fenster mit Logo und Ladebalken, bis MultiChat wieder da ist."""
    import webview
    state, failed = {"part": 0.0, "started": False}, []

    def tick(part):
        state["part"] = part

    def work(window=None):
        state["started"] = True
        begin = time.monotonic()
        try:
            job()
        except (OSError, subprocess.SubprocessError) as e:
            failed.append(e)
        while window and not failed:  # der Rest des Balkens gehoert dem Start der App
            waited = time.monotonic() - begin
            if ready(port) and waited > 1.5 or waited > 25:
                break
            tick(min(.98, state["part"] + .02))
            time.sleep(.2)
        state["done"] = True

    def run(window):
        window.evaluate_js(f"show({json.dumps(text)}, {json.dumps(tr('Gleich geht es weiter.'))}, {json.dumps(accent)}, {json.dumps(moves)})")
        threading.Thread(target=work, args=(window,), daemon=True).start()
        while not state.get("done"):
            window.evaluate_js(f"progress({state['part']:.3f})")
            time.sleep(.1)
        if not failed:
            window.evaluate_js("progress(1)")
            time.sleep(.35)
        window.destroy()

    installer.progress = tick
    try:
        window = webview.create_window("MultiChat", html=(WEB / "laden.html").read_text("utf-8"), width=340, height=260, resizable=False,
                                       frameless=True, easy_drag=True, on_top=True, background_color="#14161a")
        window.events.closing += lambda: bool(state.get("done"))
        window.events.before_show += center
        webview.start(run, window, gui="edgechromium")
    except Exception as e:  # meist fehlt WebView2, dann eben ohne Fenster
        print("Ladefenster:", e)
    if not state["started"]:
        work()
    while not state.get("done"):  # Fenster vorzeitig weg: die Arbeit trotzdem zu Ende bringen
        time.sleep(.1)
    if failed:
        raise failed[0]


def from_copy(page):
    """Das installierte Programm kann sich nicht selbst ersetzen oder loeschen, darum laeuft der Assistent dann aus einer Kopie."""
    installer._spawn([str(installer.clone()), "--seite", page])
