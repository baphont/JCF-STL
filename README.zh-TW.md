# JCW-STL｜離線 STL 網格檢查與異常定位

JCW-STL 會在電腦上逐一檢查 STL 模型，標出破洞邊緣、重複面和三角面互相穿過的位置。你可以在模型上逐處查看，確認哪些地方需要修補。檢查過程不需連網，也不會修改原檔。

**繁體中文（台灣）** · [English (US)](README.md) · [日本語](README.ja-JP.md)

<img src="docs/jc-work.svg" alt="JC.WAAKU" width="175">

## 下載與啟動

Windows x64 · v1.3.3　·　[JCW-STL.exe](https://github.com/baphont/JCW-STL/releases/download/v1.3.3/JCW-STL.exe)　·　[SHA-256](downloads/SHA256SUMS.txt)　·　[下載原始碼 ZIP](https://github.com/baphont/JCW-STL/archive/refs/heads/main.zip)

Windows x64 的單檔 EXE 可直接開啟，免裝 Python。首次啟動或更新後第一次開啟時，程式會把元件解壓到 `%LOCALAPPDATA%\JC.WORK\Runtime`，需要稍等。之後會沿用已解壓的元件。

介面會在啟動時跟隨 Windows 顯示語言。支援繁體中文、英文和日文，其他語言顯示英文。

[English](README.md) · [版本紀錄](https://github.com/baphont/JCW-STL/releases) · [參考來源與相依套件](CREDITS.md) · [JC.WAAKU](https://link.jc-factory.net/)

## 查看模型

把 STL 拖進視窗，點選數量大於零的檢查項目，再按「下一處」逐一查看。紫色圓圈會標出目前的位置。

在上方選單切換檔案。修改原檔後按「重新檢查」，需要文字報告時按「複製檢查結果」。

雙視圖中，拖曳可平移，滾輪可縮放，雙擊還原。選「3D 旋轉」後，用左鍵旋轉、右鍵平移。畫面也會顯示背面和內壁的線條。

## 介面字型

內建 [WAAKU Fold 方折體](fonts/README.md) SemiBold 600，免安裝，啟動時不需連網下載字型。字型採 [SIL OFL 1.1](fonts/OFL.txt) 授權，散布時請保留版權與授權文件。

## 無標題列介面

拖曳頂端空白處移動視窗，雙擊可最大化或還原。右鍵開啟視窗選單，按右上角 × 關閉。左下角可切換配色。

| 深色 · 原配色 | 淺色 · 焙茶 |
| --- | --- |
| ![JCW-STL dark](docs/preview.png) | ![JCW-STL light](docs/preview-light.png) |

## 判讀

檢查可離線完成。一個洞可能由多條邊圍成，所以「開放邊」的數量不能直接當成破洞數。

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

若仍在使用需要外部 Python 的舊版輕量啟動器，它會依序查找 `JCW_STL_PYTHON`、`JCF_STL_PYTHON`、同層的 `.venv\Scripts\pythonw.exe` 及 FreeCAD 1.1 的 Python。上方的 v1.3.3 單檔版不需這些設定。

[回報問題](https://github.com/baphont/JCW-STL/issues) 時請附上版本、預期結果和可公開的最小測試模型。請勿上傳客戶設計圖。

JC.WAAKU 品牌標誌不包含在 MIT 授權範圍內。
