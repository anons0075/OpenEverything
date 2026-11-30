"""
Медиа-сетка: много файлов сразу, стрелки, сворачивание, видео играет.
"""
import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QGridLayout, QFrame, QMessageBox, QFileDialog,
    QSizePolicy)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt, QSize

PHOTO_EXTS = {'.png','.jpg','.jpeg','.gif','.bmp','.webp','.svg','.tiff','.tif','.ico'}
VIDEO_EXTS = {'.mp4','.avi','.mkv','.mov','.wmv','.flv','.webm','.m4v','.mpeg','.mpg','.3gp'}
ALL_EXTS = PHOTO_EXTS | VIDEO_EXTS

def _icon(cat):
    return {'photo':'📷','video':'🎬'}.get(cat,'📁')

class Thumb(QLabel):
    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.path = path
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(160, 160)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("border:2px solid #333;border-radius:8px;background:#252526;")
        ext = os.path.splitext(path)[1].lower()
        if ext in PHOTO_EXTS:
            pm = QPixmap(path).scaled(150,150,Qt.KeepAspectRatio,Qt.SmoothTransformation)
            if not pm.isNull():
                self.setPixmap(pm)
            else:
                self.setText(_icon('photo'))
                self.setStyleSheet("font-size:48px;border:2px solid #333;border-radius:8px;background:#252526;")
        else:
            self.setText(_icon('video'))
            self.setStyleSheet("font-size:48px;border:2px solid #333;border-radius:8px;background:#252526;")

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.path)
        super().mousePressEvent(e)

    def hoverEnterEvent(self, e):
        self.setStyleSheet("border:2px solid #0e639c;border-radius:8px;background:#2d2d30;")
        super().hoverEnterEvent(e)

    def hoverLeaveEvent(self, e):
        self.setStyleSheet("border:2px solid #333;border-radius:8px;background:#252526;")
        super().hoverLeaveEvent(e)

class MediaGrid(QWidget):
    """Сетка фото/видео с навигацией стрелками."""
    file_selected = Qt.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._files = []
        self._current = -1
        self._thumbs = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Верхняя панель
        top = QHBoxLayout()
        self.title_lbl = QLabel("📷 Медиа-сетка")
        self.title_lbl.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.title_lbl.setStyleSheet("color:#0e639c;")
        top.addWidget(self.title_lbl)
        top.addStretch()

        self.info_lbl = QLabel("Нажми 'Выбрать файлы'")
        self.info_lbl.setFont(QFont("Segoe UI", 10))
        self.info_lbl.setStyleSheet("color:#888;")
        top.addWidget(self.info_lbl)
        layout.addLayout(top)

        # Сетка
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("QScrollArea{background:#1e1e1e;border:none;}")

        grid_w = QWidget()
        self.grid = QGridLayout(grid_w)
        self.grid.setSpacing(10)
        self.grid.setContentsMargins(10, 10, 10, 10)
        scroll.setWidget(grid_w)
        layout.addWidget(scroll)

        # Навигация
        nav = QHBoxLayout()
        prev = QPushButton("◀ Назад")
        prev.setFont(QFont("Segoe UI", 10))
        prev.setStyleSheet("background:#2d2d30;color:white;border:1px solid #3e3e42;border-radius:6px;padding:8px 16px;")
        prev.clicked.connect(lambda: self._nav(-1))
        prev.setEnabled(False)
        self.prev_btn = prev
        nav.addWidget(prev)

        nav.addStretch()

        next_btn = QPushButton("Далее ▶")
        next_btn.setFont(QFont("Segoe UI", 10))
        next_btn.setStyleSheet("background:#2d2d30;color:white;border:1px solid #3e3e42;border-radius:6px;padding:8px 16px;")
        next_btn.clicked.connect(lambda: self._nav(1))
        next_btn.setEnabled(False)
        self.next_btn = next_btn
        nav.addWidget(next_btn)
        layout.addLayout(nav)

    def add_files(self, paths):
        """Добавить файлы в сетку."""
        media = [p for p in paths if os.path.splitext(p)[1].lower() in ALL_EXTS]
        if not media:
            QMessageBox.information(self, "Инфо", "Нет фото или видео файлов")
            return
        self._files = media
        self._current = 0
        self._show_current()
        self._fill_grid()

    def _fill_grid(self):
        for i in range(self.grid.count()):
            w = self.grid.itemAt(i).widget()
            if w: w.deleteLater()
        self._thumbs = []
        for i, p in enumerate(self._files):
            t = Thumb(p)
            t.clicked.connect(lambda _, path=p: self._select(path))
            row = i // 5
            col = i % 5
            self.grid.addWidget(t, row, col)
            self._thumbs.append(t)

    def _show_current(self):
        if not self._files: return
        p = self._files[self._current]
        ext = os.path.splitext(p)[1].lower()
        cat = 'photo' if ext in PHOTO_EXTS else 'video'
        self.title_lbl.setText(f"{_icon(cat)} {os.path.basename(p)} ({self._current+1}/{len(self._files)})")
        self.prev_btn.setEnabled(self._current > 0)
        self.next_btn.setEnabled(self._current < len(self._files)-1)

    def _select(self, path):
        idx = self._files.index(path) if path in self._files else 0
        self._current = idx
        self._show_current()
        self.file_selected.emit(path)

    def _nav(self, d):
        if not self._files: return
        self._current = (self._current + d) % len(self._files)
        self._show_current()
        self.file_selected.emit(self._files[self._current])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Left:
            self._nav(-1)
        elif event.key() == Qt.Key_Right:
            self._nav(1)
        else:
            super().keyPressEvent(event)
