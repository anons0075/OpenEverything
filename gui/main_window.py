"""
Главное окно приложения OpenEverything.
Drag & drop + кнопка выбора файла + история открытых файлов + кнопка «О программе».
"""

import os
import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QListWidget, QListWidgetItem,
    QSplitter, QMessageBox, QDialog, QDialogButtonBox,
    QTextEdit, QGroupBox, QGridLayout, QFrame
)
from PyQt5.QtGui import QFont, QDragEnterEvent, QDropEvent, QIcon
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices

from core.handler import HandlerRouter


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OpenEverything — Универсальный просмотрщик файлов")
        self.setMinimumSize(900, 650)
        self.setAcceptDrops(True)

        self.router = HandlerRouter()
        self._register_handlers()

        self._recent_files = []
        self._setup_ui()

    def _register_handlers(self):
        from handlers.archive import ArchiveHandler
        from handlers.image import ImageHandler
        from handlers.text import TextHandler, CodeHandler
        from handlers.audio import AudioHandler
        from handlers.document import DocumentHandler

        self.router.register(ArchiveHandler())
        self.router.register(ImageHandler())
        self.router.register(TextHandler())
        self.router.register(CodeHandler())
        self.router.register(AudioHandler())
        self.router.register(DocumentHandler())

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Верхняя панель
        top_bar = QHBoxLayout()

        # Заголовок
        title = QLabel("OpenEverything")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #0e639c;")
        top_bar.addWidget(title)

        top_bar.addStretch()

        # Кнопка «О программе»
        about_btn = QPushButton("ℹ️ О программе")
        about_btn.setFont(QFont("Segoe UI", 10))
        about_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d30;
                color: white;
                border: 1px solid #3e3e42;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #3e3e42;
            }
        """)
        about_btn.clicked.connect(self._show_about)
        top_bar.addWidget(about_btn)

        # Кнопка выбора файла
        open_btn = QPushButton("📂 Открыть файл...")
        open_btn.setFont(QFont("Segoe UI", 10))
        open_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        open_btn.clicked.connect(self._open_file_dialog)
        top_bar.addWidget(open_btn)

        main_layout.addLayout(top_bar)

        # Разделитель
        splitter = QSplitter(Qt.Vertical)

        # Область просмотра
        self.view_area = QLabel("Перетащите файл сюда или нажмите 'Открыть файл'")
        self.view_area.setAlignment(Qt.AlignCenter)
        self.view_area.setFont(QFont("Segoe UI", 14))
        self.view_area.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                color: #666;
                border: 2px dashed #333;
                border-radius: 8px;
                min-height: 300px;
            }
            QLabel:hover {
                border-color: #0e639c;
                color: #888;
            }
        """)
        splitter.addWidget(self.view_area)

        # История файлов
        history_label = QLabel("Недавние файлы:")
        history_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        history_label.setStyleSheet("color: #888; padding: 5px 0;")

        self.history_list = QListWidget()
        self.history_list.setFont(QFont("Consolas", 9))
        self.history_list.setMaximumHeight(120)
        self.history_list.setStyleSheet("""
            QListWidget {
                background-color: #252526;
                color: #ccc;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 4px;
            }
            QListWidget::item {
                padding: 4px 8px;
                border-bottom: 1px solid #2a2a2a;
            }
            QListWidget::item:hover {
                background-color: #2a2a2a;
            }
            QListWidget::item:selected {
                background-color: #094771;
            }
        """)
        self.history_list.itemDoubleClicked.connect(self._open_from_history)

        splitter.addWidget(history_label)
        splitter.addWidget(self.history_list)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        main_layout.addWidget(splitter)

        # Статус бар
        self.statusBar().showMessage("Готово. Перетащите файл для просмотра.")

    # ---- Drag & Drop ----

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls() or event.mimeData().hasFormat("text/uri-list"):
            event.acceptProposedAction()
            self.view_area.setStyleSheet("""
                QLabel {
                    background-color: #1a2a3a;
                    color: #0e639c;
                    border: 2px dashed #0e639c;
                    border-radius: 8px;
                    min-height: 300px;
                }
            """)

    def dragLeaveEvent(self, event):
        self.view_area.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                color: #666;
                border: 2px dashed #333;
                border-radius: 8px;
                min-height: 300px;
            }
            QLabel:hover {
                border-color: #0e639c;
                color: #888;
            }
        """)

    def dropEvent(self, event: QDropEvent):
        self.view_area.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                color: #666;
                border: 2px dashed #333;
                border-radius: 8px;
                min-height: 300px;
            }
        """)
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path:
                self._open_file(file_path)

    # ---- File operations ----

    def _open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл", "", "Все файлы (*)"
        )
        if file_path:
            self._open_file(file_path)

    def _open_file(self, file_path: str):
        if not os.path.isfile(file_path):
            QMessageBox.warning(self, "Ошибка", f"Файл не найден:\n{file_path}")
            return

        try:
            widget = self.router.handle_file(file_path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
            return

        # Показываем виджет
        self.view_area.setWidget(widget)
        self.view_area.setStyleSheet("""
            QLabel {
                background-color: #1e1e1e;
                border: 1px solid #333;
                border-radius: 8px;
                min-height: 300px;
            }
        """)

        # Обновляем статус
        self.statusBar().showMessage(f"Открыт: {os.path.basename(file_path)}")

        # Добавляем в историю
        self._add_to_history(file_path)

    def _add_to_history(self, file_path: str):
        # Убираем дубликат
        file_path = os.path.abspath(file_path)
        self._recent_files = [
            f for f in self._recent_files
            if os.path.abspath(f) != file_path
        ]
        self._recent_files.insert(0, file_path)
        self._recent_files = self._recent_files[:20]  # Максимум 20
        self._update_history_list()

    def _update_history_list(self):
        self.history_list.clear()
        for f in self._recent_files:
            name = os.path.basename(f)
            item = QListWidgetItem(f"📄 {name}")
            item.setData(Qt.UserRole, f)
            self.history_list.addItem(item)

    def _open_from_history(self, item: QListWidgetItem):
        file_path = item.data(Qt.UserRole)
        if file_path:
            self._open_file(file_path)

    def _show_about(self):
        """Показать диалог «О программе»."""
        dialog = QDialog(self)
        dialog.setWindowTitle("О программе — OpenEverything")
        dialog.setMinimumSize(500, 400)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #d4d4d4;
            }
            QTextEdit {
                background-color: #252526;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 8px;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(16)

        # Заголовок
        title = QLabel("📦 OpenEverything")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setStyleSheet("color: #0e639c; padding: 10px 0;")
        layout.addWidget(title)

        version = QLabel("Версия 1.0 • 2026")
        version.setFont(QFont("Segoe UI", 10))
        version.setStyleSheet("color: #8b949e;")
        layout.addWidget(version)

        # Описание
        desc = QLabel(
            "Универсальный просмотрщик файлов.\n"
            "Открывает ZIP, RAR, 7Z, PNG, JPG, PY, JS, DOCX, MP3 и 200+ форматов.\n"
            "Перетащи файл — он откроется."
        )
        desc.setFont(QFont("Segoe UI", 11))
        desc.setStyleSheet("color: #c9d1d9; padding: 5px 0;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Поддерживаемые форматы
        group = QGroupBox("Поддерживаемые форматы")
        group.setStyleSheet("QGroupBox { color: #8b949e; font-weight: bold; border: 1px solid #333; border-radius: 6px; padding: 10px; }")
        grid = QGridLayout()
        grid.setSpacing(6)

        categories = [
            ("📦 Архивы", "ZIP, RAR, 7Z, TAR, GZ, BZ2, XZ"),
            ("🖼️ Изображения", "PNG, JPG, GIF, BMP, WEBP, SVG"),
            ("💻 Код", "PY, JS, TS, HTML, CSS, JSON, XML, YAML, SQL, JAVA, C++, GO, RUST..."),
            ("📝 Документы", "TXT, DOCX, CSV, MD, LOG"),
            ("🎵 Аудио", "MP3, WAV, OGG, FLAC, AAC, M4A"),
        ]
        for i, (cat, fmts) in enumerate(categories):
            label = QLabel(f"<b>{cat}</b>: {fmts}")
            label.setFont(QFont("Segoe UI", 9))
            label.setStyleSheet("color: #c9d1d9;")
            grid.addWidget(label, i, 0)
        group.setLayout(grid)
        layout.addWidget(group)

        # Кнопка скачать
        download_layout = QHBoxLayout()
        download_btn = QPushButton("📥 Скачать новую версию")
        download_btn.setFont(QFont("Segoe UI", 10))
        download_btn.setStyleSheet("""
            QPushButton {
                background-color: #238636;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #2ea043;
            }
        """)
        download_btn.clicked.connect(lambda: QDesktopServices.openUrl(
            QUrl("https://github.com/ahmed/OpenEverything/releases")
        ))
        download_layout.addWidget(download_btn)

        github_btn = QPushButton("🌐 GitHub")
        github_btn.setFont(QFont("Segoe UI", 10))
        github_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d30;
                color: white;
                border: 1px solid #3e3e42;
                border-radius: 6px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #3e3e42;
            }
        """)
        github_btn.clicked.connect(lambda: QDesktopServices.openUrl(
            QUrl("https://github.com/ahmed/OpenEverything")
        ))
        download_layout.addWidget(github_btn)
        download_layout.addStretch()
        layout.addLayout(download_layout)

        # Кнопки OK
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.exec_()
