"""JCW-STL desktop entry point, and the isolated analyzer subprocess."""
from jc_i18n import msg as ui_text, tr
import os
import sys
from pathlib import Path
import tempfile

FROZEN = getattr(sys, 'frozen', False)
APP = Path(sys.argv[0]).resolve()
if APP.name == '__main__.py':
    APP = APP.parent


def worker(source, output):
    try:
        import numpy as np
        from inspect_stl import inspect
        def report(value):
            if FROZEN:
                # A windowed build has no stdout, even when launched by QProcess.
                Path(output + '.progress').write_text(str(value), encoding='ascii')
            elif sys.stdout:
                print(value, flush=True)
        data = inspect(source, report)
        np.savez(output, **data)
    except Exception as exc:
        Path(output+'.error').write_text(str(exc)[:350], encoding='utf8')
        return 1
    return 0


if len(sys.argv) == 4 and sys.argv[1] == '--worker':
    sys.exit(worker(sys.argv[2], sys.argv[3]))

from PySide6.QtCore import QProcess, Qt, QTimer
from jc_brand import BRAND_URL, brand_icon, brand_pixmap
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QComboBox, QCheckBox, QProgressBar, QFileDialog, QVBoxLayout, QHBoxLayout,
    QFrame, QSizePolicy, QStackedWidget)
import numpy as np
from viewer import Projection, marks_for

CHECKS = {
    'boundary': (ui_text('開放邊'), ui_text('邊'), ui_text('只有一個面共用的邊。沿紅線找未封閉的輪廓。')),
    'nonmanifold': (ui_text('非流形邊'), ui_text('邊'), ui_text('同一條邊連到三個以上的面。')),
    'junctions': (ui_text('非流形頂點'), ui_text('點'), ui_text('多組面只在單一頂點接觸。')),
    'winding': (ui_text('面朝向衝突'), ui_text('面'), ui_text('相鄰面方向不一致，標出衝突邊兩側的面。')),
    'duplicate': (ui_text('重複三角面'), ui_text('面'), ui_text('同三點組成的所有重複面，包含第一面。')),
    'zero': (ui_text('零或近零面積'), ui_text('面'), ui_text('面積小於或等於 10⁻¹² mm²，包含頂點重合及共線。')),
    'intersect': (ui_text('自相交'), ui_text('面'), ui_text('穿插或重疊的三角面，排除一般共邊接觸。')),
    'reversed': (ui_text('反向封閉殼'), ui_text('面'), ui_text('負體積封閉殼，先判斷是否為刻意保留的內腔。')),
    'thin': (ui_text('極細長三角面'), ui_text('面'), ui_text('最長邊 ÷ 對應高度 > 1,000，面積仍大於零。'))
}
ADVISORY = ('thin', 'reversed')
STYLE = """
QWidget {  font-size:14px; color:#dedfe0; }
QMainWindow,#root {background:#1e1e1e;}
QFrame#panel {background:#252526; border:1px solid #3e3e42; border-radius:8px;}
QPushButton,QComboBox {background:#353537;border:1px solid #505054;border-radius:5px;padding:7px 13px;color:white;}
QPushButton:hover,QComboBox:hover {background:#48484c;}
QPushButton:disabled {color:#888;background:#303032;border-color:#39393d;}
QPushButton#primary {background:#2e7d32;border:1px solid #389441;font-weight:bold;}
QPushButton#primary:hover {background:#388e3c;}
QPushButton:checked {background:#234931;border:1px solid #55b86c;color:#ecfff2;}
QComboBox QAbstractItemView {background:#303032;selection-background-color:#2e7d32;}
QCheckBox {spacing:7px;}
QCheckBox::indicator {width:14px;height:14px;}
QLabel#muted {color:#b0b2b6;font-size:13px;}
QLabel#heading {color:#fff;font-size:16px;font-weight:bold;}
QLabel#brand {font-size:22px;font-weight:bold;color:white;}
QPushButton[row="true"] {text-align:left;padding:5px 8px;border:1px solid transparent;background:transparent;}
QPushButton[row="true"]:hover {background:#39393e;}
QPushButton[row="true"]:checked {background:#424142;border:1px solid #777;}
QFrame#drop {background:#252526;border:2px dashed #646568;border-radius:12px;}
QLabel#dropTitle {color:white;font-size:23px;font-weight:bold;}
QProgressBar{border:none;background:#353539;border-radius:2px;height:4px;}
QProgressBar::chunk{background:#4caf50;}
QToolTip {background:#202023;color:white;padding:5px;}
"""


