"""
Обработчик документов: DOCX, DOC, ODT, RTF.
Показывает текст документа.
"""

import os
import html as html_module
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QSizePolicy
from PyQt5.QtGui import QFont

from core.handler import BaseHandler


class DocumentHandler(BaseHandler):
    extensions = ["document"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        text = self._extract_text(file_path)
        
        # Используем HTML для гарантированного отображения Unicode
        escaped = html_module.escape(text)
        html_content = f'''
        <html>
        <head>
        <style>
            body {{
                font-family: "Segoe UI", Consolas, monospace;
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
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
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

    def _extract_text(self, file_path: str) -> str:
        """Извлечь текст из документа."""
        ext = os.path.splitext(file_path.lower())[1]

        try:
            if ext == ".docx":
                return self._extract_docx(file_path)
            else:
                # Для DOC/ODT/RTF — попытка через текстовый парсер
                return self._fallback_extract(file_path)
        except Exception as e:
            return f"[Не удалось извлечь текст:\n{e}]"

    def _extract_docx(self, file_path: str) -> str:
        """Извлечь текст из DOCX."""
        from docx import Document
        doc = Document(file_path)
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)
        return "\n\n".join(paragraphs)

    def _fallback_extract(self, file_path: str) -> str:
        """Попытка прочитать как текст."""
        import chardet
        try:
            with open(file_path, "rb") as f:
                raw = f.read(1024)
            encoding = chardet.detect(raw)["encoding"] or "utf-8"
            with open(file_path, "r", encoding=encoding, errors="replace") as f:
                return f.read(10000)
        except Exception:
            return f"[Не удалось прочитать формат {os.path.splitext(file_path.lower())[1]}]\n\nПоддерживается только .docx."
