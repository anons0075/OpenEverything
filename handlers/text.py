"""
Обработчик текстовых файлов и кода.
"""

import os
import html as html_module
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QPushButton, QSizePolicy
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from core.handler import BaseHandler
from core.detector import get_preview_text


def _make_text_edit() -> QTextEdit:
    """Создать QTextEdit с правильной настройкой кириллицы."""
    edit = QTextEdit()
    # Шрифт с полной поддержкой кириллицы
    font = QFont()
    font.setFamily("Consolas")
    font.setPointSize(11)
    font.setStyleStrategy(QFont.PreferAntialias)
    edit.setFont(font)
    edit.setReadOnly(True)
    return edit


class TextHandler(BaseHandler):
    extensions = ["text"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        text = get_preview_text(file_path)
        
        # Используем HTML для гарантированного отображения Unicode
        escaped = html_module.escape(text)
        html_content = f'''
        <html>
        <head>
        <style>
            body {{
                font-family: Consolas, "Segoe UI", monospace;
                font-size: 11pt;
                background-color: #1e1e1e;
                color: #d4d4d4;
                padding: 8px;
                line-height: 1.5;
                white-space: pre-wrap;
                word-wrap: break-word;
            }}
        </style>
        </head>
        <body>{escaped}</body>
        </html>
        '''
        
        text_edit = _make_text_edit()
        text_edit.setHtml(html_content)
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

        text_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        return (os.path.basename(file_path), container)


class CodeHandler(BaseHandler):
    extensions = ["code"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        text = get_preview_text(file_path, max_lines=5000)
        
        # Используем HTML для гарантированного отображения Unicode
        escaped = html_module.escape(text)
        html_content = f'''
        <html>
        <head>
        <style>
            body {{
                font-family: Consolas, "Segoe UI", monospace;
                font-size: 11pt;
                background-color: #1e1e1e;
                color: #d4d4d4;
                padding: 8px;
                line-height: 1.5;
                white-space: pre-wrap;
                word-wrap: break-word;
            }}
        </style>
        </head>
        <body>{escaped}</body>
        </html>
        '''
        
        text_edit = _make_text_edit()
        text_edit.setHtml(html_content)
        text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 8px;
            }
        """)

        copy_btn = QPushButton("📋 Копировать всё")
        copy_btn.setFont(QFont("Segoe UI", 9))
        copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d30;
                color: white;
                border: 1px solid #3e3e42;
                border-radius: 4px;
                padding: 6px 12px;
            }
            QPushButton:hover { background-color: #3e3e42; }
        """)
        copy_btn.clicked.connect(lambda: self._copy(text, file_path))
        layout.addWidget(copy_btn)
        layout.addWidget(text_edit)

        text_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        return (os.path.basename(file_path), container)

    def _copy(self, text: str, file_path: str):
        from PyQt5.QtWidgets import QApplication
        cb = QApplication.clipboard()
        cb.setText(text)
