"""
Обработчик текстовых файлов и кода.
"""

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QPushButton
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from core.handler import BaseHandler
from core.detector import get_preview_text


class TextHandler(BaseHandler):
    extensions = ["text"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        text_edit = QTextEdit()
        text_edit.setFont(QFont("Consolas", 10))
        text_edit.setReadOnly(True)
        text_edit.setPlainText(get_preview_text(file_path))
        text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 8px;
                line-height: 1.5;
            }
        """)
        layout.addWidget(text_edit)
        return (os.path.basename(file_path), container)


class CodeHandler(BaseHandler):
    extensions = ["code"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        text_edit = QTextEdit()
        text_edit.setFont(QFont("Consolas", 10))
        text_edit.setReadOnly(True)
        text = get_preview_text(file_path, max_lines=5000)
        text_edit.setPlainText(text)
        text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 8px;
                line-height: 1.5;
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
        copy_btn.clicked.connect(lambda: self._copy(text_edit, text))
        layout.addWidget(copy_btn)
        layout.addWidget(text_edit)
        return (os.path.basename(file_path), container)

    def _copy(self, text_edit, text: str):
        from PyQt5.QtWidgets import QApplication
        cb = QApplication.clipboard()
        cb.setText(text)
