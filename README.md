<img src="docs/jc-work.svg" alt="JC.WORK" width="175">

# JCW-STL｜JC.WORK

STL Mesh Inspector

A desktop tool by [JC.WORK](https://link.jc-factory.net/), formerly called JCF-STL.

**Find the gap before you slice.** Drag STL files into a local desktop inspector and step through suspicious geometry in two projections or a rotatable wireframe.

**切片前先看缺口在哪裡。** 一次拖入多個 STL，從正視、俯視和旋轉線框逐處查看異常。全程在本機檢查，保留原檔。

**[Download JCW-STL.exe · Windows 下載 ↗](https://github.com/baphont/JCW-STL/raw/refs/heads/main/downloads/JCW-STL.exe)** · v1.1.1

SHA-256 `b07b5181d25c74aa4b77d7673d172787e3e6f49c4622ce6edf179cce62f5e0c0`

Requires Python with the listed dependencies. See [setup](#try-it) for first use.

輕量啟動器需要相容的 Python 環境，首次使用請看[繁中設定說明](README.zh-TW.md)。

[繁體中文使用說明](README.zh-TW.md) · [Release notes & SHA-256](https://github.com/baphont/JCW-STL/releases) · [Support the author / 支持作者](https://link.jc-factory.net/) · [Credits](CREDITS.md)

## Frameless window

Drag the top edge beside the name to move the window. Double-click the strip to maximize or restore. Right-click it for window controls. Select a theme in the footer.

| Dark · Original | Light · Hojicha |
| --- | --- |
| ![JCW-STL dark](docs/preview.png) | ![JCW-STL light](docs/preview-light.png) |

The sample has **two missing patches and 24 open edges**. An edge count alone cannot tell you how many holes to fix. The two views show which part of the rim needs attention.

## Try it

Windows, Python 3.11 recommended. The interface is in Traditional Chinese. From the extracted source folder in PowerShell, run these commands once to set up the environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe . demo-gear.stl
```

The demo is a test fixture with deliberate holes. To open the empty inspector later, run `.\.venv\Scripts\python.exe .` or drop files on the Windows launcher. **The launcher needs a compatible Python environment.** It embeds the app code only. See [runtime options](README.zh-TW.md) for the FreeCAD 1.1 fallback.

## Read the results

- **Red** marks boundary edges, non-manifold edges or vertices, conflicting face winding, duplicate faces, near-zero areas and detected self-intersections.
- **Orange** flags shells with reversed orientation and slivers with a longest-edge to altitude ratio over 1,000. A cavity or a sliver can be intentional.
- Click a result with a nonzero count, then **下一處** (next) or **上一處** (previous). Scroll to zoom, drag to pan and double-click to reset. In **3D 旋轉**, drag to rotate and right-drag to pan. The projection includes hidden geometry.
- **複製檢查結果** copies a text report. Each queued file runs in its own worker. The inspector never uploads or repairs the model.

Coordinates are interpreted as mm. Only exactly coincident vertices are merged. Maximum file size is 220 MB and the face limit is one million. Intersection testing uses numerical tolerances and a candidate limit. An incomplete scan is flagged. Check wall thickness, fit, toolpaths and strength separately.

## Test and build

```powershell
.\.venv\Scripts\python.exe test_mesh.py
.\.venv\Scripts\python.exe build.py
```

The Windows build uses the 64-bit .NET Framework 4 C# compiler. Set `JCW_STL_PYTHON` (legacy `JCF_STL_PYTHON` also works) to the full path of a compatible `pythonw.exe`, or place the launcher next to the configured `.venv` directory.

## Contribute

A star helps other makers find the project. [Report a problem](https://github.com/baphont/JCW-STL/issues) with the version, expected result and a minimal model you can share publicly. Please keep customer designs private.

[MIT](LICENSE) · JC.WORK · [References and dependency licenses](CREDITS.md)

The JC.WORK brand artwork is excluded from the MIT license.
