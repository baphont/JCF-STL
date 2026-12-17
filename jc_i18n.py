"""UI language only. Keep file paths, media and saved preferences independent."""
import os as _os
import sys as _sys

def _language():
    tag = _os.environ.get("JC_UI_LANG", "").strip()
    if not tag and _sys.platform == "win32":
        try:
            import ctypes
            # The Windows display language can differ from date/number formats.
            code = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff
            if code:
                return {4: "zh-TW", 17: "ja-JP"}.get(code, "en-US")
        except (AttributeError, OSError):
            pass
    if not tag:
        try:
            from PySide6.QtCore import QLocale
            tag = next(iter(QLocale.system().uiLanguages()), "")
        except ImportError:
            tag = _os.environ.get("LANG", "")
    return {"zh": "zh-TW", "ja": "ja-JP"}.get(tag.lower().replace("_","-").split("-")[0], "en-US")

LANG = _language()

def tr(zh, en, ja):
    return zh if LANG == "zh-TW" else ja if LANG == "ja-JP" else en

def msg(text):
    if LANG == "zh-TW":
        return text
    return MESSAGES[text][LANG == "ja-JP"]


MESSAGES = {
    '   ·   滾輪縮放   ·   雙擊回到全圖': ('   ·   Scroll to zoom   ·   Double-click to fit', '   ·   ホイールで拡大縮小   ·   ダブルクリックで全体表示'),
    '  網格檢查': ('  Mesh inspector', '  メッシュ検査'),
    ' 再點一次顯示全部。': (' Click again to show all.', ' もう一度押すとすべて表示します。'),
    '3D   旋轉': ('3D   Rotate', '3D   回転'),
    '3D 旋轉': ('Rotate 3D', '3D 回転'),
    '<span style="color:#ff7277">● 網格異常</span>\u3000<span style="color:#f5a14e">● 建議檢視</span>\u3000含背面及內壁': ('<span style="color:#ff7277">● Issues</span>\u3000<span style="color:#f5a14e">● Review</span>\u3000Includes back and inner faces', '<span style="color:#ff7277">● 異常</span>\u3000<span style="color:#f5a14e">● 要確認</span>\u3000裏面・内壁を含む'),
    'ASCII STL 的三角面資料不完整。': ('Incomplete ASCII STL triangle data.', 'ASCII STL の三角形データが不完全です。'),
    'ASCII STL 缺少結尾。': ('Missing ASCII STL end marker.', 'ASCII STL の終端がありません。'),
    'XY   俯視': ('XY   Top', 'XY   上面'),
    'XY 俯視': ('XY Top', 'XY 上面'),
    'XZ   正視': ('XZ   Front', 'XZ   正面'),
    'XZ 正視': ('XZ Front', 'XZ 正面'),
    'YZ   側視': ('YZ   Side', 'YZ   側面'),
    'YZ 側視': ('YZ Side', 'YZ 側面'),
    '{} 個三角面   ·   {} 個殼體': ('{} triangles · {} shells', '三角形 {} 枚 · シェル {} 個'),
    '● 紅色  網格異常      ● 橘色  建議檢視': ('● Red  Issues      ● Orange  Review', '● 赤  メッシュの異常      ● オレンジ  要確認'),
    '三角面  —': ('Triangles  —', '三角形  —'),
    '三角面超過一百萬，請先降低網格密度。': ('More than one million triangles. Reduce mesh density first.', '三角形が 100 万枚を超えています。メッシュ密度を下げてください。'),
    '上一處': ('Previous', '前へ'),
    '下一處': ('Next', '次へ'),
    '候選面對過多，未完成自相交檢查。其餘項目已完成。': ('Too many candidate pairs. All checks except intersections are complete.', '候補が多いため自己交差の検査は未完了です。ほかの検査は完了しました。'),
    '包含多個殼體或反向殼，請確認是否為預期的零件或內腔。': ('Multiple or inverted shells. Check whether they are intended parts or cavities.', '複数または反転したシェルがあります。意図した部品や空洞か確認してください。'),
    '反向封閉殼': ('Inverted shells', '反転したシェル'),
    '只有一個面共用的邊。沿紅線找未封閉的輪廓。': ('Edges used by only one face. Follow the red lines to locate gaps.', '1 面だけが使う辺です。赤い線に沿って隙間を確認してください。'),
    '可重新選取檔案。': ('Choose another file to retry.', 'ファイルを選び直してください。'),
    '同一條邊連到三個以上的面。': ('Three or more faces share the same edge.', '1 辺を 3 面以上が共有しています。'),
    '同三點組成的所有重複面，包含第一面。': ('All faces using the same three vertices, including the first.', '同じ 3 頂点からなる面を最初の面も含めて表示します。'),
    '單一封閉實體': ('Single closed solid', '単一の閉じた立体'),
    '回到全圖': ('Fit all', '全体表示'),
    '多殼或方向待確認': ('Check shells and orientation', 'シェルと向きを確認'),
    '多組面只在單一頂點接觸。': ('Separate groups of faces touch at a single vertex.', '複数の面群が 1 つの頂点だけで接しています。'),
    '失敗': ('Failed', '失敗'),
    '完成後會自動顯示標記。': ('Markers will appear when the check finishes.', '完了するとマーカーが表示されます。'),
    '尺寸  —': ('Size  —', '寸法  —'),
    '尺寸以 mm 解讀。極細長面採最長邊／對應高度 > 1000。': ('Units: mm. Thin triangles have an edge-to-altitude ratio above 1,000.', '単位は mm。最長辺と高さの比が 1,000 を超えると細長い面と判定します。'),
    '左鍵旋轉，右鍵平移': ('Left drag to rotate · Right drag to pan', '左ドラッグで回転、右ドラッグで移動'),
    '已複製檢查結果。': ('Report copied.', '検査結果をコピーしました。'),
    '從電腦選取檔案': ('Browse files', 'ファイルを選択'),
    '把 STL 拖到這裡': ('Drop STL files here', 'ここに STL をドロップ'),
    '拖入一個或多個 STL 檔案': ('Drop one or more STL files', 'STL ファイルをドロップ（複数可）'),
    '拖曳平移': ('Drag to pan', 'ドラッグで移動'),
    '放開即開始檢查，也可將檔案拖到 JCW-STL.exe。': ('Drop to inspect. You can also drop files onto JCW-STL.exe.', 'ドロップすると検査します。JCW-STL.exe に直接ドロップすることもできます。'),
    '最長邊 ÷ 對應高度 > 1,000，面積仍大於零。': ('Longest edge divided by its altitude exceeds 1,000. Area is positive.', '最長辺とその高さの比が 1,000 を超え、面積が正の三角形です。'),
    '未完成': ('Incomplete', '未完了'),
    '本機檢查  ·  原始檔唯讀  ·  支援二進位與 ASCII STL': ('Local inspection · Original files stay unchanged · Binary and ASCII STL', 'ローカル検査 · 元ファイルは読み取り専用 · バイナリ／ASCII STL 対応'),
    '本次網格檢查未發現異常。': ('No issues found in this mesh check.', '今回の検査では異常は見つかりませんでした。'),
    '極細長三角面': ('Thin triangles', '細長い三角形'),
    '檔案超過 220 MB，請先降低網格密度。': ('File exceeds 220 MB. Reduce mesh density first.', 'ファイルが 220 MB を超えています。メッシュ密度を下げてください。'),
    '檔頭或檔案長度不符，請確認 STL 已完整匯出。': ('Invalid header or length. Confirm the STL export finished.', 'ヘッダーまたは長さが不正です。STL が最後まで書き出されたか確認してください。'),
    '檢查中  ·  ': ('Checking · ', '検査中 · '),
    '檢查程序未完成，請確認檔案大小及可用記憶體。': ('Inspection did not finish. Check the file size and available memory.', '検査が完了しませんでした。ファイルサイズと空きメモリを確認してください。'),
    '檢查結束  ·  可繼續拖入 STL，或從上方選單切換檔案。': ('Done · Drop more files or use the list above to switch.', '検査完了 · 追加の STL をドロップするか、上の一覧で切り替えてください。'),
    '正在檢查 {}   ·   排隊 {} 件': ('Inspecting {} · Queued: {}', '{} を検査中 · 待機中 {} 件'),
    '正在檢查網格…': ('Inspecting mesh…', 'メッシュを検査中…'),
    '無法檢查': ('Cannot inspect', '検査できません'),
    '相鄰面方向不一致，標出衝突邊兩側的面。': ('Adjacent faces have inconsistent winding. Both sides are marked.', '隣接する面の向きが揃っていません。該当する辺の両側の面を示します。'),
    '穿插或重疊的三角面，排除一般共邊接觸。': ('Triangles that cross or overlap, excluding normal shared edges.', '交差または重複する三角形です。通常の共有辺は除きます。'),
    '等待  ·  ': ('Queued · ', '待機中 · '),
    '等待檔案': ('Waiting for files', 'ファイル待ち'),
    '等待結果': ('Waiting for results', '結果待ち'),
    '細長面可能來自曲面或平面分割。按「下一處」放大定位。': ('Thin triangles can result from tessellation. Use Next to inspect.', '細長い三角形は曲面や平面の分割でも生じます。「次へ」で確認してください。'),
    '網格為空或座標不合法。': ('Empty mesh or invalid coordinates.', 'メッシュが空か、座標が無効です。'),
    '網格異常': ('Mesh issues', 'メッシュの異常'),
    '自相交': ('Self-intersections', '自己交差'),
    '自相交未查完': ('Incomplete intersection test', '自己交差検査が未完了'),
    '複製檢查結果': ('Copy report', '結果をコピー'),
    '請選取可讀取的 .stl 檔。': ('Choose a readable .stl file.', '読み取り可能な .stl ファイルを選択してください。'),
    '負體積封閉殼，先判斷是否為刻意保留的內腔。': ('Closed shells with negative volume. Check for intentional cavities.', '体積が負の閉じたシェルです。意図した空洞か確認してください。'),
    '選擇 STL': ('Open STL', 'STL を開く'),
    '選擇 STL 檔案': ('Choose STL files', 'STL ファイルを選択'),
    '選擇檔案後，自動檢查網格並標出異常位置。': ('Choose a file to inspect the mesh and highlight issues.', 'ファイルを選ぶと自動で検査し、異常を表示します。'),
    '邊': ('edges', '辺'),
    '重新檢查': ('Recheck', '再検査'),
    '重複三角面': ('Duplicate triangles', '重複三角形'),
    '開放邊': ('Open edges', '開放エッジ'),
    '雙視圖': ('Dual view', '2 画面'),
    '零或近零面積': ('Near-zero area', '面積がほぼゼロ'),
    '非流形邊': ('Non-manifold edges', '非多様体エッジ'),
    '非流形頂點': ('Non-manifold vertices', '非多様体頂点'),
    '面': ('faces', '面'),
    '面朝向衝突': ('Winding conflicts', '面の向きの不一致'),
    '面積小於或等於 10⁻¹² mm²，包含頂點重合及共線。': ('Area ≤ 10⁻¹² mm², including coincident or collinear vertices.', '面積が 10⁻¹² mm² 以下。頂点の重複や一直線上の配置も含みます。'),
    '顯示網格': ('Show mesh', 'メッシュを表示'),
    '點': ('vertices', '頂点'),
    '點選有數量的項目篩選，按「下一處」放大定位。': ('Select a nonzero count to filter. Use Next to zoom in.', '件数のある項目で絞り込み、「次へ」で拡大します。'),
}
