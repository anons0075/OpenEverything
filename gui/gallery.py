"""
Медиа-галерея: столбики с фото/видео/музыкой, стрелки, сворачивание.
"""

import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGridLayout, QFrame, QSplitter, QMessageBox,
    QFileDialog, QGroupBox, QComboBox, QSizePolicy
)
from PyQt5.QtGui import QPixmap, QIcon, QFont
from PyQt5.QtCore import Qt, QSize, pyqtSignal

# Расширения для каждой категории
PHOTO_EXTS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.svg', '.tiff', '.tif', '.ico'}
VIDEO_EXTS = {'.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg', '.mpg', '.3gp'}
AUDIO_EXTS = {'.mp3', '.wav', '.ogg', '.flac', '.aac', '.wma', '.m4a', '.opus', '.aiff', '.ape'}
DOC_EXTS = {'.txt', '.md', '.pdf', '.docx', '.doc', '.pptx', '.ppt', '.json', '.csv', '.log'}


def _get_category(ext: str):
    ext = ext.lower()
    if ext in PHOTO_EXTS:
        return 'photos'
    if ext in VIDEO_EXTS:
        return 'videos'
    if ext in AUDIO_EXTS:
        return 'audio'
    return 'docs'


def _category_icon(cat: str) -> str:
    icons = {'photos': '📷', 'videos': '🎬', 'audio': '🎵', 'docs': '📄'}
    return icons.get(cat, '📁')


def _category_name(cat: str) -> str:
    names = {'photos': 'Фото', 'videos': 'Видео', 'audio': 'Аудио', 'docs': 'Документы'}
    return names.get(cat, cat)


