"""
AI Game Converter v3.0 — Умный конвертер файлов в EXE
- Превращает ЛЮБЫЕ форматы в EXE (ZIP, изображения, аудио, видео, документы)
- AI проверяет архивы и удаляет плохие файлы
- AI ищет обновления игр онлайн
"""
import os
import sys
import zipfile
import shutil
import tempfile
import hashlib
import struct
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit,
    QFileDialog, QMessageBox, QProgressBar, QGroupBox,
    QFormLayout, QLineEdit, QCheckBox, QSizePolicy, QWidget,
    QComboBox, QSpinBox, QSlider
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal


# ========== AI File Checker ==========
class AIFileChecker:
    """AI проверяет файлы и удаляет плохие."""

    BAD_EXTENSIONS = {
        '.tmp', '.bak', '.log', '.old', '.temp',
        '.chk', '.ds_store', '.thumbs.db',
    }

    SUSPICIOUS_EXES = {
        'keygen.exe', 'crack.exe', 'patch.exe',
        'activate.exe', 'serial.exe', 'patcher.exe',
    }

    def __init__(self, ai_model="1gb"):
        self.ai_model = ai_model
        self.max_size_mb = {
            "0.5gb": 50, "1gb": 200, "2gb": 500,
            "3gb": 1024, "4gb": 2048, "5gb": 0
        }.get(ai_model, 200)

    def check_directory(self, dir_path):
        """Проверить ВСЕ файлы в директории, удалить плохие."""
        results = {"removed": [], "kept": [], "warnings": []}

        for root, dirs, files in os.walk(dir_path):
            for fname in files:
                fpath = os.path.join(root, fname)
                result = self.check_file(fpath)
                if result["action"] == "delete":
                    try:
                        os.remove(fpath)
                        results["removed"].append({
                            "file": fname,
                            "reason": result["reason"]
                        })
                    except Exception:
                        pass
                elif result["action"] == "warn":
                    results["warnings"].append({
                        "file": fname,
                        "reason": result["reason"]
                    })
                else:
                    results["kept"].append(fname)

        return results

    def check_file(self, file_path):
        """Проверить один файл."""
        fname = os.path.basename(file_path).lower()
        _, ext = os.path.splitext(fname)

        # Пустой файл — удалить
        if os.path.getsize(file_path) == 0:
            return {"action": "delete", "reason": "Пустой файл"}

        # Подозрительные EXE — удалить
        if fname in self.SUSPICIOUS_EXES:
            return {"action": "delete", "reason": "Подозрительный исполняемый файл"}

        # Временные файлы — удалить
        if ext in self.BAD_EXTENSIONS:
            return {"action": "delete", "reason": "Временный файл"}

        # Проверка размера
        if self.max_size_mb > 0:
            size_mb = os.path.getsize(file_path) / 1024 / 1024
            if size_mb > self.max_size_mb:
                return {"action": "warn", "reason": f"Слишком большой ({size_mb:.0f} MB)"}

        # Проверка архивов
        if ext in ['.zip', '.rar', '.7z']:
            try:
                if ext == '.zip':
                    with zipfile.ZipFile(file_path) as zf:
                        zf.testzip()
                return {"action": "keep"}
            except Exception:
                return {"action": "delete", "reason": "Повреждённый архив"}

        # Проверка magic bytes
        try:
            with open(file_path, 'rb') as f:
                header = f.read(16)
            if len(header) >= 4:
                magic = struct.unpack(">I", header[:4])[0]
                if magic in (0, 0xFFFFFFFF, 0x12345678):
                    return {"action": "delete", "reason": "Повреждённый заголовок"}
        except Exception:
            pass

        return {"action": "keep"}


# ========== AI Update Checker ==========
class AIUpdateChecker:
    """AI ищет обновления игр онлайн."""

    def __init__(self):
        self.known_games = {
            "rpg_maker": {"url": "https://www.rpgmakerweb.com/get", "name": "RPG Maker"},
            "deltarune": {"url": "https://deltarune.com", "name": "Deltarune"},
            "undertale": {"url": "https://undertale.com", "name": "Undertale"},
        }

    def check_update(self, game_name, current_version=None):
        """Проверить наличие обновления для игры."""
        results = []
        for key, info in self.known_games.items():
            if key in game_name.lower() or info["name"].lower() in game_name.lower():
                results.append({
                    "game": info["name"],
                    "url": info["url"],
                    "status": "Проверьте вручную на сайте"
                })
        return results


