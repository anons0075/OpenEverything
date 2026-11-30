"""
Обработчик архивов: ZIP, RAR, 7Z, TAR, GZ и другие.
Показывает список файлов внутри архива с возможностью распаковки.
Для 7Z использует 7-Zip CLI.
"""

import os
import subprocess
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QFileDialog, QMessageBox, QSizePolicy
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from core.handler import BaseHandler


# Путь к 7-Zip
_7Z_PATHS = [
    r"C:\Program Files\7-Zip\7z.exe",
    r"C:\Program Files (x86)\7-Zip\7z.exe",
]


def _find_7z():
    """Найти 7-Zip в системе."""
    for p in _7Z_PATHS:
        if os.path.isfile(p):
            return p
    # Попробуем через PATH
    try:
        subprocess.run(["7z", "--help"], capture_output=True, timeout=5)
        return "7z"
    except Exception:
        pass
    return None


_7Z = _find_7z()


class ArchiveHandler(BaseHandler):
    extensions = ["archive"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)

        file_list = QListWidget()
        file_list.setFont(QFont("Consolas", 10))
        file_list.setStyleSheet("""
            QListWidget {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                border-radius: 4px;
                padding: 4px;
            }
            QListWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #2a2a2a;
            }
            QListWidget::item:selected {
                background-color: #094771;
                color: #ffffff;
            }
            QListWidget::item:hover {
                background-color: #2a2a2a;
            }
        """)

        files = self._list_archive(file_path)
        if files is None:
            file_list.addItem("[Не удалось прочитать архив]")
        else:
            if not files:
                file_list.addItem("[Архив пуст]")
            else:
                for f in files:
                    size_str = self._format_size(f.get("size", 0))
                    item_text = f"{f['name']}  ({size_str})"
                    item = QListWidgetItem(item_text)
                    item.setData(Qt.UserRole, f)
                    file_list.addItem(item)

        layout.addWidget(file_list)
        layout.addSpacing(10)

        extract_btn = QPushButton("📦 Распаковать сюда")
        extract_btn.setFont(QFont("Segoe UI", 10))
        extract_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        extract_btn.clicked.connect(lambda: self._extract(file_path, file_list))
        layout.addWidget(extract_btn)

        # Размер по содержимому
        container.setSizePolicy(
            QSizePolicy.Fixed, QSizePolicy.Fixed
        )
        # Оцениваем размер
        h = min(400, max(200, len(files) * 25 + 100))
        container.setFixedHeight(h)
        w = 500
        container.setFixedWidth(w)

        return (os.path.basename(file_path), container)

    def _list_archive(self, file_path: str):
        ext = os.path.splitext(file_path.lower())[1]
        try:
            if ext == ".zip":
                import zipfile
                with zipfile.ZipFile(file_path, "r") as zf:
                    return [{"name": info.filename, "size": info.file_size} for info in zf.infolist()]
            elif ext == ".rar":
                import rarfile
                with rarfile.RarFile(file_path, "r") as rf:
                    return [{"name": info.filename, "size": info.size} for info in rf.infolist()]
            elif ext == ".7z":
                return self._list_7z(file_path)
            elif ext in (".tar", ".gz", ".bz2", ".xz", ".tgz"):
                mode = "r:"
                if ext == ".gz" or ext == ".tgz":
                    mode = "r:gz"
                elif ext == ".bz2":
                    mode = "r:bz2"
                elif ext == ".xz":
                    mode = "r:xz"
                import tarfile
                with tarfile.open(file_path, mode) as tf:
                    return [{"name": m.name, "size": m.size} for m in tf.getmembers()]
            return None
        except Exception:
            return None

    def _list_7z(self, file_path: str):
        """Список файлов в 7Z через 7-Zip CLI."""
        if not _7Z:
            return None
        try:
            result = subprocess.run(
                [_7Z, "l", file_path],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode != 0:
                return None
            files = []
            lines = result.stdout.strip().split("\n")
            in_table = False
            for line in lines:
                if "Date" in line and "Time" in line and "Name" in line:
                    in_table = True
                    continue
                if in_table and line.strip() and not line.startswith("---"):
                    parts = line.split()
                    if len(parts) >= 3:
                        name = " ".join(parts[2:])
                        size = 0
                        if parts[0].replace("-", "").isdigit():
                            try:
                                size = int(parts[0])
                            except ValueError:
                                pass
                        files.append({"name": name, "size": size})
            return files
        except Exception:
            return None

    def _extract(self, file_path: str, file_list: QListWidget):
        dest = QFileDialog.getExistingDirectory(None, "Выберите папку для распаковки", "")
        if not dest:
            return
        ext = os.path.splitext(file_path.lower())[1]
        try:
            if ext == ".zip":
                import zipfile
                with zipfile.ZipFile(file_path, "r") as zf:
                    zf.extractall(dest)
            elif ext == ".rar":
                import rarfile
                with rarfile.RarFile(file_path, "r") as rf:
                    rf.extractall(dest)
            elif ext == ".7z":
                self._extract_7z(file_path, dest)
            elif ext in (".tar", ".gz", ".bz2", ".xz", ".tgz"):
                mode = "r:"
                if ext == ".gz" or ext == ".tgz":
                    mode = "r:gz"
                elif ext == ".bz2":
                    mode = "r:bz2"
                elif ext == ".xz":
                    mode = "r:xz"
                import tarfile
                with tarfile.open(file_path, mode) as tf:
                    tf.extractall(dest)
            QMessageBox.information(None, "Готово", f"Архив распакован в:\n{dest}")
        except Exception as e:
            QMessageBox.critical(None, "Ошибка", f"Не удалось распаковать:\n{e}")

    def _extract_7z(self, file_path: str, dest: str):
        """Распаковка 7Z через 7-Zip CLI."""
        if not _7Z:
            raise RuntimeError("7-Zip не найден. Установите 7-Zip для работы с .7z файлами.")
        subprocess.run(
            [_7Z, "x", file_path, dest + "\\", "-y"],
            capture_output=True, timeout=300
        )

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} PB"
