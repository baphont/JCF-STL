[繁體中文（台灣）](README.zh-TW.md) · **English (US)** · [日本語](README.ja-JP.md)

<img src="docs/jc-work.svg" alt="JC.WORK" width="175">

# JCW-STL｜JC.WORK

STL mesh inspector for Windows

The app follows your system display language. It supports Traditional Chinese (Taiwan), US English, and Japanese. Other languages default to English.

This [JC.WORK](https://link.jc-factory.net/) desktop tool was formerly called JCF-STL. Drop one or more STL files into the window to locate mesh problems in two projections or a rotatable wireframe. Files stay local and the originals remain unchanged.

**[Download JCW-STL.exe](https://github.com/baphont/JCW-STL/raw/refs/heads/main/downloads/JCW-STL.exe)** · v1.2.0 · [SHA-256](downloads/SHA256SUMS.txt)

The launcher contains the app code. It needs an existing Python environment with the listed dependencies. See [Setup](#setup).

[Release history](https://github.com/baphont/JCW-STL/releases) · [Credits](CREDITS.md) · [Support the author](https://link.jc-factory.net/)

## Window controls

Drag the empty space at the top to move the window. Double-click there to maximize or restore it, or right-click for the window menu. Use × to close the app and the buttons at the bottom left to change themes.

| Dark · Original | Light · Hojicha |
| --- | --- |
| ![JCW-STL dark](docs/en-US/preview.png) | ![JCW-STL light](docs/en-US/preview-light.png) |

The demo gear has **two holes and 24 open edges**. A hole may have many edges, so the count alone cannot tell you how many holes need attention.

## Setup

Use Python 3.11 or later. Open PowerShell in the extracted source folder and run these commands to create a virtual environment, generate the sample gear, and inspect it.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe . demo-gear.stl
```

To start with an empty window, run `.\.venv\Scripts\python.exe .`. You can also start `JCW-STL.exe` directly or drop files onto it.

The launcher checks `JCW_STL_PYTHON`, the legacy `JCF_STL_PYTHON` variable, a sibling `.venv\Scripts\pythonw.exe`, and the standard FreeCAD 1.1 installation. If you use an environment variable, set it to the full path of a compatible Python executable.

## Inspect a model

- Select a file in the top menu. Recheck it to reload the original. Use the copy button to copy a text report.
- Pick a result with a nonzero count, then move to the next or previous location. A purple circle marks the current target.
- In the two-view layout, drag to pan, scroll to zoom, and double-click to reset. In 3D mode, drag to rotate and right-drag to pan. The projection includes back faces and interior walls.

## Read the results

- **Red** marks open edges, non-manifold edges or vertices, conflicting face winding, duplicate faces, near-zero areas, and detected self-intersections. Duplicate and winding counts include all affected faces.
- **Orange** marks potentially reversed closed shells and slivers with a longest-edge to altitude ratio above 1,000. A reversed shell may represent an intentional cavity.
- Coordinates are interpreted in mm. Only exactly coincident vertices are merged. The area threshold is 1e-12 mm². Check wall thickness, tolerances, toolpaths, and strength separately.
- Intersection testing uses bounding boxes and separating axes. Ordinary contact along shared edges or vertices is excluded. Tiny gaps, nearly coplanar faces, and rounding can affect the results. The app flags incomplete scans if the candidate limit is reached.
- Files are limited to 220 MB and one million faces each. Available memory may impose a lower limit. Each file runs in a separate worker, so an error in one file does not stop the queue. Temporary results are cleared on normal exit.

## Test and build

```powershell
.\.venv\Scripts\python.exe test_mesh.py
.\.venv\Scripts\python.exe build.py
```

The Windows build uses the 64-bit .NET Framework 4 C# compiler to build `Launcher.cs`, then appends the Python application. The entry point is `__main__.py`. Mesh checks and drawing live in `inspect_stl.py` and `viewer.py`.

[Report an issue](https://github.com/baphont/JCW-STL/issues) with the version, expected result, and a minimal model you can share publicly. Keep customer designs private.

[MIT license](LICENSE) · [References and dependency licenses](CREDITS.md)

The MIT license excludes JC.WORK brand artwork.
