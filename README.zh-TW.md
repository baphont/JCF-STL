**繁體中文（台灣）** · [English (US)](README.md) · [日本語](README.ja-JP.md)

<img src="docs/jc-work.svg" alt="JC.WAAKU" width="175">

# JCW-STL｜JC.WAAKU

STL 3D 模型檢測工具

啟動時會依系統的顯示語言選用繁體中文（台灣）、美式英文或日文，其他語言使用英文。

[JC.WAAKU](https://link.jc-factory.net/) 開發的桌面工具，原名 JCF-STL。

**[下載 JCW-STL.exe（Windows） ↗](https://drive.google.com/file/d/1a338BKU_cO7VnYHkXzuz5AaCFSSe-Bs0/view?usp=drivesdk)** · v1.3.1 · [SHA-256](downloads/SHA256SUMS.txt)

> [!NOTE]
> **EXE 版首次執行會比較緩慢。** 第一次開啟或更新版本後首次啟動時，程式會將必要元件解壓到 `%LOCALAPPDATA%\JC.WORK\Runtime`。之後會直接使用本機已解壓的元件，不必每次重新解壓。
>
> Windows x64 單檔 EXE 可直接執行，無需另裝 Python 或 FreeCAD。從原始碼執行時，才需要依下方說明安裝 Python 和相依套件。

[English](README.md) · [版本紀錄](https://github.com/baphont/JCW-STL/releases) · [參考來源與相依套件](CREDITS.md) · [支持作者](https://link.jc-factory.net/)

## 無標題列介面

拖曳頂端空白處移動視窗，雙擊可最大化或還原。右鍵開啟視窗選單，按右上角 × 關閉。左下角可切換配色。

| 深色 · 原配色 | 淺色 · 焙茶 |
| --- | --- |
| ![JCW-STL dark](docs/preview.png) | ![JCW-STL light](docs/preview-light.png) |

想重現上圖，可在原始碼資料夾執行 `python demo.py`，將產生的 `demo-gear.stl` 拖入視窗。這顆齒輪有 2 個缺口，共 24 條開放邊。每個缺口由多條邊圍成，因此開放邊數不能直接當作破洞數。

本機 STL 網格檢查工具。可一次拖入多個 STL，依序檢查並在視窗內標記位置。作者連結 [JC.WAAKU](https://link.jc-factory.net/)。

## Windows 使用方法

直接開啟 `JCW-STL.exe`，或將 STL 檔案拖到執行檔上。檢查不需要網路。點擊右下角的 JC.WAAKU 標誌才會開啟外部網頁。

在雙視圖中拖曳可平移，滾輪縮放，雙擊還原。切換到「3D 旋轉」後按住左鍵旋轉，右鍵平移。預覽為透視背面和內壁的正交網格投影。點選非零的檢查項目可篩選，再按「下一處」定位。紫色圈標出目前目標。上方選單可切換檔案。「重新檢查」重新讀取原檔。「複製檢查結果」複製文字報告。

## 判讀

- 紅色標示開放邊、非流形邊或頂點、相鄰面朝向衝突、重複面、零或近零面積及自相交。開放邊以邊數統計，一個洞可能由多條邊組成。重複面與方向衝突會計入涉及的所有面。
- 橘色標示極細長三角面及可能的反向封閉殼。細長比採最長邊除以對應高度，大於 1000 才標出。這是檢視門檻。反向殼也可能是設計的內部空腔。
- STL 座標以 mm 解讀，完全相同的座標才合併。零或近零面積門檻為 1e-12 mm²。多殼請對照原設計。此工具檢查幾何，壁厚、功能公差、實際切片走線及強度需另驗。
- 自相交使用包圍盒初篩與分離軸測試，排除一般共邊共點接觸。零面積、重複面分開列出。極小間距、接近共面和浮點誤差會影響判斷。超過候選數量限制時會明示未查完。單檔上限 220 MB、100 萬面，實際容量取決於可用記憶體。
- 只讀取來源 STL，檢查結果暫存於系統暫存區，視窗正常關閉後清除。檔案異常會單獨顯示，批次繼續執行。

## 原始碼執行與建置

使用 Python 3.11 或更新版本。有完整相依套件時可直接執行 `python .`。Windows PowerShell 可用下列指令建立獨立環境。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_mesh.py
.\.venv\Scripts\python.exe .
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7"
.\.venv\Scripts\python.exe build.py
```

`build.py` 可建置 Windows 執行檔。`__main__.py` 管理介面與獨立檢查程序，inspect_stl.py 提供幾何檢查，viewer.py 繪製投影。原始碼採 [MIT](LICENSE) 授權，相依套件各依其授權條款。

若仍在使用需要外部 Python 的舊版輕量啟動器，它會依序查找 `JCW_STL_PYTHON`、`JCF_STL_PYTHON`、同層的 `.venv\Scripts\pythonw.exe` 及 FreeCAD 1.1 的 Python。上方的 v1.3.1 單檔版不需這些設定。

[回報問題](https://github.com/baphont/JCW-STL/issues) 時請附上版本、預期結果和可公開的最小測試模型。請勿上傳客戶設計圖。

JC.WAAKU 品牌標誌不包含在 MIT 授權範圍內。
