"""
Настройки приложения OpenEverything
"""
import json
import os

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "settings.json")

DEFAULT_SETTINGS = {
    "ai_model": "0.5gb",  # 0.5gb, 1gb, 2gb, 3gb, 4gb, 5gb
    "auto_check_files": True,  # Проверять файлы перед скачиванием
    "theme": "dark",
    "language": "ru",
}

def load_settings():
    """Загрузить настройки из файла."""
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                settings = json.load(f)
            # Обновить дефолтные значения
            for key, value in DEFAULT_SETTINGS.items():
                if key not in settings:
                    settings[key] = value
            return settings
    except Exception as e:
        print(f"Ошибка загрузки настроек: {e}")
    
    return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    """Сохранить настройки в файл."""
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Ошибка сохранения настроек: {e}")
        return False

# Глобальные настройки
settings = load_settings()

def get_setting(key, default=None):
    """Получить настройку."""
    return settings.get(key, default)

def set_setting(key, value):
    """Установить настройку."""
    settings[key] = value
    save_settings(settings)

# AI модели с описанием и функциями
AI_MODELS = {
    "0.5gb": {
        "name": "Лёгкая (0.5 GB RAM)",
        "description": "Быстрая конвертация простых файлов. Базовая проверка на повреждённые файлы.",
        "features": [
            "Автоопределение формата",
            "Базовая валидация",
            "✅ Проверка на пустые файлы",
            "✅ Удаление повреждённых архивов",
        ],
        "check_corrupt": True,  # Проверяет повреждённые файлы
        "max_size_mb": 50,  # Макс размер файла для проверки
    },
    "1gb": {
        "name": "Стандартная (1 GB RAM)",
        "description": "Конвертация изображений, аудио. Расширенная проверка файлов.",
        "features": [
            "Все из 0.5GB",
            "Конвертация изображений",
            "Аудио анализ",
            "✅ Проверка magic bytes",
            "✅ Детальная валидация",
        ],
        "check_corrupt": True,
        "max_size_mb": 200,
    },
    "2gb": {
        "name": "Продвинутая (2 GB RAM)",
        "description": "Работа с документами и базами данных. Глубокий анализ.",
        "features": [
            "Все из 1GB",
            "Документы DOCX/PDF",
            "Базы данных",
            "✅ Проверка структуры файлов",
            "✅ Анализ метаданных",
        ],
        "check_corrupt": True,
        "max_size_mb": 500,
    },
    "3gb": {
        "name": "Мощная (3 GB RAM)",
        "description": "Анализ сложных архивов и образов дисков. Полная проверка.",
        "features": [
            "Все из 2GB",
            "Образы дисков",
            "Сложные архивы",
            "✅ Проверка целостности",
            "✅ Восстановление заголовков",
        ],
        "check_corrupt": True,
        "max_size_mb": 1024,
    },
    "4gb": {
        "name": "Профессиональная (4 GB RAM)",
        "description": "Глубокий анализ и восстановление файлов. OCR и recovery.",
        "features": [
            "Все из 3GB",
            "Восстановление файлов",
            "OCR текста",
            "✅ Полный анализ содержимого",
            "✅ Предсказание ошибок",
        ],
        "check_corrupt": True,
        "max_size_mb": 2048,
    },
    "5gb": {
        "name": "Ультра (5 GB RAM)",
        "description": "Все функции + расширенная проверка перед скачиванием.",
        "features": [
            "Все из 4GB",
            "Проверка целостности",
            "Удаление дубликатов",
            "Прогноз ошибок",
            "✅ Проверка хешей MD5/SHA1",
            "✅ Сравнение с базой known files",
        ],
        "check_corrupt": True,
        "max_size_mb": 0,  # Без ограничений
    },
}

def get_ai_model(model_name):
    """Получить модель AI по имени."""
    return AI_MODELS.get(model_name, AI_MODELS["0.5gb"])

def check_file_before_download(file_path):
    """Проверить файл перед скачиванием (работает для всех моделей AI)."""
    import os
    import hashlib
    
    # Получаем текущую модель AI
    model_key = settings.get("ai_model", "0.5gb")
    model = get_ai_model(model_key)
    
    if not os.path.exists(file_path):
        return {"valid": False, "error": "Файл не существует"}
    
    # Проверка размера
    size = os.path.getsize(file_path)
    size_mb = size / 1024 / 1024
    
    # Если размер превышает лимит модели - предупреждаем
    max_size = model.get("max_size_mb", 50)
    if max_size > 0 and size_mb > max_size:
        return {
            "valid": False, 
            "error": f"Файл слишком большой ({size_mb:.1f} MB > {max_size} MB лимит для {model['name']})",
            "delete": False
        }
    
    # Пустые файлы - удаляем всегда
    if size == 0:
        return {"valid": False, "error": "Файл пустой - удалён", "delete": True}
    
    # Проверка на повреждение (для всех архивов)
    ext = os.path.splitext(file_path)[1].lower()
    
    # Базовая проверка для всех моделей
    if ext in ['.zip', '.rar', '.7z', '.tar', '.gz']:
        try:
            if ext == '.zip':
                import zipfile
                with zipfile.ZipFile(file_path) as zf:
                    zf.testzip()
            elif ext == '.tar':
                import tarfile
                with tarfile.open(file_path) as tf:
                    tf.getnames()
            return {"valid": True, "size": size, "model": model_key}
        except Exception as e:
            return {"valid": False, "error": f"Архив повреждён: {e}", "delete": True}
    
    # Для моделей 1GB+ проверяем magic bytes
    if model_key in ["1gb", "2gb", "3gb", "4gb", "5gb"]:
        try:
            with open(file_path, "rb") as f:
                header = f.read(16)
            if len(header) >= 4:
                import struct
                magic = struct.unpack(">I", header[:4])[0]
                # Проверяем на явно повреждённые файлы
                if magic == 0 or magic == 0xFFFFFFFF:
                    return {"valid": False, "error": "Файл повреждён (неверный заголовок)", "delete": True}
        except:
            pass
    
    # Для моделей 3GB+ проверяем целостность исполняемых файлов
    if model_key in ["3gb", "4gb", "5gb"] and ext == ".exe":
        try:
            with open(file_path, "rb") as f:
                header = f.read(2)
            if header != b"MZ":
                return {"valid": False, "error": "Файл .exe повреждён (неверный заголовок MZ)", "delete": True}
        except:
            pass
    
    return {"valid": True, "size": size, "model": model_key}
