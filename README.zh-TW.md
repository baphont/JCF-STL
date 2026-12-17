<img src="docs/jc-work.svg" alt="JC.WORK" width="175">

# JCW-STL｜JC.WORK

STL 3D 模型檢測工具

[JC.WORK](https://link.jc-factory.net/) 開發的桌面工具，原名 JCF-STL。

**[下載 JCW-STL.exe（Windows） ↗](https://github.com/baphont/JCW-STL/releases/download/v1.0.3/JCW-STL.exe)** · GitHub Releases · v1.0.3

SHA-256 `b415e6b5c8b3776d8b4a106921766114fe215b419fd985dc45fccf0ff2c0699f`

這是輕量啟動器，需搭配已安裝相依套件的 Python 環境。若尚未設定，請先看下方的「原始碼執行與建置」。

[English](README.md) · [版本紀錄與 SHA-256](https://github.com/baphont/JCW-STL/releases) · [參考來源與相依套件](CREDITS.md) · [支持作者](https://link.jc-factory.net/)

![示範齒輪的兩個缺口，紅線共標出 24 條開放邊](docs/preview.png)

想重現上圖，可在原始碼資料夾執行 `python demo.py`，將產生的 `demo-gear.stl` 拖入視窗。這顆齒輪刻意保留兩個缺口，讓你看出開放邊數與破洞數的差別。

本機 STL 網格檢查工具。可一次拖入多個 STL，依序檢查並在視窗內標記位置。作者連結 [JC.WORK](https://link.jc-factory.net/)。

## Windows 使用方法

直接打開 JCW-STL.exe，或把 STL 拖到執行檔上。這個輕量版內含程式碼，使用現有 Python 環境。它會依序查找 `JCW_STL_PYTHON`、舊版 `JCF_STL_PYTHON` 指向的執行檔、同層 .venv 的 pythonw.exe，以及標準安裝路徑下 FreeCAD 1.1 的 pythonw.exe。檢查不需網路，只有主動點 品牌頁 才開啟外部網頁。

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
.\.venv\Scripts\python.exe build.py
```

build.py 使用 Windows .NET Framework 4 的 csc.exe 編譯啟動程式並附加 Python zipapp，產生 JCW-STL.exe。Launcher.cs 負責 Windows 拖入檔名及尋找執行環境。__main__.py 管理介面與獨立檢查程序，inspect_stl.py 提供幾何檢查，viewer.py 繪製投影。原始碼採 MIT 授權，相依套件各依其授權條款。

JC.WORK 品牌標誌不包含在 MIT 授權範圍內。
