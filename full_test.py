# -*- coding: utf-8 -*-
"""Полная проверка: читаем файл И отображаем как handler."""
import sys
import os

# Убедимся что PyQt5 загружается
from PyQt5.QtWidgets import QApplication, QTextEdit, QVBoxLayout, QWidget, QLabel, QPushButton
from PyQt5.QtGui import QFont, QTextCursor
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)

# Тестируемые файлы
test_files = [
    ('JSON', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\test.json'),
    ('MD', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\test.md'),
    ('CP1251', r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\test_debug\cp1251_test.txt'),
]

from core.detector import get_preview_text

window = QWidget()
window.setWindowTitle("ПОЛНАЯ ПРОВЕРКА")
window.resize(1000, 800)
layout = QVBoxLayout(window)

for name, fpath in test_files:
    print(f"\n{'='*60}")
    print(f"Файл: {fpath}")
    print(f"{'='*60}")
    
    # Читаем как handler
    text = get_preview_text(fpath)
    print(f"Прочитанный текст (repr): {repr(text[:80])}")
    print(f"Прочитанный текст (display):")
    print(text[:200])
    
    # Проверяем символы
    for i, ch in enumerate(text[:20]):
        print(f"  [{i}] ord={ord(ch)} hex={hex(ord(ch))} char='{ch}'")
    
    # Заголовок
    header = QLabel(f"=== {name} ===")
    header.setStyleSheet("color: #00ff00; font-size: 16pt; font-weight: bold;")
    layout.addWidget(header)
    
    # Способ 1: setPlainText (как было раньше)
    edit1 = QTextEdit()
    edit1.setReadOnly(True)
    edit1.setPlainText(text)
    f1 = QFont("Consolas", 11)
    edit1.setFont(f1)
    layout.addWidget(edit1)
    
    # Способ 2: setHtml с escaped HTML
    import html as html_module
    escaped = html_module.escape(text)
    edit2 = QTextEdit()
    edit2.setReadOnly(True)
    edit2.setHtml(f'<pre>{escaped}</pre>')
    edit2.setFont(f1)
    layout.addWidget(edit2)
    
    # Способ 3: QTextDocument + setPlainText
    edit3 = QTextEdit()
    edit3.setReadOnly(True)
    doc = QTextEdit().document()
    doc.setPlainText(text)
    edit3.setDocument(doc)
    edit3.setFont(f1)
    layout.addWidget(edit3)
    
    # Способ 4: QTextCursor + insertText
    edit4 = QTextEdit()
    edit4.setReadOnly(True)
    cursor = QTextCursor(edit4.document())
    cursor.insertText(text)
    edit4.setFont(f1)
    layout.addWidget(edit4)
    
    # Способ 5: setText (не setPlainText)
    edit5 = QTextEdit()
    edit5.setReadOnly(True)
    edit5.setText(text)
    edit5.setFont(f1)
    layout.addWidget(edit5)
    
    layout.addWidget(QLabel("-" * 80))

# Кнопка закрытия
close_btn = QPushButton("ЗАКРЫТЬ")
close_btn.clicked.connect(lambda: sys.exit(0))
layout.addWidget(close_btn)

window.show()
print("\n\n=== ОКНО ОТКРЫТО ===")
print("Проверь все 5 способов отображения для каждого файла")
print("Если все показывают артефакты — проблема в шрифтах системы")
print("Если некоторые работают — напиши какие именно")
sys.exit(app.exec_())
