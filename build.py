"""Build a Windows launcher with embedded editable Python sources. No installer."""
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

from PIL import Image


def build():
    root = Path(__file__).resolve().parent
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        exe = Path(tmp) / "JCW-STL.exe"
        icon=Path(tmp)/'jc-display.ico'
        with Image.open(root/'jc-display.png') as artwork:
            artwork.convert('RGBA').save(icon,sizes=[(s,s) for s in (16,24,32,48,64,96,128,256)])
        subprocess.run([str(compiler),"/nologo","/target:winexe","/codepage:65001",
                        "/optimize+","/reference:System.Windows.Forms.dll",
                        "/win32icon:"+str(icon),"/out:"+str(exe),str(root/"Launcher.cs")],check=True)
        with zipfile.ZipFile(exe,"a",zipfile.ZIP_DEFLATED) as app:
            for name in ("jc_theme.py","jc_i18n.py","__main__.py","inspect_stl.py","viewer.py","LICENSE","jc_brand.py","jc-display.png"):
                app.write(root/name,name)
        with zipfile.ZipFile(exe) as app:
            if app.testzip():
                raise ValueError("Embedded source verification failed")
        exe.replace(root/"JCW-STL.exe")


if __name__ == "__main__":
    build()
