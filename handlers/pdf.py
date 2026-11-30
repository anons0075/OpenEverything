"""
Обработчик PDF: извлекает текст через PyMuPDF.
"""

import os
import html as html_module
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QSizePolicy
from PyQt5.QtGui import QFont

from core.handler import BaseHandler


class PdfHandler(BaseHandler):
    extensions = ["pdf"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        text = self._extract_text(file_path)
        
        # Экранируем HTML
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
        text_edit.setFont(QFont("Consolas", 11))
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
        """Извлечь текст из PDF через PyMuPDF."""
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(file_path)
            pages = []
            for page in doc:
                text = page.get_text()
                if text.strip():
                    pages.append(text)
            doc.close()
            return "\n\n".join(pages) if pages else "[PDF не содержит извлекаемого текста]"
        except ImportError:
            return "[PyMuPDF не установлен]\n\nУстановите: pip install PyMuPDF"
        except Exception as e:
            return f"[Ошибка чтения PDF:\n{e}]"
