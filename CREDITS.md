# References / 參考來源

## Interface / 介面設計

The author’s [Vi-REW](https://github.com/baphont/Vi-REW) and [Vi-Loop](https://github.com/baphont/Vi-Loop) informed the dark palette, green controls, drag-and-drop interaction and author link. JCF-STL is a separate mesh inspection project.

介面沿用作者既有工具的深色配色、綠色操作按鈕、拖放方式及 Linktree 入口。示範圖由本專案的 [demo.py](demo.py) 產生測試網格，再由程式實際檢查並截圖。

## Related tools / 同類工具比較

These tools were reviewed for comparison after the first prototype. They are not code dependencies. 下列工具用於初版完成後的功能比較，未移植其程式碼。

- [MeshRight](https://github.com/Huzy85/MeshRight)
- [MeshMedic](https://github.com/GrahamMorbyDev/meshmedic)
- [MeshWrench](https://meshwrench.com/stl-checker/)
- [Meshlight](https://meshlight.org/)
- [Printability Analyzer](https://github.com/1OffManufacturing/printability-analyzer)

## Runtime libraries / 執行環境

JCF-STL's [MIT license](LICENSE) covers the project code. These separately installed packages retain their own licenses. 相依套件各自遵循原授權，啟動器未打包這些套件。

| Library | Role | License information |
| --- | --- | --- |
| PySide6 | Qt desktop interface and workers | [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) |
| NumPy | Mesh arrays and geometric tests | [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) |
| SciPy | Sparse graph connectivity | [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) |
| Shapely | Spatial index for intersection candidates | [Shapely](https://github.com/shapely/shapely/blob/main/LICENSE.txt) |
| Pillow | Wireframe rasterization and build icon | [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