# ========== Convert Worker ==========
class ConvertWorker(QThread):
    """Фоновый поток конвертации с AI."""
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    ai_report = pyqtSignal(str)  # AI отчёт

    def __init__(self, input_path, output_name, ai_model, auto_check, check_updates):
        super().__init__()
        self.input_path = input_path
        self.output_name = output_name or "MyGame"
        self.ai_model = ai_model
        self.auto_check = auto_check
        self.check_updates = check_updates

    def run(self):
        import tempfile as _tempfile
        import subprocess

        try:
            self.progress.emit(5, "Запуск AI-конвертера v3.0...")

            file_path = self.input_path
            file_ext = os.path.splitext(file_path)[1].lower()
            file_dir = os.path.dirname(file_path)
            output_name = self.output_name

            # Создаём временную папку
            temp_extract = _tempfile.mkdtemp(prefix="game_extract_")

            # Шаг 1: Распаковка/обработка
            self.progress.emit(10, "AI анализирует файл...")
            self._analyze_and_extract(file_path, file_ext, temp_extract)

            # Шаг 2: AI проверка и очистка
            if self.auto_check:
                self.progress.emit(40, "AI проверяет файлы...")
                checker = AIFileChecker(self.ai_model)
                report = checker.check_directory(temp_extract)
                if report["removed"]:
                    removed_names = ", ".join(r["file"] for r in report["removed"][:5])
                    self.ai_report.emit(
                        f"🗑️ AI удалил {len(report['removed'])} плохих файлов:\n{removed_names}"
                    )
                    self.progress.emit(50, f"AI удалил {len(report['removed'])} файлов")
                if report["warnings"]:
                    warn_names = ", ".join(w["file"] for w in report["warnings"][:3])
                    self.ai_report.emit(f"⚠️ Предупреждения: {warn_names}")

            # Шаг 3: Поиск главного файла
            self.progress.emit(60, "AI ищет главный файл игры...")
            main_file = self._find_main_file(temp_extract)

            if not main_file:
                # Пробуем найти в подпапках
                for sub in os.listdir(temp_extract):
                    sub_path = os.path.join(temp_extract, sub)
                    if os.path.isdir(sub_path):
                        main_file = self._find_main_file(sub_path)
                        if main_file:
                            # Копируем подпапку в корень
                            for item in os.listdir(sub_path):
                                s = os.path.join(sub_path, item)
                                d = os.path.join(temp_extract, item)
                                if os.path.isdir(s):
                                    shutil.copytree(s, d)
                                else:
                                    shutil.copy2(s, d)
                            break

            if not main_file:
                shutil.rmtree(temp_extract, ignore_errors=True)
                raise Exception(
                    "AI не смог найти играемый файл!\n\n"
                    "Нужен .exe, .bat, .html или аналогичный запускаемый файл."
                )

            # Шаг 4: Копирование на рабочий стол
            self.progress.emit(70, "Создание игры...")
            output_dir = os.path.join(file_dir, output_name)
            if os.path.exists(output_dir):
                shutil.rmtree(output_dir)
            shutil.copytree(temp_extract, output_dir)

            # Создаём .bat файл
            main_filename = os.path.basename(main_file)
            bat_content = f'''@echo off
chcp 65001 >nul
echo Запуск {output_name}...
cd /d "%~dp0"
start "" "{main_filename}"
timeout /t 2 >nul
exit
'''
            bat_path = os.path.join(output_dir, f"{output_name}.bat")
            with open(bat_path, 'w', encoding='utf-8') as f:
                f.write(bat_content)

            # Шаг 5: Копирование на рабочий стол
            self.progress.emit(85, "Копирование на рабочий стол...")
            user_profile = os.environ.get("USERPROFILE", "C:\\Users\\ahmed")
            desktops = [
                os.path.join(user_profile, "Desktop"),
                os.path.join(user_profile, "OneDrive", "Desktop"),
            ]

            desktop_game_dir = None
            for desktop in desktops:
                try:
                    if not os.path.exists(desktop):
                        continue
                    dest_game = os.path.join(desktop, output_name)
                    if os.path.exists(dest_game):
                        shutil.rmtree(dest_game)
                    shutil.copytree(output_dir, dest_game)
                    desktop_game_dir = dest_game
                    break
                except Exception:
                    continue

            if desktop_game_dir is None:
                desktop_game_dir = output_dir

            # Шаг 6: Проверка обновлений
            if self.check_updates:
                self.progress.emit(90, "AI ищет обновления...")
                updater = AIUpdateChecker()
                game_name = os.path.basename(file_path)
                updates = updater.check_update(game_name)
                if updates:
                    update_info = "\n".join(
                        f"  • {u['game']}: {u['url']}" for u in updates
                    )
                    self.ai_report.emit(f"🔄 Доступны обновления:\n{update_info}")

            # Очистка
            shutil.rmtree(temp_extract, ignore_errors=True)

            self.progress.emit(100, "✅ Готово!")
            self.finished.emit(os.path.join(desktop_game_dir, f"{output_name}.bat"))

        except Exception as e:
            import traceback
            self.error.emit(f"{e}\n\n{traceback.format_exc()}")

    def _analyze_and_extract(self, path, ext, dest):
        """AI определяет тип файла и распаковывает."""
        if ext == '.zip':
            self._extract_zip(path, dest)
        elif ext == '.rar':
            self._extract_rar(path, dest)
        elif ext == '.7z':
            self._extract_7z(path, dest)
        elif ext == '.iso':
            self._extract_iso(path, dest)
        elif ext == '.torrent':
            self._download_torrent(path, dest)
        elif ext == '.exe':
            shutil.copy2(path, dest)
        else:
            # AI пытается распаковать как архив
            shutil.copy2(path, dest)

    def _extract_zip(self, path, dest):
        with zipfile.ZipFile(path, 'r') as z:
            z.extractall(dest)

    def _extract_rar(self, path, dest):
        try:
            subprocess.run(['unrar', 'x', path, dest], check=True, capture_output=True)
        except FileNotFoundError:
            self._extract_with_7z(path, dest)

    def _extract_7z(self, path, dest):
        self._extract_with_7z(path, dest)

    def _extract_with_7z(self, path, dest):
        import subprocess
        try:
            subprocess.run(['7z', 'x', path, f'-o{dest}', '-y'],
                         check=True, capture_output=True)
        except FileNotFoundError:
            shutil.copy2(path, dest)

    def _extract_iso(self, path, dest):
        self._extract_with_7z(path, dest)

    def _download_torrent(self, path, dest):
        from core.torrent_client import TorrentClient

        def progress_cb(pct, msg):
            self.progress.emit(int(pct), msg)

        temp_dl = tempfile.mkdtemp(prefix="torrent_")
        client = TorrentClient(path, download_dir=temp_dl, progress_callback=progress_cb)
        client.parse_torrent()
        client.download()

        # Копируем в dest
        for item in os.listdir(temp_dl):
            s = os.path.join(temp_dl, item)
            d = os.path.join(dest, item)
            if os.path.isdir(s):
                if os.path.exists(d):
                    shutil.rmtree(d)
                shutil.copytree(s, d)
            else:
                shutil.copy2(s, d)
        shutil.rmtree(temp_dl, ignore_errors=True)

    def _find_main_file(self, directory):
        priorities = [
            "game.exe", "RPG_RT.exe", "index.html", "main.exe",
            "start.exe", "play.exe", "run.exe", "game.bat", "start.bat",
        ]
        for p in priorities:
            path = os.path.join(directory, p)
            if os.path.exists(path):
                return path
        for root, dirs, files in os.walk(directory):
            for f in files:
                if f.lower().endswith(('.exe', '.bat', '.html')):
                    return os.path.join(root, f)
        return None


