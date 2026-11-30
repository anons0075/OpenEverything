"""
Конвертер ZIP → EXE.
Загружаешь ZIP с игрой — получаешь .exe файл.
Поддерживает RPG Maker, HTML5 игры, любые другие.
"""
import os
import sys
import zipfile
import shutil
import tempfile
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit,
    QFileDialog, QMessageBox, QProgressBar, QGroupBox,
    QFormLayout, QLineEdit, QCheckBox, QSizePolicy
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal


class ConvertWorker(QThread):
    """Фоновый поток конвертации."""
    progress = pyqtSignal(int, str)  # percent, message
    finished = pyqtSignal(str)  # output path
    error = pyqtSignal(str)

    def __init__(self, zip_path, output_name, use_icon, icon_path):
        super().__init__()
        self.zip_path = zip_path
        self.output_name = output_name
        self.use_icon = use_icon
        self.icon_path = icon_path

    def run(self):
        import tempfile as _tempfile
        log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "convert.log")

        def log(msg):
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(msg + '\n')

        try:
            log(f"=== worker.run() START ===")
            self.progress.emit(5, "Начало конвертации...")
            log(f"zip_path: {self.zip_path}")
            log(f"output_name: {self.output_name}")

            zip_basename = os.path.basename(self.zip_path)
            zip_dir = os.path.dirname(self.zip_path)
            output_name = self.output_name or "MyGame"

            launcher_dir = _tempfile.mkdtemp(prefix="launcher_")
            launcher_script = os.path.join(launcher_dir, "launcher.py")
            log(f"launcher: {launcher_script}")

            launcher_code = f'''
import os
import sys
import zipfile
import subprocess
import webbrowser
import shutil

def find_main_file(extracted):
    """Найти главный файл в распакованной игре."""
    priorities = ["game.exe", "RPG_RT.exe", "index.html", "main.exe", 
                  "start.exe", "play.exe", "run.exe", "game.bat", "start.bat"]
    
    for p in priorities:
        path = os.path.join(extracted, p)
        if os.path.exists(path):
            return path
    
    for root, dirs, files in os.walk(extracted):
        for f in files:
            if f.lower() in [p.lower() for p in priorities]:
                return os.path.join(root, f)
    
    for root, dirs, files in os.walk(extracted):
        for f in files:
            if f.lower().endswith(('.exe', '.bat', '.html')):
                return os.path.join(root, f)
    
    return extracted

# Путь к ZIP рядом с EXE
exe_dir = sys._MEIPASS if hasattr(sys, "_MEIPASS") else os.path.dirname(os.path.abspath(__file__))
zip_path = os.path.join(exe_dir, "{zip_basename}")

if not os.path.exists(zip_path):
    print(f"ZIP не найден: {{zip_path}}")
    input("Нажмите Enter...")
    sys.exit(1)

# Распаковываем в temp
import tempfile
temp_dir = tempfile.mkdtemp(prefix="game_")
print(f"Распаковка...")

try:
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(temp_dir)
    print(f"Распаковано.")
except Exception as e:
    print(f"Ошибка ZIP: {{e}}")
    input("Нажмите Enter...")
    sys.exit(1)

# Ищем главный файл
main = find_main_file(temp_dir)
print(f"Главный файл: {{main}}")

if os.path.isfile(main):
    if main.endswith(".exe"):
        subprocess.Popen([main], cwd=os.path.dirname(main))
    elif main.endswith((".bat", ".cmd")):
        subprocess.Popen(["cmd", "/c", main], cwd=os.path.dirname(main))
    elif main.endswith(".html"):
        webbrowser.open("file://" + os.path.abspath(main))
    else:
        subprocess.Popen([main], cwd=os.path.dirname(main))
else:
    os.startfile(main)

print("Игра запущена!")
input("Нажмите Enter для выхода...")
'''
            with open(launcher_script, 'w', encoding='utf-8') as f:
                f.write(launcher_code)
            log(f"Лаунчер создан: {launcher_script}")

            # Собираем через PyInstaller — БЕЗ --add-data, просто лаунтер
            exe_name = f"{output_name}.exe"
            exe_path = os.path.join(zip_dir, exe_name)

            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--onefile",
                "--name", output_name,
                "--distpath", zip_dir,
                "--workpath", os.path.join(_tempfile.gettempdir(), "pyinstaller_build"),
                "--noconfirm",
                launcher_script
            ]
            log(f"PyInstaller cmd: {' '.join(cmd)}")

            self.progress.emit(70, "Сборка EXE...")
            self.progress.emit(80, "Компиляция...")
            import subprocess as sp
            result = sp.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
            log(f"PyInstaller returncode: {result.returncode}")
            log(f"PyInstaller stdout (last 1000): {result.stdout[-1000:]}")
            log(f"PyInstaller stderr (last 1000): {result.stderr[-1000:]}")
            log(f"Файлы в out_dir: {os.listdir(zip_dir)}")

            if result.returncode != 0:
                raise Exception(f"Ошибка сборки PyInstaller:\n{result.stderr[-2000:]}")

            if os.path.exists(exe_path):
                log(f"EXE создан: {exe_path}, размер: {os.path.getsize(exe_path)}")
                self.progress.emit(100, "Готово!")
                self.finished.emit(exe_path)
            else:
                raise Exception(f"EXE не создан! Ожидался: {exe_path}\nФайлы: {os.listdir(zip_dir)}")

        except Exception as e:
            log(f"ОШИБКА: {e}")
            import traceback
            log(traceback.format_exc())
            self.error.emit(str(e))

    def _find_main_file(self, directory):
        """Найти главный файл игры."""
        priorities = [
            "game.exe", "RPG_RT.exe", "RPG_RT.ini",
            "index.html", "main.exe", "start.exe",
            "play.exe", "run.exe", "game.bat", "start.bat",
            "main.js", "app.exe", "client.exe",
            "game.rpgproject", "Game.rpgproject",
        ]

        # Сначала ищем в корне
        for p in priorities:
            path = os.path.join(directory, p)
            if os.path.exists(path):
                return path

        # Рекурсивный поиск
        for root, dirs, files in os.walk(directory):
            for f in files:
                if f.lower() in [p.lower() for p in priorities]:
                    return os.path.join(root, f)

        # Fallback: первый .exe или .html
        for root, dirs, files in os.walk(directory):
            for f in files:
                if f.lower().endswith(('.exe', '.bat', '.html')):
                    return os.path.join(root, f)

        return None


