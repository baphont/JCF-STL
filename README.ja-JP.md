[繁體中文（台灣）](README.zh-TW.md) · [English (US)](README.md) · **日本語**

<img src="docs/jc-work.svg" alt="JC.WAAKU" width="175">

# JCW-STL｜JC.WAAKU

Windows 用 STL メッシュ検査ツール

起動時にシステムの表示言語に合わせて、日本語、繁体字中国語（台湾）、英語（米国）のいずれかで表示します。その他の言語では英語で表示します。

[JC.WAAKU](https://link.jc-factory.net/) のデスクトップツールです。旧名称は JCF-STL です。複数の STL ファイルをまとめてドロップし、正面図・上面図や回転できるワイヤーフレームで問題の箇所を確認できます。検査はローカルで行い、元のファイルは変更しません。

**[JCW-STL.exe をダウンロード](https://drive.google.com/file/d/1a338BKU_cO7VnYHkXzuz5AaCFSSe-Bs0/view?usp=drivesdk)** · v1.3.1 · [SHA-256](downloads/SHA256SUMS.txt)

> [!NOTE]
> **EXE 版は初回の起動に少し時間がかかります。** 初回と更新後の最初の起動時に、必要なファイルを `%LOCALAPPDATA%\JC.WORK\Runtime` に展開します。次回からは展開済みのファイルをそのまま使うため、毎回展開する必要はありません。
>
> Windows x64 版は EXE ファイル 1 つで起動でき、Python や FreeCAD を別途インストールする必要はありません。ソースコードから実行する場合のみ、以下の手順で Python と依存パッケージを用意してください。

[リリース履歴](https://github.com/baphont/JCW-STL/releases) · [参考資料と依存パッケージ](CREDITS.md) · [作者を支援する](https://link.jc-factory.net/)

## ウィンドウの操作

上部の余白をドラッグして移動、ダブルクリックで最大化・元のサイズに戻す、右クリックでメニューを表示できます。右上の × で閉じます。配色は左下で切り替えられます。

| ダーク（従来色） | ライト（ほうじ茶） |
| --- | --- |
| ![JCW-STL dark](docs/ja-JP/preview.png) | ![JCW-STL light](docs/ja-JP/preview-light.png) |

サンプルの歯車には、意図的に **2 か所の穴** を残しています。検出される境界エッジは **24 本** です。1 つの穴が複数のエッジで囲まれているため、エッジ数と穴の数は異なります。

## ソースコードから実行する

Python 3.11 以上を使用します。ソースコードを展開したフォルダーで PowerShell を開き、次のコマンドで仮想環境を作成してサンプルの歯車を検査します。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe . demo-gear.stl
```

空の画面で起動する場合は `.\.venv\Scripts\python.exe .` を実行します。`JCW-STL.exe` を直接開くことも、STL ファイルを EXE にドロップすることもできます。

外部の Python を使う旧版の軽量ランチャーは、環境変数 `JCW_STL_PYTHON`、旧名の `JCF_STL_PYTHON`、EXE と同じフォルダーの `.venv\Scripts\pythonw.exe`、標準の場所にインストールした FreeCAD 1.1 の `pythonw.exe` の順に探します。環境変数を使う場合は Python 実行ファイルのフルパスを指定してください。上記の v1.3.1 単体版ではこれらの設定は不要です。

## モデルの確認

- 上部のメニューでファイルを切り替えます。再検査すると元のファイルを読み直します。検査結果はテキストでコピーできます。
- 件数が 0 でない項目を選んで、前後の箇所に移動します。現在の対象は紫色の円で示されます。
- 2 画面表示ではドラッグで移動、ホイールで拡大・縮小、ダブルクリックで表示を戻します。3D 表示では左ドラッグで回転、右ドラッグで移動できます。背面や内壁も投影されます。

## 検査結果の見方

- **赤色** は境界エッジ、非多様体のエッジや頂点、隣接面の向きの不整合、重複面、面積がゼロに近い面、自己交差を示します。重複や向きの不整合は関係する面をすべて数えます。
- **オレンジ色** は向きが反転した可能性のある閉じたシェルと、最長辺を対応する高さで割った値が 1,000 を超える細長い三角形を示します。内側の空洞を表すために、意図的にシェルの向きを反転している場合もあります。
- 座標の単位は mm です。完全に一致する頂点だけを結合します。面積のしきい値は 1e-12 mm² です。肉厚、公差、スライス後の経路、強度は別途確認してください。
- 自己交差の検査にはバウンディングボックスと分離軸を使い、共有する辺や頂点での通常の接触は除外します。ごく小さな隙間、ほぼ同一平面にある面、丸め誤差が判定に影響する場合があります。候補数の上限に達すると検査が未完了であることを表示します。
- 1 ファイルの上限は 220 MB、100 万面です。使用可能なメモリによっては上限が下がります。各ファイルを別プロセスで検査するため、エラーが出ても次のファイルの処理を続けます。一時ファイルは正常終了時に削除します。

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
