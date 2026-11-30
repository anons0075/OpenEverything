"""
Базовый класс обработчика и роутер.
Каждый handler принимает path и возвращает tuple (title, widget_or_content).
"""

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QFileDialog, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from core.detector import detect_file_type


class BaseHandler:
    """Базовый класс для всех обработчиков файлов."""

    mime_types = []
    extensions = []

    def handle(self, file_path: str) -> tuple:
        """
        Обработать файл.
        Возвращает: (title: str, widget: QWidget | None)
        Если widget=None — показывается plain text из метода fallback_text().
        """
        raise NotImplementedError


class HandlerRouter:
    """Роутер: определяет тип файла и делегирует handler'у."""

    def __init__(self):
        self._handlers = {}

    def register(self, handler: BaseHandler):
        """Зарегистрировать обработчик."""
        for ext in handler.extensions:
            self._handlers[ext] = handler

    def handle_file(self, file_path: str) -> QWidget:
        """Создать и вернуть виджет для отображения файла."""
        file_type = detect_file_type(file_path)
        handler = self._handlers.get(file_type)

        if handler:
            title, widget = handler.handle(file_path)
        else:
            title = os.path.basename(file_path)
            widget = None

        return self._create_default_view(title, widget, file_path, file_type)

    def _create_default_view(self, title: str, widget, file_path: str, file_type: str) -> QWidget:
        """Создать универсальный виджет просмотра."""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Заголовок
        header = QLabel(title)
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(header)

        # Информация о файле
        info = QLabel(f"Тип: {file_type} | {file_path}")
        info.setFont(QFont("Consolas", 9))
        info.setStyleSheet("color: #888;")
        layout.addWidget(info)
        layout.addSpacing(10)

        if widget:
            layout.addWidget(widget)
        else:
            # Показываем текстовое содержимое
            from core.detector import get_preview_text
            text = get_preview_text(file_path)
            text_edit = QTextEdit()
            text_edit.setPlainText(text)
            text_edit.setFont(QFont("Consolas", 10))
            text_edit.setReadOnly(True)
            text_edit.setStyleSheet("""
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #d4d4d4;
                    border: 1px solid #333;
                    border-radius: 4px;
                    padding: 8px;
                }
            """)
            layout.addWidget(text_edit)

        return container
