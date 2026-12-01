# -*- coding: utf-8 -*-
"""Финальный тест отображения кириллицы."""
import sys
from PyQt5.QtWidgets import QApplication, QTextEdit, QVBoxLayout, QWidget, QLabel, QPushButton
from PyQt5.QtGui import QFont, QTextCursor, QFontDatabase
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)

from core.detector import get_preview_text

# Проверяем доступные шрифты
available_fonts = QFontDatabase.families(QFontDatabase())
cyrillic_fonts = [f for f in available_fonts if 'cyr' in f.lower() or 'cyril' in f.lower()]
print(f"Кириллические шрифты: {cyrillic_fonts}")

# Тестируемые шрифты
test_fonts = [
    "Arial",
    "Segoe UI", 
    "Microsoft YaHei",
    "Consolas",
    "Courier New",
    "Times New Roman",
]

test_files = [
    ('JSON', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\test.json'),
    ('MD', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\test.md'),
    ('CP1251', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\cp1251_test.txt'),
]

window = QWidget()
window.setWindowTitle("ТЕСТ ШРИФТОВ")
window.resize(1200, 900)
layout = QVBoxLayout(window)

for name, fpath in test_files:
    text = get_preview_text(fpath)
    
    header = QLabel(f"=== {name} ===")
    header.setStyleSheet("color: #00ff00; font-size: 16pt; font-weight: bold;")
    layout.addWidget(header)
    
    for font_name in test_fonts:
        edit = QTextEdit()
        edit.setReadOnly(True)
        
        font = QFont(font_name, 11)
        font.setStyleStrategy(QFont.PreferAntialias)
        edit.setFont(font)
        
        # Проверяем что шрифт поддерживает кириллицу
        metrics = edit.fontMetrics()
        test_char = metrics.horizontalAdvance("тест")
        ascii_chars = metrics.horizontalAdvance("test")
        supports_cyrillic = test_char > 0 and test_char != ascii_chars
        
        edit.setPlainText(text)
        edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 2px solid {'#00ff00' if supports_cyrillic else '#ff0000'};
                padding: 4px;
            }}
        """)
        
        label = QLabel(f"Шрифт: {font_name} | Кириллица: {'ДА ✓' if supports_cyrillic else 'НЕТ ✗'} | advance: {test_char}")
        label.setStyleSheet(f"color: {'#00ff00' if supports_cyrillic else '#ff0000'};")
        layout.addWidget(label)
        layout.addWidget(edit)
    
    layout.addWidget(QLabel("=" * 80))

close_btn = QPushButton("ЗАКРЫТЬ")
close_btn.clicked.connect(lambda: sys.exit(0))
layout.addWidget(close_btn)

window.show()
print("Красная рамка = шрифт НЕ поддерживает кириллицу")
print("Зелёная рамка = шрифт ПОДДЕРЖИВАЕТ кириллицу")
print("Проверь: внутри зелёных рамок текст отображается правильно?")
sys.exit(app.exec_())
