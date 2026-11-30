"""
OpenEverything — Универсальный просмотрщик файлов.
Точка входа приложения.
"""

import sys
import os

# Добавляем корень проекта в sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Логирование ошибок
log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "error.log")


def excepthook(exc_type, exc_value, exc_tb):
    """Ловим все необработанные исключения."""
    import traceback
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
    print("Ошибка! Запись в:", log_path)
    print("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = excepthook

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon
from PyQt5.QtCore import Qt


def main():
    try:
        # Приложение с высокой DPI поддержкой
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )

        app = QApplication(sys.argv)
        app.setStyle("Fusion")

        # Тёмная тема
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(33, 33, 33))
        palette.setColor(QPalette.WindowText, QColor(212, 212, 212))
        palette.setColor(QPalette.Base, QColor(25, 25, 25))
        palette.setColor(QPalette.AlternateBase, QColor(33, 33, 33))
        palette.setColor(QPalette.Text, QColor(212, 212, 212))
        palette.setColor(QPalette.Button, QColor(51, 51, 51))
        palette.setColor(QPalette.ButtonText, QColor(212, 212, 212))
        palette.setColor(QPalette.Highlight, QColor(14, 99, 156))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        app.setPalette(palette)

        # Шрифт по умолчанию
        font = QFont("Segoe UI", 10)
        app.setFont(font)

        # Заголовок окна
        from gui.main_window import MainWindow
        window = MainWindow()
        window.show()
        print("Окно открыто!")

        sys.exit(app.exec_())

    except Exception as e:
        import traceback
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("".join(traceback.format_exception(type(e), e, e.__traceback__)))
        print("Критическая ошибка!")
        print("".join(traceback.format_exception(type(e), e, e.__traceback__)))
        raise


if __name__ == "__main__":
    main()
