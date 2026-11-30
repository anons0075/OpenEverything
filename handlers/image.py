"""
Обработчик изображений: PNG, JPG, GIF, BMP, WEBP, SVG.
"""

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt

from core.handler import BaseHandler


class ImageHandler(BaseHandler):
    extensions = ["image"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: #1e1e1e; border: none; }")

        label = QLabel()
        label.setAlignment(Qt.AlignCenter)

        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            max_w = 800
            max_h = 600
            scaled = pixmap.scaled(max_w, max_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            label.setPixmap(scaled)
        else:
            label.setText("Не удалось загрузить изображение")

        scroll.setWidget(label)
        layout.addWidget(scroll)
        return (os.path.basename(file_path), container)
