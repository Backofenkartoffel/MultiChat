# Baut MultiChat-Setup.exe: das Programm in einer Datei, mit der MultiChat.exe darin, die installiert wird. Aufruf ueber bauen.ps1
from pathlib import Path

HERE = Path(SPECPATH)
LOOK = {"console": False, "upx": False, "icon": str(HERE / "icon.ico"), "version": str(HERE / "build" / "angaben.txt")}

a = Analysis([str(HERE / "server.py")], datas=[(str(HERE / "web"), "web"), (str(HERE / "obs"), "obs")])
pyz = PYZ(a.pure)
app = EXE(pyz, a.scripts, exclude_binaries=True, name="MultiChat", **LOOK)  # braucht _internal daneben, siehe installer.py
setup = EXE(pyz, a.scripts, a.binaries, a.datas, [("app\\MultiChat.exe", app.name, "DATA")], name="MultiChat-Setup", **LOOK)