class GameConverter(QDialog):
    """Конвертер ZIP → EXE."""

    def __init__(self, parent=None):
        try:
            super().__init__(parent)
            self._output_path = None
            self._zip_path = None
            self.setWindowTitle("🎮 Конвертер ZIP → EXE")
            self.setMinimumSize(500, 600)
            self.setWindowFlags(Qt.Window)
            self._setup_ui()
        except Exception as e:
            import traceback
            QMessageBox.critical(None, "Ошибка создания окна", f"{e}\n\n{traceback.format_exc()}")
            raise

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Заголовок
        title = QLabel("🎮 Конвертер ZIP → EXE")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color:#6e40c9;padding:5px;")
        layout.addWidget(title)

        # Описание
        desc = QLabel(
            "Загрузи ZIP с игрой — получи .exe файл.\n"
            "Поддерживает RPG Maker, HTML5 игры, и другие.\n\n"
            "💡 Дельтарун, Undertale, другие RPG Maker игры работают!"
        )
        desc.setFont(QFont("Segoe UI", 10))
        desc.setStyleSheet("color:#c9d1d9;padding:5px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Название игры
        form = QFormLayout()
        self.name_input = QLineEdit("MyGame")
        self.name_input.setFont(QFont("Segoe UI", 10))
        self.name_input.setStyleSheet("background:#252526;color:#d4d4d4;border:1px solid #333;border-radius:4px;padding:6px;")
        form.addRow("Название EXE:", self.name_input)
        layout.addLayout(form)

        # Опции
        self.icon_check = QCheckBox("Использовать иконку из ZIP")
        self.icon_check.setFont(QFont("Segoe UI", 9))
        self.icon_check.setStyleSheet("color:#c9d1d9;")
        self.icon_check.setChecked(True)
        layout.addWidget(self.icon_check)

        # Кнопка выбора ZIP
        self.load_btn = QPushButton("📦 Выбрать ZIP с игрой")
        self.load_btn.setFont(QFont("Segoe UI", 11))
        self.load_btn.setStyleSheet("""
            QPushButton {
                background-color:#6e40c9;color:white;border:2px solid #8b5cf6;
                border-radius:8px;padding:12px 20px;
            }
            QPushButton:hover { background-color:#8b5cf6;border-color:#a78bfa; }
            QPushButton:pressed { background-color:#7c3aed;border-color:#6d28d9; }
            QPushButton:disabled { background-color:#333;color:#666;border-color:#333; }
        """)
        self.load_btn.clicked.connect(self._select_zip)
        layout.addWidget(self.load_btn)

        # Информация о файле
        self.info_label = QLabel("Не выбран")
        self.info_label.setFont(QFont("Segoe UI", 9))
        self.info_label.setStyleSheet("color:#888;padding:5px;")
        layout.addWidget(self.info_label)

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

        # Кнопки действий
        btn_layout = QVBoxLayout()

        self.convert_btn = QPushButton("🚀 Конвертировать в EXE")
        self.convert_btn.setFont(QFont("Segoe UI", 11))
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color:#238636;color:white;border:2px solid #2ea043;
                border-radius:8px;padding:12px 20px;
            }
            QPushButton:hover { background-color:#2ea043;border-color:#3fb950; }
            QPushButton:pressed { background-color:#2c974b;border-color:#238636; }
            QPushButton:disabled { background-color:#333;color:#666;border-color:#333; }
        """)
        self.convert_btn.setEnabled(False)
        self.convert_btn.clicked.connect(self._convert)
        btn_layout.addWidget(self.convert_btn)

        self.open_btn = QPushButton("📂 Открыть папку с игрой")
        self.open_btn.setFont(QFont("Segoe UI", 10))
        self.open_btn.setStyleSheet("""
            QPushButton {
                background-color:#2d2d30;color:white;border:2px solid #3e3e42;
                border-radius:6px;padding:8px 16px;
            }
            QPushButton:hover { background-color:#3e3e42;border-color:#555; }
            QPushButton:pressed { background-color:#444;border-color:#333; }
            QPushButton:disabled { color:#666;border-color:#333; }
        """)
        self.open_btn.setEnabled(False)
        self.open_btn.clicked.connect(self._open_folder)
        btn_layout.addWidget(self.open_btn)

        layout.addLayout(btn_layout)
        layout.addStretch()

    def _select_zip(self):
        """Выбрать ZIP файл."""
        import sys as _sys
        print(f"DEBUG _select_zip called", file=_sys.stderr, flush=True)
        
        zip_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите ZIP с игрой", "", "ZIP архив (*.zip)"
        )
        if zip_path:
            self._zip_path = zip_path
            size = os.path.getsize(zip_path) / 1024 / 1024
            self.info_label.setText(f"✅ {os.path.basename(zip_path)} ({size:.1f} MB)")
            self.convert_btn.setEnabled(True)
            self.status_label.setText("")
            print(f"DEBUG _zip_path set to: {zip_path}", file=_sys.stderr, flush=True)

    def _convert(self):
        """Начать конвертацию — синхронно."""
        # Путь для логов - туда же где EXE
        if getattr(sys, 'frozen', False):
            # Собранный EXE
            app_dir = os.path.dirname(os.path.abspath(sys.executable))
        else:
            # Python скрипт
            app_dir = os.path.dirname(os.path.abspath(__file__))
        debug_file = os.path.join(app_dir, "debug_convert.txt")
        
        # Пишем лог сразу, до любого try/except
        try:
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write("=== _convert() CALLED ===\n")
                f.write(f"sys.executable: {sys.executable}\n")
                f.write(f"app_dir: {app_dir}\n")
                f.write(f"sys.frozen: {getattr(sys, 'frozen', False)}\n")
                f.write(f"_zip_path attr exists: {hasattr(self, '_zip_path')}\n")
                f.write(f"_zip_path value: {getattr(self, '_zip_path', 'NOT_SET')}\n")
                f.flush()
        except Exception as fe:
            print(f"Failed to write debug: {fe}")
        
        try:
            if not getattr(self, '_zip_path', None):
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write("ERROR: no _zip_path, returning\n")
                return

            output_name = self.name_input.text().strip() or "MyGame"
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"output_name: {output_name}\n")
                
            self.convert_btn.setEnabled(False)
            self.progress.setVisible(True)
            self.progress.setValue(0)
            self.status_label.setText("⏳ Конвертация...")

            from PyQt5.QtCore import QCoreApplication
            QCoreApplication.processEvents()
            
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("Calling _do_convert...\n")
                f.flush()
            self._do_convert(self._zip_path, output_name, debug_file)
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("_do_convert returned successfully\n")
                
        except Exception as e:
            import traceback
            err_text = f"{e}\n\n{traceback.format_exc()}"
            try:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"FATAL EXCEPTION: {e}\n")
                    f.write(traceback.format_exc())
            except:
                pass
            try:
                err_file = os.path.join(app_dir, "error.txt")
                with open(err_file, "w", encoding="utf-8") as f:
                    f.write(err_text)
                self.status_label.setText(f"❌ ОШИБКА: {e}")
                self.convert_btn.setEnabled(True)
                QMessageBox.critical(self, "ОШИБКА!", err_text)
            except Exception as me:
                try:
                    with open(os.path.join(app_dir, "error.txt"), "a", encoding="utf-8") as f:
                        f.write(f"QMessageBox failed: {me}\n")
                except:
                    pass

    def _do_convert(self, zip_path, output_name, debug_file=None):
        """Выполнить конвертацию."""
        import tempfile as _tempfile
        import shutil
        from PyQt5.QtCore import QCoreApplication
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("_do_convert START\n")

        self.progress.setValue(5)
        QCoreApplication.processEvents()

        zip_basename = os.path.basename(zip_path)
        zip_dir = os.path.dirname(zip_path)
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"zip_basename: {zip_basename}\n")
                f.write(f"zip_dir: {zip_dir}\n")

        launcher_dir = _tempfile.mkdtemp(prefix="launcher_")
        launcher_script = os.path.join(launcher_dir, "launcher.py")
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"launcher_dir: {launcher_dir}\n")
                f.write(f"launcher_script: {launcher_script}\n")

        launcher_code = f'''
import os, sys, zipfile, subprocess, webbrowser

def find_main_file(extracted):
    priorities = ["game.exe", "RPG_RT.exe", "index.html", "main.exe",
                  "start.exe", "play.exe", "run.exe", "game.bat", "start.bat"]
    for p in priorities:
        path = os.path.join(extracted, p)
        if os.path.exists(path):
            return path
    for root, dirs, files in os.walk(extracted):
        for f in files:
            if f.lower().endswith(('.exe', '.bat', '.html')):
                return os.path.join(root, f)
    return extracted

exe_dir = sys._MEIPASS if hasattr(sys, "_MEIPASS") else os.path.dirname(os.path.abspath(__file__))
zip_path = os.path.join(exe_dir, "{zip_basename}")

if not os.path.exists(zip_path):
    print(f"ZIP not found: {{zip_path}}")
    input("Press Enter...")
    sys.exit(1)

import tempfile
temp_dir = tempfile.mkdtemp(prefix="game_")
with zipfile.ZipFile(zip_path, 'r') as zf:
    zf.extractall(temp_dir)

main = find_main_file(temp_dir)
if os.path.isfile(main):
    if main.endswith(".exe"):
        subprocess.Popen([main], cwd=os.path.dirname(main))
    elif main.endswith((".bat", ".cmd")):
        subprocess.Popen(["cmd", "/c", main], cwd=os.path.dirname(main))
    elif main.endswith(".html"):
        webbrowser.open("file://" + os.path.abspath(main))
    else:
        subprocess.Popen([main], cwd=os.path.dirname(main))
else:
    os.startfile(main)
'''
        with open(launcher_script, 'w', encoding='utf-8') as f:
            f.write(launcher_code)
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("launcher.py written\n")

        self.progress.setValue(30)
        QCoreApplication.processEvents()

        exe_name = f"{output_name}.exe"
        exe_path = os.path.join(zip_dir, exe_name)
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"exe_name: {exe_name}\n")
                f.write(f"exe_path: {exe_path}\n")
        
        # Используем встроенный Python если доступен
        python_exe = self._find_python(debug_file)
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"python_exe: {python_exe}\n")
        
        cmd = [
            python_exe or "python", "-m", "PyInstaller",
            "--onefile", "--name", output_name,
            "--distpath", zip_dir,
            "--workpath", os.path.join(_tempfile.gettempdir(), "pyinstaller_build"),
            "--noconfirm", launcher_script
        ]
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"cmd: {' '.join(cmd)}\n")

        self.progress.setValue(50)
        QCoreApplication.processEvents()

        import subprocess as sp
        self.status_label.setText("⏳ PyInstaller запускается...")
        QCoreApplication.processEvents()

        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("Running sp.run...\n")
                f.flush()
        
        result = sp.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"sp.run returned, rc={result.returncode}\n")
                f.write(f"stdout last 500: {result.stdout[-500:]}\n")
                f.write(f"stderr last 500: {result.stderr[-500:]}\n")
                f.write(f"files in zip_dir: {os.listdir(zip_dir)}\n")

        self.status_label.setText(f"⏳ PyInstaller finished, rc={result.returncode}")
        QCoreApplication.processEvents()

        if result.returncode != 0:
            raise Exception(f"PyInstaller error:\n{result.stderr[-1000:]}")

        if not os.path.exists(exe_path):
            raise Exception(f"EXE not created! Files: {os.listdir(zip_dir)}")
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write(f"EXE exists: {exe_path}, size: {os.path.getsize(exe_path)}\n")

        self.progress.setValue(100)
        QCoreApplication.processEvents()
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("Starting desktop copy...\n")
                f.flush()
        
        # Копируем на рабочий стол - ищем в OneDrive если есть
        try:
            # Сначала пробуем OneDrive Desktop
            onedrive_desktop = os.path.join(os.environ.get("USERPROFILE", "C:\\Users\\ahmed"), "OneDrive", "Desktop")
            if os.path.exists(onedrive_desktop):
                desktop = onedrive_desktop
            else:
                desktop = os.path.join(os.environ.get("USERPROFILE", "C:\\Users\\ahmed"), "Desktop")
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"desktop path: {desktop}\n")
        except Exception as ce:
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"desktop path failed: {ce}\n")
            desktop = os.path.join(os.environ.get("USERPROFILE", "C:\\Users\\ahmed"), "Desktop")

        desktop_exe = os.path.join(desktop, exe_name)
        try:
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"Copying to {desktop_exe}\n")
                    f.flush()
            shutil.copy2(exe_path, desktop_exe)
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write("Copy successful\n")
        except Exception as copy_err:
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"Copy FAILED: {copy_err}\n")
            QMessageBox.critical(self, "Ошибка копирования", f"Не удалось скопировать:\n{copy_err}")
            self.status_label.setText(f"❌ Ошибка копирования: {copy_err}")
            self.convert_btn.setEnabled(True)
            return

        zip_basename = os.path.basename(self._zip_path)
        desktop_zip = os.path.join(desktop, zip_basename)
        try:
            shutil.copy2(self._zip_path, desktop_zip)
        except Exception:
            pass

        # Показываем результат в статусной строке
        python_info = "💡 Встроенный Python — работает без установки!" if python_exe else "⚠️ Системный Python"
        self.status_label.setText(
            f"✅ Готово! {exe_name} ({os.path.getsize(exe_path) / 1024 / 1024:.1f} MB)\n"
            f"Скопировано на рабочий стол: {desktop_exe}\n"
            f"{python_info}"
        )
        
        if debug_file:
            with open(debug_file, 'a', encoding='utf-8') as f:
                f.write("SUCCESS - dialog should stay open\n")
        
        self.convert_btn.setEnabled(True)

    def _find_python(self, debug_file=None):
        """Найти Python: сначала встроенный, потом системный."""
        # 1. Встроенный Python из sys._MEIPASS
        if getattr(sys, 'frozen', False):
            meipass = getattr(sys, '_MEIPASS', '')
            for name in ['python.exe', 'pythonw.exe']:
                p = os.path.join(meipass, name)
                if os.path.exists(p):
                    if debug_file:
                        with open(debug_file, 'a', encoding='utf-8') as f:
                            f.write(f"Found embedded Python: {p}\n")
                    return p

        # 2. Системный Python
        python_exe = shutil.which("python")
        if python_exe:
            if debug_file:
                with open(debug_file, 'a', encoding='utf-8') as f:
                    f.write(f"Found system Python: {python_exe}\n")
            return python_exe

        return None

    def _on_error(self, error_msg):
        self.progress.setVisible(False)
        self.status_label.setText(f"❌ Ошибка: {error_msg}")
        self.convert_btn.setEnabled(True)
        
        # Читаем лог для детальной информации
        log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "convert.log")
        log_content = ""
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                log_content = f.read()
        except:
            pass
        
        full_error = f"{error_msg}\n\n--- Лог конвертации ---\n{log_content}" if log_content else error_msg
        
        QMessageBox.critical(self, "Ошибка", full_error)

    def _open_folder(self):
        if self._output_path and os.path.exists(self._output_path):
            os.startfile(os.path.dirname(self._output_path))