class MediaThumb(QLabel):
    """Миниатюра медиафайла."""
    clicked = pyqtSignal(str)  # path

    def __init__(self, file_path: str, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(120, 120)
        self.setAlignment(Qt.AlignCenter)
        self._update_thumb()

    def _update_thumb(self):
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext in PHOTO_EXTS:
            pixmap = QPixmap(self.file_path).scaled(110, 110, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            if not pixmap.isNull():
                self.setPixmap(pixmap)
                return
        # Иконка для остальных
        icon = QLabel(_category_icon(_get_category(ext)))
        icon.setStyleSheet("font-size: 48px;")
        self.setText(icon.text())
        self.setStyleSheet("""
            background-color: #252526;
            border: 1px solid #333;
            border-radius: 8px;
            font-size: 48px;
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.file_path)
        super().mousePressEvent(event)

    def hoverEnterEvent(self, event):
        self.setStyleSheet("""
            background-color: #2d2d30;
            border: 2px solid #0e639c;
            border-radius: 8px;
        """)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.setStyleSheet("""
            background-color: #252526;
            border: 1px solid #333;
            border-radius: 8px;
        """)
        super().hoverLeaveEvent(event)


class GalleryColumn(QFrame):
    """Один столбик с медиафайлами."""

    file_selected = pyqtSignal(str)

    def __init__(self, category: str, files: list, parent=None):
        super().__init__(parent)
        self.category = category
        self.files = files
        self.current_index = -1
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # Заголовок
        header = QHBoxLayout()
        icon = QLabel(_category_icon(self.category))
        icon.setFont(QFont("Segoe UI Emoji", 16))
        header.addWidget(icon)

        title = QLabel(_category_name(self.category))
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)

        count = QLabel(f"({len(self.files)})")
        count.setFont(QFont("Segoe UI", 10))
        count.setStyleSheet("color: #888;")
        header.addWidget(count)
        header.addStretch()
        layout.addLayout(header)

        # Скролл с сеткой
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical { width: 6px; background: #252526; }
            QScrollBar::handle:vertical { background: #444; border-radius: 3px; }
        """)

        grid_widget = QWidget()
        self.grid = QGridLayout(grid_widget)
        self.grid.setSpacing(8)
        self.grid.setContentsMargins(5, 5, 5, 5)

        # Заполняем сетку
        for i, fpath in enumerate(self.files):
            thumb = MediaThumb(fpath, self)
            thumb.clicked.connect(self._on_file_click)
            row = i // 4
            col = i % 4
            self.grid.addWidget(thumb, row, col)
            # Сохраняем ссылку для навигации
            if not hasattr(self, '_thumbs'):
                self._thumbs = []
            self._thumbs.append(thumb)

        scroll.setWidget(grid_widget)
        layout.addWidget(scroll)

        # Навигация
        nav = QHBoxLayout()
        nav.setSpacing(10)

        prev_btn = QPushButton("◀")
        prev_btn.setFont(QFont("Segoe UI", 14))
        prev_btn.setFixedSize(40, 35)
        prev_btn.setStyleSheet("""
            QPushButton { background: #2d2d30; color: white; border: 1px solid #3e3e42; border-radius: 6px; }
            QPushButton:hover { background: #0e639c; }
            QPushButton:disabled { color: #555; }
        """)
        prev_btn.clicked.connect(lambda: self._navigate(-1))
        prev_btn.setEnabled(len(self.files) > 0)
        nav.addWidget(prev_btn)

        self.info_label = QLabel("Нет файлов")
        self.info_label.setFont(QFont("Segoe UI", 9))
        self.info_label.setStyleSheet("color: #888;")
        nav.addWidget(self.info_label, 1)

        next_btn = QPushButton("▶")
        next_btn.setFont(QFont("Segoe UI", 14))
        next_btn.setFixedSize(40, 35)
        next_btn.setStyleSheet("""
            QPushButton { background: #2d2d30; color: white; border: 1px solid #3e3e42; border-radius: 6px; }
            QPushButton:hover { background: #0e639c; }
            QPushButton:disabled { color: #555; }
        """)
        next_btn.clicked.connect(lambda: self._navigate(1))
        next_btn.setEnabled(len(self.files) > 0)
        nav.addWidget(next_btn)

        layout.addLayout(nav)

    def _on_file_click(self, path: str):
        idx = self.files.index(path) if path in self.files else 0
        self.current_index = idx
        self.info_label.setText(os.path.basename(path))
        self.file_selected.emit(path)

    def _navigate(self, direction: int):
        if not self.files:
            return
        self.current_index = (self.current_index + direction) % len(self.files)
        path = self.files[self.current_index]
        self.info_label.setText(os.path.basename(path))
        self.file_selected.emit(path)

    def select_by_index(self, idx: int):
        if 0 <= idx < len(self.files):
            self.current_index = idx
            path = self.files[idx]
            self.info_label.setText(os.path.basename(path))
            self.file_selected.emit(path)


class MediaGallery(QWidget):
    """Медиа-галерея с колонками."""

    file_opened = pyqtSignal(str)
    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_files = {}  # category -> [paths]
        self._columns = {}  # category -> GalleryColumn
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Верхняя панель
        top = QHBoxLayout()

        title = QLabel("🖼️ Медиа-галерея")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #0e639c;")
        top.addWidget(title)
        top.addStretch()

        # Кнопка добавить папку
        add_btn = QPushButton("📂 Добавить папку")
        add_btn.setFont(QFont("Segoe UI", 10))
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c; color: white; border: none;
                border-radius: 6px; padding: 8px 16px;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        add_btn.clicked.connect(self._add_folder)
        top.addWidget(add_btn)

        # Сворачивание
        collapse_btn = QPushButton("— Свернуть")
        collapse_btn.setFont(QFont("Segoe UI", 10))
        collapse_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d30; color: white; border: 1px solid #3e3e42;
                border-radius: 6px; padding: 8px 16px;
            }
            QPushButton:hover { background-color: #3e3e42; }
        """)
        collapse_btn.clicked.connect(self._toggle_minimize)
        top.addWidget(collapse_btn)

        layout.addLayout(top)

        # Разделитель
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setFrameShadow(QFrame.Sunken)
        sep.setStyleSheet("color: #333;")
        layout.addWidget(sep)

        # Сплиттер для колонок
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setStyleSheet("""
            QSplitter::handle { background: #333; width: 2px; }
        """)
        layout.addWidget(self.splitter)

        # Предпросмотр
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setFrameShadow(QFrame.Sunken)
        sep2.setStyleSheet("color: #333;")
        layout.addWidget(sep2)

        preview_layout = QHBoxLayout()
        self.preview_label = QLabel("Выберите файл для просмотра")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumHeight(200)
        self.preview_label.setStyleSheet("""
            background-color: #1e1e1e;
            color: #666;
            border: 2px dashed #333;
            border-radius: 8px;
            font-size: 14pt;
        """)
        self.preview_label.setWordWrap(True)
        preview_layout.addWidget(self.preview_label)
        layout.addLayout(preview_layout)

    def _add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку с медиафайлами")
        if not folder:
            return

        # Собираем файлы по категориям
        categories = {'photos': [], 'videos': [], 'audio': [], 'docs': []}
        for root, dirs, files in os.walk(folder):
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                cat = _get_category(ext)
                fpath = os.path.join(root, fname)
                categories[cat].append(fpath)

        # Обновляем
        self._current_files = categories
        self._update_columns()

    def _update_columns(self):
        # Очищаем старые колонки
        for col in self._columns.values():
            self.splitter.removeWidget(col)
            col.deleteLater()
        self._columns.clear()

        # Создаём новые
        for cat, files in self._current_files.items():
            if not files:
                continue
            col = GalleryColumn(cat, files)
            col.file_selected.connect(self._on_file_selected)
            self._columns[cat] = col
            self.splitter.addWidget(col)

        # Настраиваем пропорции
        sizes = []
        for i in range(self.splitter.count()):
            sizes.append(300)
        self.splitter.setSizes(sizes)

    def _on_file_selected(self, path: str):
        self.file_opened.emit(path)
        self._update_preview(path)

    def _update_preview(self, path: str):
        ext = os.path.splitext(path)[1].lower()
        name = os.path.basename(path)

        if ext in PHOTO_EXTS:
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                self.preview_label.setPixmap(
                    pixmap.scaled(600, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                )
                self.preview_label.setText("")
                self.preview_label.setStyleSheet("""
                    background-color: #1e1e1e;
                    border: 2px solid #0e639c;
                    border-radius: 8px;
                """)
                return

        self.preview_label.setText(f"📄 {name}\n\n{os.path.getsize(path) / 1024 / 1024:.1f} MB")
        self.preview_label.setStyleSheet("""
            background-color: #1e1e1e;
            color: #666;
            border: 2px dashed #333;
            border-radius: 8px;
            font-size: 14pt;
        """)

    def _toggle_minimize(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()

    def navigate_current(self, direction: int):
        """Навигация стрелками."""
        for col in self._columns.values():
            if col.current_index >= 0:
                col._navigate(direction)
                return
