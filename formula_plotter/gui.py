from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QColor
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QCheckBox, QColorDialog, QComboBox, QDoubleSpinBox,
    QFileDialog, QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QSplitter, QTabWidget, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure

from .exporter import PlotExporter
from .models import AnnotationSpec, FillSpec, FunctionSpec, GuideLine, PlotSettings, PointSpec, Project
from .persistence import ProjectStore
from .renderer import PlotRenderer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("数式グラフ作成")
        self.resize(1380, 820)
        self.project = Project()
        self.current_path: str | None = None
        self.figure = Figure(figsize=(8, 5), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.renderer = PlotRenderer(self.figure)
        self._build_ui()
        self.load_to_ui()
        self.draw()

    def _build_ui(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self._functions_tab(), "数式")
        self.tabs.addTab(self._axes_tab(), "軸")
        self.tabs.addTab(self._display_tab(), "表示")
        self.tabs.addTab(self._extras_tab(), "注釈")
        self.tabs.addTab(self._output_tab(), "出力")
        left = QWidget(); layout = QVBoxLayout(left); layout.addWidget(self.tabs)
        bar = QHBoxLayout()
        self.auto_update = QCheckBox("自動更新")
        draw = QPushButton("描画"); draw.setDefault(True); draw.clicked.connect(self.draw)
        bar.addWidget(self.auto_update); bar.addStretch(); bar.addWidget(draw); layout.addLayout(bar)
        graph = QWidget(); gl = QVBoxLayout(graph); gl.addWidget(NavigationToolbar2QT(self.canvas, self)); gl.addWidget(self.canvas)
        splitter = QSplitter(); splitter.addWidget(left); splitter.addWidget(graph); splitter.setSizes([510, 870])
        self.setCentralWidget(splitter)
        self.statusBar().showMessage("準備完了")
        file_menu = self.menuBar().addMenu("ファイル")
        for text, slot, shortcut in [("新規", self.new_project, "Ctrl+N"), ("開く…", self.open_project, "Ctrl+O"),
                                     ("保存", self.save_project, "Ctrl+S"), ("名前を付けて保存…", self.save_as, "Ctrl+Shift+S")]:
            action = QAction(text, self); action.setShortcut(shortcut); action.triggered.connect(slot); file_menu.addAction(action)

    def _functions_tab(self):
        w = QWidget(); l = QVBoxLayout(w)
        self.function_table = QTableWidget(0, 6); self.function_table.setHorizontalHeaderLabels(["表示", "数式", "色", "線種", "太さ", "凡例名"])
        self.function_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.function_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self.function_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.function_table.cellChanged.connect(self._changed)
        l.addWidget(QLabel("例: y=x^2, y=sin(x), x^2+y^2=25")); l.addWidget(self.function_table)
        row = QHBoxLayout(); add = QPushButton("＋ 関数を追加"); delete = QPushButton("削除")
        add.clicked.connect(lambda: self._add_function_row(FunctionSpec(expression="y = sin(x)"))); delete.clicked.connect(self._delete_function)
        row.addWidget(add); row.addWidget(delete); l.addLayout(row); return w

    def _axes_tab(self):
        w = QWidget(); f = QFormLayout(w)
        self.ranges = {}
        for name, label in [("xmin", "X最小値"), ("xmax", "X最大値"), ("ymin", "Y最小値"), ("ymax", "Y最大値")]:
            spin = QDoubleSpinBox(); spin.setRange(-1e9, 1e9); spin.setDecimals(4); self.ranges[name] = spin; f.addRow(label, spin)
        self.auto_x = QCheckBox("X軸だけ自動"); self.auto_y = QCheckBox("Y軸だけ自動")
        self.equal = QCheckBox("X = Y（1:1）"); self.textbook = QCheckBox("軸を原点で交差")
        f.addRow(self.auto_x); f.addRow(self.auto_y); f.addRow(self.equal); f.addRow(self.textbook)
        auto = QPushButton("X/Yを自動にする"); auto.clicked.connect(lambda: (self.auto_x.setChecked(True), self.auto_y.setChecked(True), self._changed()))
        f.addRow(auto); return w

    def _display_tab(self):
        w = QWidget(); f = QFormLayout(w)
        self.title = QLineEdit(); self.xlabel = QLineEdit(); self.ylabel = QLineEdit()
        self.title_size = QSpinBox(); self.title_size.setRange(6, 48); self.label_size = QSpinBox(); self.label_size.setRange(6, 36); self.tick_size = QSpinBox(); self.tick_size.setRange(6, 30)
        self.grid = QCheckBox(); self.minor_grid = QCheckBox(); self.legend = QCheckBox()
        self.grid_style = QComboBox(); self.grid_style.addItems([":", "--", "-", "-."])
        self.legend_location = QComboBox(); self.legend_location.addItems(["best", "upper right", "upper left", "lower right", "lower left", "center"])
        self.background = QLineEdit(); color = QPushButton("色を選択"); color.clicked.connect(self._choose_background)
        bg = QHBoxLayout(); bg.addWidget(self.background); bg.addWidget(color)
        self.width = QDoubleSpinBox(); self.width.setRange(2, 30); self.height = QDoubleSpinBox(); self.height.setRange(2, 30)
        self.preset = QComboBox(); self.preset.addItems(["標準", "技術資料", "数学グラフ", "モノクロ印刷"]); self.preset.currentTextChanged.connect(self.apply_preset)
        for label, field in [("プリセット", self.preset), ("グラフタイトル", self.title), ("X軸ラベル", self.xlabel), ("Y軸ラベル", self.ylabel), ("タイトル文字サイズ", self.title_size), ("軸ラベル文字サイズ", self.label_size), ("目盛文字サイズ", self.tick_size), ("グリッド", self.grid), ("補助目盛グリッド", self.minor_grid), ("グリッド線種", self.grid_style), ("凡例", self.legend), ("凡例位置", self.legend_location)]: f.addRow(label, field)
        f.addRow("背景色", bg); f.addRow("幅（inch）", self.width); f.addRow("高さ（inch）", self.height); return w

    def _extras_tab(self):
        w = QWidget(); l = QVBoxLayout(w)
        self.extra_table = QTableWidget(0, 6); self.extra_table.setHorizontalHeaderLabels(["種類", "値1/X", "値2/Y", "色/文字", "サイズ", "ラベル"]); self.extra_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch); l.addWidget(self.extra_table)
        buttons = QHBoxLayout()
        for text, kind in [("水平線", "水平線"), ("垂直線", "垂直線"), ("点", "点"), ("注釈", "注釈"), ("X領域", "X領域"), ("Y領域", "Y領域")]:
            b = QPushButton(text); b.clicked.connect(lambda _, k=kind: self._add_extra_row(k)); buttons.addWidget(b)
        delete = QPushButton("削除"); delete.clicked.connect(lambda: self.extra_table.removeRow(self.extra_table.currentRow()) if self.extra_table.currentRow() >= 0 else None); buttons.addWidget(delete); l.addLayout(buttons); return w

    def _output_tab(self):
        w = QWidget(); f = QFormLayout(w); self.paper = QComboBox(); self.paper.addItem("グラフサイズそのまま", "graph"); self.paper.addItem("A4縦", "a4_portrait"); self.paper.addItem("A4横", "a4_landscape")
        self.dpi = QComboBox(); self.dpi.addItems(["150", "300", "600"]); self.dpi.setCurrentText("300")
        export = QPushButton("PDF / PNG / SVGを書き出す…"); export.clicked.connect(self.export)
        f.addRow("PDF用紙サイズ", self.paper); f.addRow("PNG解像度 (dpi)", self.dpi); f.addRow(export); return w

    def _add_function_row(self, item):
        r = self.function_table.rowCount(); self.function_table.insertRow(r)
        visible = QTableWidgetItem(); visible.setCheckState(Qt.Checked if item.visible else Qt.Unchecked); self.function_table.setItem(r, 0, visible)
        for c, value in enumerate([item.expression, item.color, item.linestyle, str(item.linewidth), item.label], 1): self.function_table.setItem(r, c, QTableWidgetItem(value))

    def _add_extra_row(self, kind, values=None):
        defaults = values or [kind, "0", "1" if "領域" in kind else "0", "注釈" if kind == "注釈" else "#dc2626", "45", ""]
        r = self.extra_table.rowCount(); self.extra_table.insertRow(r)
        for c, value in enumerate(defaults): self.extra_table.setItem(r, c, QTableWidgetItem(str(value)))

    def _delete_function(self):
        if self.function_table.currentRow() >= 0: self.function_table.removeRow(self.function_table.currentRow())

    def collect(self):
        funcs = []
        for r in range(self.function_table.rowCount()):
            get = lambda c: self.function_table.item(r, c).text() if self.function_table.item(r, c) else ""
            funcs.append(FunctionSpec(get(1), self.function_table.item(r, 0).checkState().value == 2, get(2) or "#2563eb", get(3) or "-", float(get(4) or 2), get(5)))
        s = PlotSettings(title=self.title.text(), xlabel=self.xlabel.text(), ylabel=self.ylabel.text(), **{k: v.value() for k, v in self.ranges.items()}, auto_x=self.auto_x.isChecked(), auto_y=self.auto_y.isChecked(), grid=self.grid.isChecked(), minor_grid=self.minor_grid.isChecked(), grid_linestyle=self.grid_style.currentText(), legend=self.legend.isChecked(), legend_location=self.legend_location.currentText(), textbook_axes=self.textbook.isChecked(), equal_aspect=self.equal.isChecked(), background=self.background.text() or "#ffffff", title_size=self.title_size.value(), label_size=self.label_size.value(), tick_size=self.tick_size.value(), width=self.width.value(), height=self.height.value())
        guides=[]; points=[]; notes=[]; fills=[]
        for r in range(self.extra_table.rowCount()):
            v=[self.extra_table.item(r,c).text() if self.extra_table.item(r,c) else "" for c in range(6)]; kind=v[0]
            if kind in ("水平線", "垂直線"): guides.append(GuideLine("horizontal" if kind=="水平線" else "vertical", float(v[1]), v[3] or "#dc2626", label=v[5]))
            elif kind=="点": points.append(PointSpec(float(v[1]),float(v[2]),v[3] or "#dc2626",float(v[4] or 45),label=v[5]))
            elif kind=="注釈": notes.append(AnnotationSpec(v[3],float(v[1]),float(v[2]),True))
            elif kind in ("X領域","Y領域"): fills.append(FillSpec(kind[0].lower(),float(v[1]),float(v[2]),v[3] or "#93c5fd",label=v[5]))
        self.project=Project(funcs,guides,points,notes,fills,s)

    def load_to_ui(self):
        self.function_table.setRowCount(0)
        for v in self.project.functions: self._add_function_row(v)
        s=self.project.settings
        for k,w in self.ranges.items(): w.setValue(getattr(s,k))
        for w,val in [(self.auto_x,s.auto_x),(self.auto_y,s.auto_y),(self.grid,s.grid),(self.minor_grid,s.minor_grid),(self.legend,s.legend),(self.equal,s.equal_aspect),(self.textbook,s.textbook_axes)]: w.setChecked(val)
        for w,val in [(self.title,s.title),(self.xlabel,s.xlabel),(self.ylabel,s.ylabel),(self.background,s.background)]: w.setText(val)
        for w,val in [(self.title_size,s.title_size),(self.label_size,s.label_size),(self.tick_size,s.tick_size)]: w.setValue(val)
        self.width.setValue(s.width); self.height.setValue(s.height); self.grid_style.setCurrentText(s.grid_linestyle); self.legend_location.setCurrentText(s.legend_location)
        self.extra_table.setRowCount(0)
        for g in self.project.guides: self._add_extra_row("水平線" if g.orientation=="horizontal" else "垂直線", ["水平線" if g.orientation=="horizontal" else "垂直線",g.value,0,g.color,0,g.label])
        for p in self.project.points: self._add_extra_row("点",["点",p.x,p.y,p.color,p.size,p.label])
        for n in self.project.annotations: self._add_extra_row("注釈",["注釈",n.x,n.y,n.text,0,""])
        for a in self.project.fills: self._add_extra_row(a.axis.upper()+"領域",[a.axis.upper()+"領域",a.minimum,a.maximum,a.color,0,a.label])

    def draw(self):
        try:
            self.collect(); errors=self.renderer.render(self.project); self.canvas.draw_idle()
            self.statusBar().showMessage(" / ".join(errors) if errors else "描画しました", 8000)
            if errors: QMessageBox.warning(self,"数式エラー","\n".join(errors))
        except Exception as exc: QMessageBox.warning(self,"入力エラー",f"設定または数式を確認してください。\n{exc}")

    def _changed(self):
        if self.auto_update.isChecked(): QTimer.singleShot(150,self.draw)

    def _choose_background(self):
        c=QColorDialog.getColor(QColor(self.background.text()),self); self.background.setText(c.name() if c.isValid() else self.background.text()); self._changed()

    def apply_preset(self,name):
        if not hasattr(self,"background"): return
        if name=="技術資料": self.background.setText("#ffffff"); self.grid.setChecked(True); self.grid_style.setCurrentText(":"); self.title_size.setValue(16)
        elif name=="数学グラフ": self.textbook.setChecked(True); self.equal.setChecked(True); self.grid.setChecked(True)
        elif name=="モノクロ印刷": self.background.setText("#ffffff"); self.grid_style.setCurrentText("--")
        elif name=="標準": self.textbook.setChecked(False); self.equal.setChecked(False)

    def new_project(self): self.project=Project(); self.current_path=None; self.load_to_ui(); self.draw()
    def open_project(self):
        path,_=QFileDialog.getOpenFileName(self,"プロジェクトを開く","","JSON (*.json)")
        if path:
            try: self.project=ProjectStore.load(path); self.current_path=path; self.load_to_ui(); self.draw()
            except Exception as exc: QMessageBox.critical(self,"読込エラー",str(exc))
    def save_project(self):
        if not self.current_path: return self.save_as()
        self.collect(); ProjectStore.save(self.project,self.current_path); self.statusBar().showMessage("保存しました",3000)
    def save_as(self):
        path,_=QFileDialog.getSaveFileName(self,"名前を付けて保存","graph.json","JSON (*.json)")
        if path: self.current_path=path; self.save_project()
    def export(self):
        path,_=QFileDialog.getSaveFileName(self,"グラフを書き出す","graph.pdf","PDF (*.pdf);;PNG (*.png);;SVG (*.svg)")
        if path:
            self.draw()
            try: PlotExporter.save(self.figure,path,int(self.dpi.currentText()),self.paper.currentData()); self.statusBar().showMessage(f"保存しました: {path}",5000)
            except Exception as exc: QMessageBox.critical(self,"出力エラー",str(exc))


def run():
    app=QApplication.instance() or QApplication([]); app.setApplicationName("数式グラフ作成"); window=MainWindow(); window.show(); return app.exec()
