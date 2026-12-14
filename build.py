"""Build a Windows launcher with embedded editable Python sources. No installer."""
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

from PIL import Image, ImageDraw


def build():
    root = Path(__file__).resolve().parent
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        exe = Path(tmp) / "JCF-STL.exe"
        icon = Path(tmp) / "cube.ico"
        image = Image.new("RGBA", (256, 256))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((0, 0, 255, 255), radius=56, fill="#24652f")
        for coords in [[(32,8),(54,20),(54,44),(32,56),(10,44),(10,20),(32,8)],
                       [(10,20),(32,32),(54,20)],[(32,32),(32,56)],[(10,20),(32,56),(54,20)]]:
            draw.line([(4*x,4*y) for x,y in coords], fill="#dcffe2", width=10, joint="curve")
        image.save(icon, sizes=[(16,16),(32,32),(48,48),(128,128),(256,256)])
        subprocess.run([str(compiler),"/nologo","/target:winexe","/codepage:65001",
                        "/optimize+","/reference:System.Windows.Forms.dll",
                        "/win32icon:"+str(icon),"/out:"+str(exe),str(root/"Launcher.cs")],check=True)
        with zipfile.ZipFile(exe,"a",zipfile.ZIP_DEFLATED) as app:
            for name in ("__main__.py","inspect_stl.py","viewer.py","LICENSE"):
                app.write(root/name,name)
        with zipfile.ZipFile(exe) as app:
            if app.testzip():
                raise ValueError("Embedded source verification failed")
        exe.replace(root/"JCF-STL.exe")


if __name__ == "__main__":
    build()
