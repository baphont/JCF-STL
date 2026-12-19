"""Build a standalone Windows directory with PyInstaller 6 and the app requirements."""
from pathlib import Path
import argparse
import re
import subprocess
import sys
import tempfile

from PIL import Image


def build(dest):
    root = Path(__file__).resolve().parent
    version = "1.3.3.0"
    number = tuple(map(int, version.split(".")))
    with tempfile.TemporaryDirectory(prefix="jcw-stl-build-") as scratch:
        icon = Path(scratch) / "app.ico"
        with Image.open(root / "jc-display.png") as logo:
            logo.convert("RGBA").save(icon, sizes=[(x, x) for x in (16, 24, 32, 48, 64, 128, 256)])
        resource = Path(scratch) / "version.txt"
        resource.write_text(f"""
VSVersionInfo(
    ffi=FixedFileInfo(filevers={number}, prodvers={number}, mask=63, flags=0,
                      OS=0x40004, fileType=1, subtype=0, date=(0,0)),
    kids=[StringFileInfo([StringTable('040904B0', [
        StringStruct('CompanyName', 'JC.WAAKU'),
        StringStruct('FileDescription', 'JCW-STL'),
        StringStruct('FileVersion', '{version}'),
        StringStruct('ProductName', 'JCW-STL'),
        StringStruct('ProductVersion', '{version}'),
        StringStruct('OriginalFilename', 'JCW-STL.exe')])]),
        VarFileInfo([VarStruct('Translation', [1033,1200])])])
""", encoding="utf-8")
        subprocess.run([
            sys.executable, "-B", "-m", "PyInstaller", "--onedir", "--windowed",
            "--name", "JCW-STL", "--icon", str(icon), "--version-file", str(resource),
            "--workpath", scratch, "--specpath", scratch, "--distpath", str(dest.resolve()),
            "--add-data", str(root / "jc-display.png") + ";.",
            "--add-data", str(root / "fonts") + ";fonts",
            "--add-data", str(root / "LICENSE") + ";.",
            "--add-data", str(root / "CREDITS.md") + ";.",
            "--exclude-module", "tkinter", "--exclude-module", "matplotlib",
            "--log-level", "WARN", str(root / "__main__.py"),
        ], cwd=root, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    build(parser.parse_args().dist)
