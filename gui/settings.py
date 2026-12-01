"""
Окно настроек приложения OpenEverything
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QCheckBox, QGroupBox, QFormLayout, QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from core.settings import settings, save_settings, AI_MODELS, get_ai_model

class SettingsDialog(QDialog):
    """Окно настроек."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Настройки")
        self.setMinimumSize(500, 600)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        
        # Заголовок
        title = QLabel("⚙️ Настройки OpenEverything")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color:#6e40c9;padding:10px;")
        layout.addWidget(title)
        
        # AI Модель
        ai_group = QGroupBox("🤖 AI Ассистент")
        ai_layout = QFormLayout()
        
        self.ai_combo = QComboBox()
        for model_key in ["0.5gb", "1gb", "2gb", "3gb", "4gb", "5gb"]:
            model = get_ai_model(model_key)
            self.ai_combo.addItem(f"{model['name']}", model_key)
        
        # Установить текущую модель
        current = settings.get("ai_model", "0.5gb")
        index = self.ai_combo.findData(current)
        if index >= 0:
            self.ai_combo.setCurrentIndex(index)
        
        self.ai_combo.currentIndexChanged.connect(self._update_ai_description)
        ai_layout.addRow("Модель AI:", self.ai_combo)
        
        self.ai_desc = QLabel("")
        self.ai_desc.setWordWrap(True)
        self.ai_desc.setStyleSheet("color:#888;padding:5px;")
        ai_layout.addRow("Описание:", self.ai_desc)
        
        self._update_ai_description()
        ai_group.setLayout(ai_layout)
        layout.addWidget(ai_group)
        
        # Проверка файлов
        check_group = QGroupBox("🔍 Проверка файлов")
        check_layout = QVBoxLayout()
        
        self.check_files = QCheckBox("Проверять файлы перед скачиванием")
        self.check_files.setChecked(settings.get("auto_check_files", True))
        self.check_files.setFont(QFont("Segoe UI", 10))
        self.check_files.setStyleSheet("color:#c9d1d9;padding:5px;")
        check_layout.addWidget(self.check_files)
        
        desc_check = QLabel("✅ Работает для ВСЕХ моделей (от 0.5GB до 5GB)")
        desc_check.setFont(QFont("Segoe UI", 9, QFont.Bold))
        desc_check.setStyleSheet("color:#238636;padding:5px 0 0 20px;")
        desc_check.setWordWrap(True)
        check_layout.addWidget(desc_check)
        
        desc_check2 = QLabel("Удаляет повреждённые архивы, пустые файлы, проверяет целостность")
        desc_check2.setFont(QFont("Segoe UI", 9))
        desc_check2.setStyleSheet("color:#888;padding:0 0 0 20px;")
        desc_check2.setWordWrap(True)
        check_layout.addWidget(desc_check2)
        
        check_group.setLayout(check_layout)
        layout.addWidget(check_group)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Сохранить")
        save_btn.setFont(QFont("Segoe UI", 10))
        save_btn.setStyleSheet("""
            QPushButton {
                background-color:#238636;color:white;border:none;
                border-radius:6px;padding:10px 20px;
            }
            QPushButton:hover { background-color:#2ea043; }
        """)
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("❌ Отмена")
        cancel_btn.setFont(QFont("Segoe UI", 10))
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color:#2d2d30;color:white;border:1px solid #3e3e42;
                border-radius:6px;padding:10px 20px;
            }
            QPushButton:hover { background-color:#3e3e42; }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
    
    def _update_ai_description(self):
        """Обновить описание AI модели."""
        model_key = self.ai_combo.currentData()
        model = get_ai_model(model_key)
        
        desc = f"{model['description']}\n\nФункции:\n"
        for feature in model['features']:
            desc += f"  ✓ {feature}\n"
        
        self.ai_desc.setText(desc)
    
    def _save(self):
        """Сохранить настройки."""
        settings["ai_model"] = self.ai_combo.currentData()
        settings["auto_check_files"] = self.check_files.isChecked()
        
        if save_settings(settings):
            QMessageBox.information(self, "Сохранено", "Настройки сохранены!")
            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось сохранить настройки!")
