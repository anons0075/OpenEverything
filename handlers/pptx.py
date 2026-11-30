"""
Обработчик PowerPoint: PPTX, PPT.
Извлекает текст через python-pptx.
"""

import os
import html as html_module
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QSizePolicy
from PyQt5.QtGui import QFont

from core.handler import BaseHandler


class PptxHandler(BaseHandler):
    extensions = ["pptx"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        text = self._extract_text(file_path)
        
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
        """Извлечь текст из PPTX."""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            slides = []
            for i, slide in enumerate(prs.slides, 1):
                slide_text = []
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for para in shape.text_frame.paragraphs:
                            if para.text.strip():
                                slide_text.append(para.text)
                slides.append(f"Слайд {i}:\n" + "\n".join(slide_text))
            prs.close()
            return "\n\n".join(slides) if slides else "[PPTX не содержит текста]"
        except ImportError:
            return "[python-pptx не установлен]\n\nУстановите: pip install python-pptx"
        except Exception as e:
            return f"[Ошибка чтения PPTX:\n{e}]"
