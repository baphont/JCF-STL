# JCW-STL | Offline STL mesh inspection

JCW-STL checks one or more STL files offline and marks open edges, duplicate faces and intersecting triangles on each model. You can inspect each location to see what needs repair. The original files stay unchanged.

[繁體中文（台灣）](README.zh-TW.md) · **English (US)** · [日本語](README.ja-JP.md)

<img src="docs/jc-work.svg" alt="JC.WAAKU" width="175">

## Download and start

Windows x64 · v1.3.3　·　[JCW-STL.exe](https://github.com/baphont/JCW-STL/releases/download/v1.3.3/JCW-STL.exe)　·　[SHA-256](downloads/SHA256SUMS.txt)　·　[Download source ZIP](https://github.com/baphont/JCW-STL/archive/refs/heads/main.zip)

Open the Windows x64 EXE directly. It includes Python. The first launch after each download or update can take a moment while the app unpacks its files to `%LOCALAPPDATA%\JC.WORK\Runtime`. Later launches reuse those files.

At startup, the app uses your Windows display language. It supports Traditional Chinese, English and Japanese. Other languages default to English.

[Release history](https://github.com/baphont/JCW-STL/releases) · [Credits](CREDITS.md) · [Support the author](https://link.jc-factory.net/)

## Inspect a model

Drop your STL files into the window. Select an issue with a nonzero count and click **Next** to inspect each location. A purple circle marks the current location.

Switch files in the top menu. Click **Recheck** to reload a file after editing it, or **Copy report** to copy the results as text.

In the two-view layout, drag to pan, scroll to zoom and double-click to reset. In **Rotate 3D**, drag to rotate and right-drag to pan. The wireframe also shows back faces and interior walls.

## Interface font

[WAAKU Fold](fonts/README.md) SemiBold 600 is bundled with the app. It works offline without a separate font installation. Keep the copyright notice and [SIL OFL 1.1 license](fonts/OFL.txt) with the font when redistributing it.

## Window controls

Drag the empty space at the top to move the window. Double-click there to maximize or restore it, or right-click for the window menu. Use × to close the app and the buttons at the bottom left to change themes.

| Dark · Original | Light · Hojicha |
| --- | --- |
| ![JCW-STL dark](docs/en-US/preview.png) | ![JCW-STL light](docs/en-US/preview-light.png) |

## Read the results

Inspection runs offline. A single hole can have many open edges, so the edge count alone cannot tell you how many holes there are.

- **Red** marks open edges, non-manifold edges or vertices, conflicting face winding, duplicate faces, near-zero areas, and detected self-intersections. Duplicate and winding counts include all affected faces.
- **Orange** marks potentially reversed closed shells and slivers with a longest-edge to altitude ratio above 1,000. A reversed shell may represent an intentional cavity.
- Coordinates are interpreted in mm. Only exactly coincident vertices are merged. The area threshold is 1e-12 mm². Check wall thickness, tolerances, toolpaths, and strength separately.
- Intersection testing uses bounding boxes and separating axes. Ordinary contact along shared edges or vertices is excluded. Tiny gaps, nearly coplanar faces, and rounding can affect the results. The app flags incomplete scans if the candidate limit is reached.
- Files are limited to 220 MB and one million faces each. Available memory may impose a lower limit. Each file runs in a separate worker, so an error in one file does not stop the queue. Temporary results are cleared on normal exit.

## Run from source

Use Python 3.11 or later. Open PowerShell in the extracted source folder and run these commands to create a virtual environment, generate the sample gear, and inspect it.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe . demo-gear.stl
```

To start with an empty window, run `.\.venv\Scripts\python.exe .`. You can also start `JCW-STL.exe` directly or drop files onto it.

Older lightweight launchers that require an external Python installation check `JCW_STL_PYTHON`, the legacy `JCF_STL_PYTHON` variable, a sibling `.venv\Scripts\pythonw.exe`, and the standard FreeCAD 1.1 installation. If you use one of these variables, set it to the full path of a compatible Python executable. The single-file v1.3.3 download needs none of these settings.

## Test and build

```powershell
.\.venv\Scripts\python.exe test_mesh.py
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7"
.\.venv\Scripts\python.exe build.py
```

Run `build.py` to build the Windows executable. The entry point is `__main__.py`. Mesh checks and drawing live in `inspect_stl.py` and `viewer.py`.

[Report an issue](https://github.com/baphont/JCW-STL/issues) with the version, expected result, and a minimal model you can share publicly. Keep customer designs private.

[MIT license](LICENSE) · [References and dependency licenses](CREDITS.md)

The MIT license excludes JC.WAAKU brand artwork.
