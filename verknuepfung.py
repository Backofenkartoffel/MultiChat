"""Verknuepfungen im Startmenue und auf dem Desktop (nur Windows), direkt ueber die Schnittstelle von Windows."""
import ctypes
import os
from ctypes import wintypes
from pathlib import Path

NAME = "MultiChat.lnk"
FOLDERS = {"Programs": "{A77F5D77-2E2B-44C3-A6A2-ABA601054A51}", "Desktop": "{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}"}
SHELL_LINK, IID_LINK, IID_FILE = "{00021401-0000-0000-C000-000000000046}", "{000214F9-0000-0000-C000-000000000046}", "{0000010B-0000-0000-C000-000000000046}"

ole32 = ctypes.WinDLL("ole32")
ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]


def _guid(text):
    raw = (ctypes.c_byte * 16)()
    ole32.CLSIDFromString(ctypes.c_wchar_p(text), ctypes.byref(raw))
    return raw


def folder(name):
    """Startmenue ("Programs") oder "Desktop", auch wenn sie verschoben sind, zum Beispiel nach OneDrive."""
    out = ctypes.c_void_p()
    ctypes.OleDLL("shell32").SHGetKnownFolderPath(ctypes.byref(_guid(FOLDERS[name])), 0, None, ctypes.byref(out))
    try:
        return Path(ctypes.wstring_at(out.value))
    finally:
        ole32.CoTaskMemFree(out)


class _Link:
    """IShellLinkW und IPersistFile, angesprochen ueber die Nummer der Methode."""

    def __enter__(self):
        self.parts, self.started = [], ole32.CoInitializeEx(None, 2) in (0, 1)  # anders schon gestartet: geht trotzdem
        try:
            link = ctypes.c_void_p()
            ctypes.OleDLL("ole32").CoCreateInstance(ctypes.byref(_guid(SHELL_LINK)), None, 1, ctypes.byref(_guid(IID_LINK)), ctypes.byref(link))
            self.parts.append(link)
            file = ctypes.c_void_p()
            self._call(link, 0, ctypes.byref(_guid(IID_FILE)), ctypes.byref(file))
            self.parts.append(file)
        except OSError:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        for p in reversed(self.parts):
            ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(self._address(p, 2))(p)
        self.parts = []
        if self.started:
            ole32.CoUninitialize()
            self.started = False

    @staticmethod
    def _address(obj, number):
        table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
        return table[number]

    def _call(self, obj, number, *args):
        kinds = [ctypes.c_wchar_p if isinstance(a, str) else ctypes.c_int if isinstance(a, int) else ctypes.c_void_p for a in args]
        ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *kinds)(self._address(obj, number))(
            obj, *(a if isinstance(a, (str, int)) or a is None else ctypes.cast(a, ctypes.c_void_p) for a in args))

    def load(self, path):
        self._call(self.parts[1], 5, str(path), 0)

    def target(self):
        text = ctypes.create_unicode_buffer(1024)
        self._call(self.parts[0], 3, text, 1024, None, 4)  # 4: so, wie es drinsteht
        return text.value

    def point(self, exe):
        self._call(self.parts[0], 20, str(exe))
        self._call(self.parts[0], 9, str(Path(exe).parent))

    def describe(self, text):
        self._call(self.parts[0], 7, text)

    def save(self, path):
        self._call(self.parts[1], 6, str(path), 1)


def _same(a, b):
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b)) if a else False


def target(path):
    with _Link() as link:
        link.load(path)
        return link.target()


def create(where, exe):
    for name in where:
        with _Link() as link:
            link.point(exe)
            link.describe("Read and moderate Twitch and Kick chat")
            link.save(folder(name) / NAME)


def remove(exe):
    """Nur die eigenen: Zeigt eine auf ein anderes MultiChat, bleibt sie."""
    for name in FOLDERS:
        path = folder(name) / NAME
        if path.is_file() and _same(target(path), str(exe)):
            path.unlink()


def move(old, new):
    """Zeigt auf den neuen Ort, was vorher auf den alten zeigte. Geloeschte Verknuepfungen kommen nicht wieder."""
    for name in FOLDERS:
        path = folder(name) / NAME
        if path.is_file():
            with _Link() as link:
                link.load(path)
                if _same(link.target(), str(old)):
                    link.point(new)
                    link.save(path)
