"""
Обработчик аудио: MP3, WAV, OGG, FLAC, AAC, M4A.
Показывает метаданные и воспроизведение.
"""

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QSlider
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtMultimedia import QMediaPlayer, QAudioOutput

from core.handler import BaseHandler


class AudioHandler(BaseHandler):
    extensions = ["audio"]

    def handle(self, file_path: str) -> tuple:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        # Название файла
        name_label = QLabel(os.path.basename(file_path))
        name_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        name_label.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(name_label)

        # Метаданные
        meta = self._get_metadata(file_path)
        if meta:
            meta_label = QLabel(meta)
            meta_label.setFont(QFont("Segoe UI", 9))
            meta_label.setStyleSheet("color: #888;")
            layout.addWidget(meta_label)

        # Кнопка воспроизведения
        self.play_btn = QPushButton("▶ Воспроизвести")
        self.play_btn.setFont(QFont("Segoe UI", 10))
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 24px;
                min-height: 40px;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        layout.addWidget(self.play_btn)

        # Слайдер прогресса
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setEnabled(False)
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal {
                border: 1px solid #333;
                height: 6px;
                background: #2a2a2a;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #0e639c;
                border: 1px solid #0d5a8f;
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
        """)
        layout.addWidget(self.slider)

        # Время
        self.time_label = QLabel("0:00 / 0:00")
        self.time_label.setFont(QFont("Consolas", 9))
        self.time_label.setStyleSheet("color: #888;")
        layout.addWidget(self.time_label)

        # Проигрыватель
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.player.setSource(QUrl.fromLocalFile(file_path))
        self.player.mediaStatusChanged.connect(self._update_status)
        self.player.positionChanged.connect(self._update_position)
        self.play_btn.clicked.connect(self._toggle_play)

        layout.addStretch()

        return (os.path.basename(file_path), container)

    def _toggle_play(self):
        if self.player.isPlaying():
            self.player.pause()
            self.play_btn.setText("▶ Воспроизвести")
        else:
            self.player.play()
            self.play_btn.setText("⏸ Пауза")
            self.slider.setEnabled(True)

    def _update_status(self, status):
        if status == QMediaPlayer.MediaStatus.LoadedMedia:
            duration = self.player.duration()
            self._total_seconds = duration
            self.slider.setRange(0, duration)
        self._update_time()

    def _update_position(self, pos):
        self.slider.setValue(pos)
        self._update_time()

    def _update_time(self):
        current = self.player.position()
        total = self.player.duration()
        self.time_label.setText(f"{self._format_time(current)} / {self._format_time(total)}")

    @staticmethod
    def _format_time(ms):
        secs = ms // 1000
        mins = secs // 60
        secs = secs % 60
        return f"{mins}:{secs:02d}"

    @staticmethod
    def _get_metadata(file_path: str) -> str:
        """Извлечь метаданные из аудиофайла."""
        try:
            from mutagen import File as mutagen_file
            audio = mutagen_file(file_path)
            if audio is None:
                return ""
            tags = audio.tags
            if tags is None:
                return ""
            parts = []
            for key in ("title", "artist", "album", "tracknumber", "date"):
                if key in tags:
                    parts.append(f"{key}: {tags[key]}")
            if parts:
                return " | ".join(parts)
            return ""
        except Exception:
            return ""
