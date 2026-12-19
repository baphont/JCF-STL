"""Build the standalone Windows program with a reusable local runtime."""
from pathlib import Path
import os
import tempfile
from build_portable import build
from package import pack, digest

if __name__ == '__main__':
    root=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='jcw-stl-') as temp:
        build(Path(temp))
        output=pack(Path(temp)/'JCW-STL',Path(os.environ.get('JC_DIST', root/'dist')),root/'jc-display.png','JCW-STL','1.3.3.0')
        output.with_name('SHA256SUMS.txt').write_text(digest(output)+'  JCW-STL.exe\n',encoding='ascii')
