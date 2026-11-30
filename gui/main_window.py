"""
Главное окно — без галереи, с медиа-сеткой.
"""
import os
import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QListWidget, QListWidgetItem,
    QSplitter, QMessageBox, QDialog, QDialogButtonBox,
    QTextEdit, QGroupBox, QGridLayout, QFrame, QScrollArea, QSizePolicy
)
from PyQt5.QtGui import QFont, QDragEnterEvent, QDropEvent
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices
from core.handler import HandlerRouter

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OpenEverything")
        self.setMinimumSize(900, 650)
        self.setAcceptDrops(True)
        self.router = HandlerRouter()
        self._register_handlers()
        self._recent_files = []
        self._media_grid = None
        self._setup_ui()

    def _register_handlers(self):
        from handlers.archive import ArchiveHandler
        from handlers.image import ImageHandler
        from handlers.text import TextHandler, CodeHandler
        from handlers.document import DocumentHandler
        from handlers.pdf import PdfHandler
        from handlers.pptx import PptxHandler
        self.router.register(ArchiveHandler())
        self.router.register(ImageHandler())
        self.router.register(TextHandler())
        self.router.register(CodeHandler())
        self.router.register(DocumentHandler())
        self.router.register(PdfHandler())
        self.router.register(PptxHandler())

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(10)

        top = QHBoxLayout()
        title = QLabel("OpenEverything")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color:#0e639c;")
        top.addWidget(title)
        top.addStretch()

        about = QPushButton("ℹ️ О программе")
        about.setFont(QFont("Segoe UI", 10))
        about.setStyleSheet("background:#2d2d30;color:white;border:1px solid #3e3e42;border-radius:6px;padding:8px 16px;")
        about.clicked.connect(self._show_about)
        top.addWidget(about)

        multi_btn = QPushButton("📂 Выбрать много файлов...")
        multi_btn.setFont(QFont("Segoe UI", 10))
        multi_btn.setStyleSheet("background:#238636;color:white;border:none;border-radius:6px;padding:8px 20px;")
        multi_btn.clicked.connect(self._open_multiple_files)
        top.addWidget(multi_btn)

        game_btn = QPushButton("🎮 Конвертер в EXE")
        game_btn.setFont(QFont("Segoe UI", 10))
        game_btn.setStyleSheet("background:#6e40c9;color:white;border:none;border-radius:6px;padding:8px 20px;")
        game_btn.clicked.connect(self._open_game_converter)
        top.addWidget(game_btn)

        open_btn = QPushButton("📂 Открыть файл...")
        open_btn.setFont(QFont("Segoe UI", 10))
        open_btn.setStyleSheet("background:#0e639c;color:white;border:none;border-radius:6px;padding:8px 20px;")
        open_btn.clicked.connect(self._open_file_dialog)
        top.addWidget(open_btn)
        main.addLayout(top)

        splitter = QSplitter(Qt.Vertical)

        self.view_scroll = QScrollArea()
        self.view_scroll.setWidgetResizable(True)
        self.view_scroll.setStyleSheet("QScrollArea{background:#1e1e1e;border:2px dashed #333;border-radius:8px;min-height:300px;}")
        ph = QLabel("Перетащите файл сюда или нажмите 'Открыть файл'")
        ph.setAlignment(Qt.AlignCenter)
        ph.setFont(QFont("Segoe UI", 14))
        ph.setStyleSheet("color:#666;")
        ph.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.view_scroll.setWidget(ph)
        splitter.addWidget(self.view_scroll)

        hist_lbl = QLabel("Недавние файлы:")
        hist_lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
        hist_lbl.setStyleSheet("color:#888;padding:5px 0;")
        self.history_list = QListWidget()
        self.history_list.setFont(QFont("Consolas", 9))
        self.history_list.setMaximumHeight(120)
        self.history_list.setStyleSheet("QListWidget{background:#252526;color:#ccc;border:1px solid #333;border-radius:4px;padding:4px;}QListWidget::item{padding:4px 8px;border-bottom:1px solid #2a2a2a;}QListWidget::item:hover{background:#2a2a2a;}QListWidget::item:selected{background:#094771;}")
        self.history_list.itemDoubleClicked.connect(self._open_from_history)
        splitter.addWidget(hist_lbl)
        splitter.addWidget(self.history_list)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        main.addWidget(splitter)
        self.statusBar().showMessage("Готово. Перетащите файл или выберите много файлов.")

    def _open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Все файлы (*)")
        if path:
            self._open_file(path)

    def _open_multiple_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Выбрать много файлов", "", "Все файлы (*)")
        if not paths:
            return
        if self._media_grid is None:
            from gui.media_grid import MediaGrid
            self._media_grid = MediaGrid()
            self._media_grid.file_selected.connect(self._open_file)
            self._media_grid.setParent(self)
            self._media_grid.move(100, 100)
            self._media_grid.resize(800, 600)
        self._media_grid.add_files(paths)
        self._media_grid.show()
        self._media_grid.raise_()
        self._media_grid.activateWindow()

    def _open_game_converter(self):
        try:
            from gui.game_converter import GameConverter
            dlg = GameConverter(self)
            dlg.show()
            dlg.raise_()
            dlg.activateWindow()
        except Exception as e:
            import traceback
            error_text = f"Не удалось открыть конвертер:\n{e}\n\n{traceback.format_exc()}"
            QMessageBox.critical(self, "Ошибка", error_text)

    def _open_file(self, file_path):
        if not os.path.isfile(file_path):
            QMessageBox.warning(self, "Ошибка", f"Файл не найден:\n{file_path}")
            return
        try:
            widget = self.router.handle_file(file_path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть:\n{e}")
            return
        self.view_scroll.setWidget(widget)
        self.view_scroll.setStyleSheet("QScrollArea{background:#1e1e1e;border:1px solid #333;border-radius:8px;min-height:300px;}")
        self.statusBar().showMessage(f"Открыт: {os.path.basename(file_path)}")
        self._add_to_history(file_path)

    def _add_to_history(self, fp):
        fp = os.path.abspath(fp)
        self._recent_files = [f for f in self._recent_files if os.path.abspath(f) != fp]
        self._recent_files.insert(0, fp)
        self._recent_files = self._recent_files[:20]
        self._update_history()

    def _update_history(self):
        self.history_list.clear()
        for f in self._recent_files:
            item = QListWidgetItem(f"📄 {os.path.basename(f)}")
            item.setData(Qt.UserRole, f)
            self.history_list.addItem(item)

    def _open_from_history(self, item):
        fp = item.data(Qt.UserRole)
        if fp:
            self._open_file(fp)

    def _show_about(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("О программе — OpenEverything")
        dlg.setMinimumSize(500, 400)
        dlg.setStyleSheet("QDialog{background:#1e1e1e;}QLabel{color:#d4d4d4;}")
        lay = QVBoxLayout(dlg)
        t = QLabel("📦 OpenEverything")
        t.setFont(QFont("Segoe UI", 22, QFont.Bold))
        t.setStyleSheet("color:#0e639c;padding:10px 0;")
        lay.addWidget(t)
        d = QLabel("Универсальный просмотрщик файлов. Открывает 200+ форматов.")
        d.setFont(QFont("Segoe UI", 11))
        d.setWordWrap(True)
        lay.addWidget(d)
        b = QDialogButtonBox(QDialogButtonBox.Ok)
        b.accepted.connect(dlg.accept)
        lay.addWidget(b)
        dlg.exec_()

    # ---- Drag & Drop ----
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.view_scroll.setStyleSheet("QScrollArea{background:#1a2a3a;border:2px dashed #0e639c;border-radius:8px;min-height:300px;}")

    def dragLeaveEvent(self, event):
        self.view_scroll.setStyleSheet("QScrollArea{background:#1e1e1e;border:2px dashed #333;border-radius:8px;min-height:300px;}")

    def dropEvent(self, event: QDropEvent):
        self.view_scroll.setStyleSheet("QScrollArea{background:#1e1e1e;border:2px dashed #333;border-radius:8px;min-height:300px;}")
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path and os.path.isfile(path):
                self._open_file(path)
                return

    def keyPressEvent(self, event):
        if self._media_grid and self._media_grid.isVisible():
            if event.key() in (Qt.Key_Left, Qt.Key_Right):
                self._media_grid._nav(-1 if event.key() == Qt.Key_Left else 1)
                return
        super().keyPressEvent(event)
