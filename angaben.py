"""Schreibt die Angaben fuer den Reiter „Details“ der EXE (Hersteller, Version). Aufruf: python angaben.py <Zieldatei>"""
import sys

from version import REPO, VERSION

number = tuple(int(x) for x in VERSION.split(".")) + (0,)
texts = {"CompanyName": REPO.split("/")[0], "ProductName": "MultiChat", "FileDescription": "MultiChat", "FileVersion": VERSION, "ProductVersion": VERSION,
         "InternalName": "MultiChat", "OriginalFilename": "MultiChat-Setup.exe", "LegalCopyright": f"© 2026 {REPO.split('/')[0]}", "Comments": f"https://github.com/{REPO}"}
rows = ", ".join(f"StringStruct({k!r}, {v!r})" for k, v in texts.items())
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={number}, prodvers={number}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[StringFileInfo([StringTable('040704B0', [{rows}])]), VarFileInfo([VarStruct('Translation', [0x407, 1200])])])
""")
