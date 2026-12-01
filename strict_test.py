# -*- coding: utf-8 -*-
"""Жёсткое логирование: что происходит при открытии файла."""
import sys
import os

# Добавляем логгер
log_file = r'C:\Users\ahmed\AppData\Local\Programs\gigacode-cli\bin\OpenEverything\debug_log.txt'

def log(msg):
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')
        f.flush()

# Очищаем лог
with open(log_file, 'w', encoding='utf-8') as f:
    f.write('=== НОВЫЙ ЗАПУСК ===\n')

from PyQt5.QtWidgets import QApplication, QTextEdit, QVBoxLayout, QWidget, QLabel, QPushButton, QFileDialog
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)

from core.detector import detect_file_type, get_preview_text

window = QWidget()
window.setWindowTitle("ОТКРЫТЬ ФАЙЛ И ЛОГИРОВАТЬ")
window.resize(800, 600)
layout = QVBoxLayout(window)

# Кнопка выбора файла
open_btn = QPushButton("📂 ВЫБРАТЬ ФАЙЛ")
open_btn.setStyleSheet("""
    QPushButton {
        background-color: #0e639c;
        color: white;
        font-size: 16pt;
        padding: 20px;
        border-radius: 10px;
    }
    QPushButton:hover { background-color: #1177bb; }
""")

# Область логов
log_display = QTextEdit()
log_display.setReadOnly(True)
log_display.setStyleSheet("""
    QTextEdit {
        background-color: #0a0a0a;
        color: #00ff00;
        font-family: Consolas, monospace;
        font-size: 10pt;
        border: 1px solid #333;
    }
""")

# Область отображения файла
file_display = QTextEdit()
file_display.setReadOnly(True)
file_display.setStyleSheet("""
    QTextEdit {
        background-color: #1e1e1e;
        color: #d4d4d4;
        font-family: Consolas, monospace;
        font-size: 11pt;
        border: 2px solid #0e639c;
    }
""")

def on_open_file():
    log("\n\n========== НАЧАЛО ПРОЦЕССА ==========")
    
    # Очищаем старый лог
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write('=== НОВЫЙ ЗАПУСК ===\n')
    
    file_path, _ = QFileDialog.getOpenFileName(window, "Выбрать файл", "", "Все файлы (*)")
    
    if not file_path:
        log("Файл не выбран")
        return
    
    log(f"Выбран файл: {file_path}")
    log(f"Файл существует: {os.path.exists(file_path)}")
    log(f"Файл является файлом: {os.path.isfile(file_path)}")
    
    # Определяем тип
    file_type = detect_file_type(file_path)
    log(f"Определённый тип: {file_type}")
    
    # Читаем байты
    with open(file_path, 'rb') as f:
        raw = f.read()
    log(f"Размер файла: {len(raw)} байт")
    log(f"Первые 100 байт (hex): {raw[:100].hex()}")
    log(f"Первые 100 байт (repr): {repr(raw[:100])}")
    
    # Читаем текст через get_preview_text
    text = get_preview_text(file_path)
    log(f"\nТекст из get_preview_text:")
    log(f"Длина: {len(text)} символов")
    log(f"Первые 200 символов: {text[:200]}")
    log(f"Первые 50 символов (repr): {repr(text[:50])}")
    
    # Проверяем символы
    log(f"\nПосимвольная проверка:")
    for i, ch in enumerate(text[:30]):
        log(f"  [{i}] ord={ord(ch)} hex={hex(ord(ch))} char='{ch}'")
    
    # Проверяем на мусор
    garbage = 0
    total = len(text)
    for ch in text:
        cp = ord(ch)
        if cp < 128:
            continue
        if 0x0400 <= cp <= 0x04FF:  # кириллица
            continue
        if 0x3040 <= cp <= 0x30FF:  # японский
            continue
        if 0x4E00 <= cp <= 0x9FFF:  # китайский
            continue
        garbage += 1
    garbage_pct = (garbage / total * 100) if total > 0 else 0
    log(f"\nМусор: {garbage}/{total} = {garbage_pct:.1f}%")
    log(f"Статус: {'ЧИСТО ✓' if garbage_pct < 10 else 'МУСОР ✗'}")
    
    # Отображаем в QTextEdit
    file_display.setPlainText(text)
    
    # Показываем лог
    with open(log_file, 'r', encoding='utf-8') as f:
        log_display.setPlainText(f.read())
    
    log("=== ПРОЦЕСС ЗАВЕРШЕН ===")

open_btn.clicked.connect(on_open_file)
layout.addWidget(open_btn)
layout.addWidget(QLabel("Лог процесса:"))
layout.addWidget(log_display)
layout.addWidget(QLabel("Отображение файла:"))
layout.addWidget(file_display)

window.show()
sys.exit(app.exec_())