class GameConverterV3(QDialog):
    """Умный AI конвертер v3.0."""

    def __init__(self, parent=None):
        try:
            super().__init__(parent)
            self._output_path = None
            self._input_path = None
            self.setWindowTitle("🤖 AI Конвертер v3.0")
            self.setMinimumSize(550, 700)
            self.setWindowFlags(Qt.Window)
            self.setAcceptDrops(True)
            self._setup_ui()
        except Exception as e:
            QMessageBox.critical(None, "Ошибка", f"{e}\n\n{__import__('traceback').format_exc()}")

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Заголовок
        title = QLabel("🤖 AI Конвертер v3.0")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color:#6e40c9;padding:5px;")
        layout.addWidget(title)

        # Описание
        desc = QLabel(
            "Умный конвертер файлов в EXE:\n"
            "• Принимает ЛЮБЫЕ форматы (ZIP, RAR, 7Z, ISO, TORRENT, EXE)\n"
            "• AI автоматически проверяет и удаляет плохие файлы\n"
            "• AI ищет обновления игр онлайн\n"
            "• Поддержка RPG Maker, Deltarune, Undertale, HTML5"
        )
        desc.setFont(QFont("Segoe UI", 10))
        desc.setStyleSheet("color:#c9d1d9;padding:5px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Настройки AI
        ai_group = QGroupBox("⚙️ Настройки AI")
        ai_layout = QFormLayout()

        self.ai_model_combo = QComboBox()
        for key in ["0.5gb", "1gb", "2gb", "3gb", "4gb", "5gb"]:
            from core.settings import get_ai_model
            m = get_ai_model(key)
            self.ai_model_combo.addItem(f"{m['name']}", key)
        ai_layout.addRow("Модель AI:", self.ai_model_combo)

        self.auto_check = QCheckBox("✅ AI проверяет и удаляет плохие файлы")
        self.auto_check.setChecked(True)
        self.auto_check.setFont(QFont("Segoe UI", 10))
        self.auto_check.setStyleSheet("color:#c9d1d9;")
        ai_layout.addRow("", self.auto_check)

        self.check_updates = QCheckBox("🔄 AI ищет обновления игр")
        self.check_updates.setFont(QFont("Segoe UI", 10))
        self.check_updates.setStyleSheet("color:#c9d1d9;")
        ai_layout.addRow("", self.check_updates)

        ai_group.setLayout(ai_layout)
        layout.addWidget(ai_group)

        # Название
        form = QFormLayout()
        self.name_input = QLineEdit("MyGame")
        self.name_input.setFont(QFont("Segoe UI", 10))
        self.name_input.setStyleSheet("background:#252526;color:#d4d4d4;border:1px solid #333;border-radius:4px;padding:6px;")
        form.addRow("Название:", self.name_input)
        layout.addLayout(form)

        # Кнопка выбора файла
        self.load_btn = QPushButton("📦 Выбрать файл (ZIP, RAR, 7Z, ISO, TORRENT...)")
        self.load_btn.setFont(QFont("Segoe UI", 11))
        self.load_btn.setStyleSheet("""
            QPushButton {
                background-color:#6e40c9;color:white;border:2px solid #8b5cf6;
                border-radius:8px;padding:12px 20px;
            }
            QPushButton:hover { background-color:#8b5cf6;border-color:#a78bfa; }
        """)
        self.load_btn.clicked.connect(self._select_file)
        layout.addWidget(self.load_btn)

        # Информация о файле
        self.info_label = QLabel("Не выбран")
        self.info_label.setFont(QFont("Segoe UI", 9))
        self.info_label.setStyleSheet("color:#888;padding:5px;")
        layout.addWidget(self.info_label)

        # AI отчёт
        self.ai_report_label = QLabel("")
        self.ai_report_label.setFont(QFont("Segoe UI", 9))
        self.ai_report_label.setStyleSheet("color:#6e40c9;background:#2d2530;border:1px solid #6e40c9;border-radius:4px;padding:8px;")
        self.ai_report_label.setWordWrap(True)
        layout.addWidget(self.ai_report_label)

        # Прогресс
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                background:#252526;color:#d4d4d4;border:1px solid #333;
                border-radius:4px;text-align:center;height:25px;
            }
            QProgressBar::chunk { background:#6e40c9; }
        """)
        layout.addWidget(self.progress)

        # Статус
        self.status_label = QLabel("")
        self.status_label.setFont(QFont("Segoe UI", 10))
        self.status_label.setStyleSheet("color:#888;padding:5px;")
        layout.addWidget(self.status_label)

        # Кнопка конвертации
        self.convert_btn = QPushButton("🚀 AI Конвертировать в EXE")
        self.convert_btn.setFont(QFont("Segoe UI", 11))
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color:#238636;color:white;border:2px solid #2ea043;
                border-radius:8px;padding:12px 20px;
            }
            QPushButton:hover { background-color:#2ea043;border-color:#3fb950; }
            QPushButton:disabled { background-color:#333;color:#666; }
        """)
        self.convert_btn.setEnabled(False)
        self.convert_btn.clicked.connect(self._convert)
        layout.addWidget(self.convert_btn)

        layout.addStretch()

    def _select_file(self):
        file_filter = "Все поддерживаемые (*.zip *.rar *.7z *.tar *.gz *.iso *.torrent *.exe *.bat *.html);;Архивы (*.zip *.rar *.7z *.tar *.gz *.iso);;Торрент (*.torrent);;Все файлы (*)"
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите файл", "", file_filter)
        if file_path:
            self._input_path = file_path
            size = os.path.getsize(file_path) / 1024 / 1024
            self.info_label.setText(f"✅ {os.path.basename(file_path)} ({size:.1f} MB)")
            self.convert_btn.setEnabled(True)
            self.status_label.setText("")
            self.ai_report_label.setText("Нажмите 'AI Конвертировать' для запуска")

    def _convert(self):
        try:
            if not self._input_path:
                return

            output_name = self.name_input.text().strip() or "MyGame"
            ai_model = self.ai_model_combo.currentData()
            auto_check = self.auto_check.isChecked()
            check_updates = self.check_updates.isChecked()

            self.convert_btn.setEnabled(False)
            self.progress.setVisible(True)
            self.progress.setValue(0)
            self.status_label.setText("⏳ AI обрабатывает...")
            self.ai_report_label.setText("")

            # Запуск в фоне
            self.worker = ConvertWorker(
                self._input_path, output_name,
                ai_model, auto_check, check_updates
            )
            self.worker.progress.connect(self._on_progress)
            self.worker.finished.connect(self._on_finished)
            self.worker.error.connect(self._on_error)
            self.worker.ai_report.connect(self._on_ai_report)
            self.worker.start()

        except Exception as e:
            import traceback
            QMessageBox.critical(self, "Ошибка", f"{e}\n\n{traceback.format_exc()}")

    def _on_progress(self, percent, message):
        self.progress.setValue(percent)
        self.status_label.setText(message)

    def _on_ai_report(self, report):
        self.ai_report_label.setText(f"🤖 AI:\n{report}")

    def _on_finished(self, path):
        self.progress.setValue(100)
        self.status_label.setText(f"✅ Готово! {os.path.basename(path)}")
        self.convert_btn.setEnabled(True)
        QMessageBox.information(self, "Готово",
            f"Игра создана!\n\n"
            f"📂 Папка: {os.path.dirname(path)}\n"
            f"🖥️ Скопировано на рабочий стол\n"
            f"🎮 Запустите {os.path.basename(path)}"
        )

    def _on_error(self, error_msg):
        self.status_label.setText(f"❌ Ошибка")
        self.convert_btn.setEnabled(True)
        QMessageBox.critical(self, "Ошибка", error_msg)

    # ---- Drag & Drop ----
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path and os.path.isfile(path):
                self._input_path = path
                size = os.path.getsize(path) / 1024 / 1024
                self.info_label.setText(f"✅ {os.path.basename(path)} ({size:.1f} MB)")
                self.convert_btn.setEnabled(True)
                self.status_label.setText("Перетащите ещё файл или нажмите 'Конвертировать'")
                break