def label(text='',style=''):
    w=QLabel()
    w.setTextFormat(Qt.PlainText)
    w.setText(text)
    w.setObjectName(style)
    return w


def row(*widgets):
    box=QHBoxLayout()
    box.setSpacing(8)
    for w in widgets:
        if w is None:
            box.addStretch()
        else:
            box.addWidget(w)
    return box


def button(text,action,style=''):
    w=QPushButton(text)
    w.setObjectName(style)
    w.clicked.connect(action)
    return w


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JCW-STL｜JC.WAAKU")
        self.setWindowIcon(brand_icon())
        self.resize(1200,760)
        self.setMinimumSize(950,650)
        self.setAcceptDrops(True)
        self.temp=tempfile.TemporaryDirectory(prefix='JCW-STL-')
        self.paths=[]
        self.queue=[]
        self.finished={}
        self.data=None
        self.serial=0
        self.proc=None
        self.progress_timer = QTimer(self)
        self.progress_timer.timeout.connect(self.read_progress)
        self.active_key=None
        self.focus_index=-1
        root=QWidget(objectName='root')
        self.setCentralWidget(root)
        layout=QVBoxLayout(root)
        layout.setContentsMargins(18,15,18,12)
        layout.setSpacing(12)
        logo=label()
        logo.setPixmap(brand_pixmap(34))
        self.picker=button(ui_text('選擇 STL'),self.choose,'primary')
        self.picker.setShortcut('Ctrl+O')
        layout.addLayout(row(logo,label('JCW-STL','brand'),label(ui_text('  網格檢查'),'muted'),None))
        self.selector=QComboBox()
        self.selector.setMinimumWidth(160)
        self.selector.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Fixed)
        self.selector.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.selector.setPlaceholderText(ui_text('拖入一個或多個 STL 檔案'))
        self.selector.currentIndexChanged.connect(self.display)
        self.reload_btn=button(ui_text('重新檢查'),self.reload)
        self.reload_btn.setEnabled(False)
        layout.addLayout(row(self.selector,self.reload_btn,self.picker))
        self.progress=QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        body=QHBoxLayout()
        body.setSpacing(14)
        layout.addLayout(body,1)
        self.deck=QStackedWidget()
        body.addWidget(self.deck,1)
        self.drop=QFrame(objectName='drop')
        dropbox=QVBoxLayout(self.drop)
        dropbox.addStretch()
        self.drop_icon=label()
        self.drop_icon.setPixmap(brand_pixmap(68))
        dropbox.addWidget(self.drop_icon,0,Qt.AlignHCenter)
        self.drop_title=label(ui_text('把 STL 拖到這裡'),'dropTitle')
        self.drop_title.setAlignment(Qt.AlignCenter)
        self.drop_title.setWordWrap(True)
        dropbox.addSpacing(12)
        dropbox.addWidget(self.drop_title)
        self.drop_note=label(ui_text('放開即開始檢查，也可將檔案拖到 JCW-STL.exe。'),'muted')
        self.drop_note.setWordWrap(True)
        self.drop_note.setAlignment(Qt.AlignCenter)
        dropbox.addWidget(self.drop_note)
        dropbox.addSpacing(14)
        dropbox.addWidget(button(ui_text('從電腦選取檔案'),self.choose,'primary'),0,Qt.AlignHCenter)
        dropbox.addStretch()
        self.deck.addWidget(self.drop)
        preview=QFrame(objectName='panel')
        self.deck.addWidget(preview)
        panel=QVBoxLayout(preview)
        panel.setContentsMargins(12,12,12,10)
        self.mode=QComboBox()
        self.mode.addItems([ui_text('雙視圖'),ui_text('3D 旋轉'),ui_text('XY 俯視'),ui_text('XZ 正視'),ui_text('YZ 側視')])
        self.mode.currentIndexChanged.connect(self.change_view)
        self.wire=QCheckBox(ui_text('顯示網格'))
        self.wire.setChecked(True)
        self.wire.toggled.connect(self.toggle_wire)
        self.reset_btn=button(ui_text('回到全圖'),self.reset)
        panel.addLayout(row(self.mode,None,self.wire,self.reset_btn))
        self.views=[]
        self.boxes=[]
        views=QHBoxLayout()
        views.setSpacing(1)
        panel.addLayout(views,1)
        for plane,title in [('XZ',ui_text('XZ   正視')),('XY',ui_text('XY   俯視')),('3D',ui_text('3D   旋轉')),('YZ',ui_text('YZ   側視'))]:
            box=QFrame()
            box.setStyleSheet('QFrame {background:#f5f7f8;color:#344b57;}')
            inside=QVBoxLayout(box)
            inside.setSpacing(0)
            inside.setContentsMargins(0,0,0,10)
            view=Projection(plane)
            inside.addWidget(view,1)
            inside.addWidget(label(title),0,Qt.AlignHCenter)
            self.views.append(view)
            self.boxes.append(box)
            views.addWidget(box,1)
        self.legend=label(ui_text('● 紅色  網格異常      ● 橘色  建議檢視'),'muted')
        self.legend.setTextFormat(Qt.RichText)
        self.legend.setText(ui_text('<span style="color:#ff7277">● 網格異常</span>\u3000<span style="color:#f5a14e">● 建議檢視</span>\u3000含背面及內壁'))
        self.prev=button(ui_text('上一處'),lambda:self.focus_issue(-1))
        self.next=button(ui_text('下一處'),lambda:self.focus_issue(1))
        self.position=label('','muted')
        panel.addLayout(row(self.legend,None,self.position,self.prev,self.next))
        self.help=label('','muted')
        panel.addWidget(self.help)
        self.change_view()
        report=QFrame(objectName='panel')
        report.setFixedWidth(292)
        body.addWidget(report)
        sidebar=QVBoxLayout(report)
        sidebar.setContentsMargins(14,14,14,12)
        sidebar.setSpacing(5)
        self.verdict=label(ui_text('等待檔案'),'heading')
        sidebar.addWidget(self.verdict)
        self.dims=label(ui_text('尺寸  —'),'muted')
        self.stats=label(ui_text('三角面  —'),'muted')
        sidebar.addWidget(self.dims)
        sidebar.addWidget(self.stats)
        sidebar.addSpacing(5)
        self.rows={}
        for key,(title,unit,desc) in CHECKS.items():
            btn=button(title,lambda checked,k=key:self.filter(k))
            btn.setProperty('row',True)
            btn.setCheckable(True)
            btn.setToolTip(desc)
            num=label('—')
            num.setMinimumWidth(72)
            num.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
            sidebar.addLayout(row(btn,num))
            self.rows[key]=btn,num
        sidebar.addSpacing(4)
        self.description=label(ui_text('選擇檔案後，自動檢查網格並標出異常位置。'),'muted')
        self.description.setWordWrap(True)
        self.description.setMinimumHeight(48)
        sidebar.addWidget(self.description)
        sidebar.addStretch()
        self.copy_btn=button(ui_text('複製檢查結果'),self.copy_report)
        sidebar.addWidget(self.copy_btn)
        self.status=label(ui_text('本機檢查  ·  原始檔唯讀  ·  支援二進位與 ASCII STL'),'muted')
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        from jc_theme import install
        install(self,"JCW-STL")
        self.clear_ui()

    def choose(self):
        files,_=QFileDialog.getOpenFileNames(self,ui_text('選擇 STL 檔案'),'','STL (*.stl *.STL)')
        if files:
            self.enqueue(files)

    def dragEnterEvent(self,event):
        if any(u.isLocalFile() and u.toLocalFile().lower().endswith('.stl') for u in event.mimeData().urls()):
            event.acceptProposedAction()

    def dropEvent(self,event):
        self.enqueue([u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()])
        event.acceptProposedAction()

    def enqueue(self,files):
        indices=[]
        for raw in files:
            p=Path(raw).absolute()
            if p.suffix.lower()!='.stl' or not p.is_file():
                continue
            if p not in self.paths:
                self.paths.append(p)
                self.selector.addItem(p.name)
                self.selector.setItemData(len(self.paths)-1,str(p),Qt.ToolTipRole)
            i=self.paths.index(p)
            if i not in indices:
                indices.append(i)
                self.schedule(i)
        if not indices:
            self.status.setText(ui_text('請選取可讀取的 .stl 檔。'))
            return
        self.selector.setCurrentIndex(indices[0])
        self.display()
        self.start_next()

    def schedule(self,i):
        if i in self.queue or (self.proc is not None and self.running==i):
            return
        previous=self.finished.pop(i,None)
        if previous and previous[0]:
            Path(previous[0]).unlink(missing_ok=True)
        self.queue.append(i)
        self.selector.setItemText(i,ui_text('等待  ·  ')+self.paths[i].name)

    def reload(self):
        i=self.selector.currentIndex()
        if i>=0:
            self.schedule(i)
            self.display()
            self.start_next()

    def start_next(self):
        if self.proc is not None:
            return
        if not self.queue:
            self.progress.setValue(100)
            self.status.setText(ui_text('檢查結束  ·  可繼續拖入 STL，或從上方選單切換檔案。'))
            return
        self.running=i=self.queue.pop(0)
        self.serial+=1
        self.output=str(Path(self.temp.name)/f'{self.serial}.npz')
        self.selector.setItemText(i,ui_text('檢查中  ·  ')+self.paths[i].name)
        self.progress.setValue(1)
        self.status.setText(ui_text('正在檢查 {}   ·   排隊 {} 件').format(f'{self.paths[i].name}', f'{len(self.queue)}'))
        self.proc=QProcess(self)
        if FROZEN:
            self.progress_timer.start(100)
        else:
            self.proc.readyReadStandardOutput.connect(self.read_progress)
        self.proc.finished.connect(self.completed)
        self.proc.errorOccurred.connect(self.failed_start)
        args = ['--worker', str(self.paths[i]), self.output]
        if not FROZEN:
            args = ['-I', '-B', '-X', 'utf8', str(APP)] + args
        self.proc.start(sys.executable, args)

    def read_progress(self):
        if self.proc is None:
            return
        if FROZEN:
            try:
                value = Path(self.output + '.progress').read_text(encoding='ascii')
            except OSError:
                return
            if value.isdigit():
                self.progress.setValue(int(value))
            return
        for line in bytes(self.proc.readAllStandardOutput()).splitlines():
            if line.isdigit():
                self.progress.setValue(int(line))

    def failed_start(self,error):
        if error == QProcess.FailedToStart:
            self.completed(-1)

    def completed(self,code):
        if not self.proc:
            return
        self.progress_timer.stop()
        self.read_progress()
        i=self.running
        self.proc.deleteLater()
        self.proc=None
        err=Path(self.output+'.error')
        if code or not Path(self.output).exists():
            message=err.read_text(encoding='utf8') if err.exists() else ui_text('檢查程序未完成，請確認檔案大小及可用記憶體。')
            self.finished[i]=(None,message)
            prefix=ui_text('失敗')
        else:
            with np.load(self.output,allow_pickle=False) as d:
                prefix=self.result(d)[0]
            self.finished[i]=(self.output,'')
        self.selector.setItemText(i,prefix+'  ·  '+self.paths[i].name)
        if self.selector.currentIndex()==i:
            self.display()
        QTimer.singleShot(0,self.start_next)

    @staticmethod
    def result(data):
        if any(len(data[k]) for k in CHECKS if k not in ADVISORY):
            return ui_text('網格異常'),'#ff797e'
        if not data['complete']:
            return ui_text('自相交未查完'),'#ffbd61'
        if len(data['reversed']) or data['shells']>1:
            return ui_text('多殼或方向待確認'),'#ffbd61'
        return ui_text('單一封閉實體'),'#77d588'

    def clear_ui(self):
        self.deck.setCurrentIndex(0)
        self.data=None
        for v in self.views:
            v.set_data(None,[])
        self.verdict.setStyleSheet('')
        self.dims.setText(ui_text('尺寸  —'))
        self.stats.setText(ui_text('三角面  —'))
        for b,n in self.rows.values():
            b.setChecked(False)
            b.setEnabled(False)
            n.setText('—')
            n.setStyleSheet('')
        self.copy_btn.setEnabled(False)

    def display(self,*args):
        i=self.selector.currentIndex()
        if i<0:
            return
        path,message=self.finished.get(i,(None,''))
        self.reload_btn.setEnabled(i in self.finished)
        if not path:
            self.clear_ui()
            self.drop_title.setText(ui_text('無法檢查') if message else ui_text('正在檢查網格…'))
            self.drop_note.setText(message or self.paths[i].name)
            self.verdict.setText(ui_text('未完成') if message else ui_text('等待結果'))
            self.description.setText(ui_text('可重新選取檔案。') if message else ui_text('完成後會自動顯示標記。'))
            return
        with np.load(path,allow_pickle=False) as archive:
            self.data=d={k:archive[k] for k in archive.files}
        self.deck.setCurrentIndex(1)
        self.copy_btn.setEnabled(True)
        title,color=self.result(d)
        if self.teaLight.isChecked():color={'#ff797e':'#AD2431','#81c88a':'#23643B','#ffbd61':'#8D4803'}.get(color,color)
        self.verdict.setText(title)
        self.verdict.setStyleSheet('color:'+color+';font-weight:bold;font-size:18px;')
        dims=' × '.join(f'{n:.2f}' for n in np.ptp(d['vertices'],axis=0))
        self.dims.setText(dims+' mm')
        self.stats.setText(ui_text('{} 個三角面   ·   {} 個殼體').format(f"{len(d['faces']):,}", f"{int(d['shells']):,}"))
        for k,(b,n) in self.rows.items():
            total=len(d[k])
            n.setText(f'{total:,}' if k!='intersect' or d['complete'] else ui_text('未完成'))
            if n.text()==ui_text('未完成'):
                color='#ffbd61'
            elif not total:
                color='#81c88a'
            else:
                color='#ffb465' if k in ADVISORY else '#ff797e'
            if self.teaLight.isChecked():color={'#ff797e':'#AD2431','#81c88a':'#23643B','#ffb465':'#8D4500'}.get(color,color)
            n.setStyleSheet(f'color:{color};font-weight:600;')
            b.setEnabled(bool(total))
        self.active_key=None
        self.filter(None)

    def filter(self,key):
        if self.data is None:
            return
        self.active_key=None if self.active_key==key else key
        for name,(b,n) in self.rows.items():
            b.setChecked(name==self.active_key)
        keys=[self.active_key] if self.active_key else [k for k in reversed(CHECKS) if len(self.data[k])]
        if self.active_key:
            msg=CHECKS[self.active_key][2]+ui_text(' 再點一次顯示全部。')
        elif not self.data['complete']:
            msg=ui_text('候選面對過多，未完成自相交檢查。其餘項目已完成。')
        elif any(k not in ADVISORY for k in keys):
            msg=ui_text('點選有數量的項目篩選，按「下一處」放大定位。')
        elif len(self.data['reversed']) or self.data['shells']>1:
            msg=ui_text('包含多個殼體或反向殼，請確認是否為預期的零件或內腔。')
        elif keys:
            msg=ui_text('細長面可能來自曲面或平面分割。按「下一處」放大定位。')
        else:
            msg=ui_text('本次網格檢查未發現異常。')
        self.description.setText(msg)
        self.focus_index=-1
        self.position.setText('')
        self.prev.setEnabled(bool(keys))
        self.next.setEnabled(bool(keys))
        self.focus_key=keys[-1] if keys else None
        for view in self.views:
            view.set_data(self.data,keys)

    def focus_issue(self,step):
        if not self.focus_key:
            return
        if not self.active_key:
            self.filter(self.focus_key)
        groups=marks_for(self.data,self.focus_key)
        start=0 if self.focus_index<0 and step<0 else self.focus_index
        self.focus_index=(start+step)%len(groups)
        self.position.setText(f'{self.focus_index+1}/{len(groups)}')
        for v in self.views:
            v.focus=groups[self.focus_index]
            v.highlight=v.focus
            v.refresh()

    def reset(self):
        self.position.setText('')
        self.focus_index=-1
        for v in self.views:
            v.focus=None
            v.highlight=None
            v.reset()

    def toggle_wire(self,on):
        for v in self.views:
            v.wire=on
            v.refresh()

    def change_view(self,*args):
        mode=self.mode.currentIndex()
        for i,box in enumerate(self.boxes):
            box.setVisible(i in [(0,1),(2,),(1,),(0,),(3,)][mode])
        self.help.setText((ui_text('左鍵旋轉，右鍵平移') if mode==1 else ui_text('拖曳平移'))+ui_text('   ·   滾輪縮放   ·   雙擊回到全圖'))

    def copy_report(self):
        if self.data is None:
            return
        lines=[self.paths[self.selector.currentIndex()].name,self.verdict.text(),self.dims.text(), self.stats.text()]
        for key,(btn,num) in self.rows.items():
            lines.append(btn.text()+'  '+num.text())
        lines.append(ui_text('尺寸以 mm 解讀。極細長面採最長邊／對應高度 > 1000。'))
        QApplication.clipboard().setText('\n'.join(lines))
        self.status.setText(ui_text('已複製檢查結果。'))

    def closeEvent(self,event):
        self.progress_timer.stop()
        if self.proc:
            self.queue.clear()
            self.proc.blockSignals(True)
            self.proc.kill()
            self.proc.waitForFinished(3000)
            self.proc=None
        self.temp.cleanup()
        event.accept()


def main():
    app=QApplication(sys.argv[:1])
    from jc_font import install_font
    install_font(app)
    app.setStyle('Fusion')
    app.setStyleSheet(STYLE)
    win=Window()
    win.show()
    ready = os.getenv('JC_UI_READY_FILE')
    if ready:
        QTimer.singleShot(0, lambda: Path(ready).touch())
    if sys.argv[1:]:
        win.enqueue(sys.argv[1:])
    return app.exec()


if __name__=='__main__':
    sys.exit(main())
