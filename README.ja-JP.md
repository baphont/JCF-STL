# JCW-STL｜オフラインでの STL メッシュ検査と問題箇所の特定

JCW-STL は複数の STL ファイルをオフラインで検査し、穴の縁、面の重複、三角形同士の交差をモデル上に表示します。該当箇所を順に見ながら、修正が必要な場所を確認できます。元のファイルは変更しません。

[繁體中文（台灣）](README.zh-TW.md) · [English (US)](README.md) · **日本語**

<img src="docs/jc-work.svg" alt="JC.WAAKU" width="175">

## ダウンロードと起動

Windows x64 · v1.3.3　·　[JCW-STL.exe](https://github.com/baphont/JCW-STL/releases/download/v1.3.3/JCW-STL.exe)　·　[SHA-256](downloads/SHA256SUMS.txt)　·　[ソースコードをダウンロード（ZIP）](https://github.com/baphont/JCW-STL/archive/refs/heads/main.zip)

Windows x64 版の EXE は Python をインストールせずに実行できます。初回と更新後の初回は `%LOCALAPPDATA%\JC.WORK\Runtime` に必要なファイルを展開するため、起動に少し時間がかかります。次回からは展開済みのファイルを使います。

起動時に Windows の表示言語に合わせて、日本語、繁体字中国語、英語のいずれかで表示します。その他の言語では英語になります。

[リリース履歴](https://github.com/baphont/JCW-STL/releases) · [参考資料と依存パッケージ](CREDITS.md) · [作者を支援する](https://link.jc-factory.net/)

## モデルの確認

STL ファイルをドロップし、件数のある項目を選びます。「次へ」で該当箇所を順に確認できます。紫の円が現在の位置です。

上部のメニューでファイルを切り替えます。元のファイルを編集したら「再検査」で読み直します。「結果をコピー」で検査結果をテキストとしてコピーできます。

2 画面表示ではドラッグで移動、ホイールで拡大・縮小、ダブルクリックで表示を元に戻せます。「3D 回転」では左ドラッグで回転、右ドラッグで移動します。裏面や内壁の線も表示されます。

## 画面のフォント

[WAAKU Fold](fonts/README.md) SemiBold 600 を同梱しています。フォントのインストールや起動時のダウンロードは不要です。フォントを再配布する際は著作権表示と [SIL OFL 1.1](fonts/OFL.txt) のライセンス文書を同梱してください。

## ウィンドウの操作

上部の余白をドラッグして移動、ダブルクリックで最大化・元のサイズに戻す、右クリックでメニューを表示できます。右上の × で閉じます。配色は左下で切り替えられます。

| ダーク（従来色） | ライト（ほうじ茶） |
| --- | --- |
| ![JCW-STL dark](docs/ja-JP/preview.png) | ![JCW-STL light](docs/ja-JP/preview-light.png) |

## 検査結果の見方

検査はオフラインで行えます。穴の周りには複数の辺があるため、境界エッジの数と穴の数は一致するとは限りません。

- **赤色** は境界エッジ、非多様体のエッジや頂点、隣接面の向きの不整合、重複面、面積がゼロに近い面、自己交差を示します。重複や向きの不整合は関係する面をすべて数えます。
- **オレンジ色** は向きが反転した可能性のある閉じたシェルと、最長辺を対応する高さで割った値が 1,000 を超える細長い三角形を示します。内側の空洞を表すために、意図的にシェルの向きを反転している場合もあります。
- 座標の単位は mm です。完全に一致する頂点だけを結合します。面積のしきい値は 1e-12 mm² です。肉厚、公差、スライス後の経路、強度は別途確認してください。
- 自己交差の検査にはバウンディングボックスと分離軸を使い、共有する辺や頂点での通常の接触は除外します。ごく小さな隙間、ほぼ同一平面にある面、丸め誤差が判定に影響する場合があります。候補数の上限に達すると検査が未完了であることを表示します。
- 1 ファイルの上限は 220 MB、100 万面です。使用可能なメモリによっては上限が下がります。各ファイルを別プロセスで検査するため、エラーが出ても次のファイルの処理を続けます。一時ファイルは正常終了時に削除します。

## ソースコードから実行する

Python 3.11 以上を使用します。ソースコードを展開したフォルダーで PowerShell を開き、次のコマンドで仮想環境を作成してサンプルの歯車を検査します。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe . demo-gear.stl
```

空の画面で起動する場合は `.\.venv\Scripts\python.exe .` を実行します。`JCW-STL.exe` を直接開くことも、STL ファイルを EXE にドロップすることもできます。

外部の Python を使う旧版の軽量ランチャーは、環境変数 `JCW_STL_PYTHON`、旧名の `JCF_STL_PYTHON`、EXE と同じフォルダーの `.venv\Scripts\pythonw.exe`、標準の場所にインストールした FreeCAD 1.1 の `pythonw.exe` の順に探します。環境変数を使う場合は Python 実行ファイルのフルパスを指定してください。上記の v1.3.3 単体版ではこれらの設定は不要です。

## テストとビルド

```powershell
.\.venv\Scripts\python.exe test_mesh.py
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7"
.\.venv\Scripts\python.exe build.py
```

`build.py` で Windows 用の実行ファイルを作成できます。`__main__.py` が起動処理、`inspect_stl.py` がメッシュ検査、`viewer.py` が描画を担当します。

[不具合の報告](https://github.com/baphont/JCW-STL/issues)にはバージョン、期待する結果、公開できる最小限のモデルを添えてください。顧客の設計データは公開しないでください。

[MIT ライセンス](LICENSE) · [参考資料と依存パッケージのライセンス](CREDITS.md)

JC.WAAKU のブランド画像は MIT ライセンスの対象外です。
