# -*- coding: utf-8 -*-
"""
Определение типа файла по расширению и MIME-типу.
Возвращает строковый тип для роутинга в handlers.
"""

import os
import mimetypes

# Маппинг расширений -> внутренние типы
EXTENSION_MAP = {
    # Архивы
    ".zip": "archive",
    ".rar": "archive",
    ".7z": "archive",
    ".tar": "archive",
    ".gz": "archive",
    ".bz2": "archive",
    ".xz": "archive",
    ".tgz": "archive",
    ".tar.gz": "archive",
    ".zst": "archive",
    ".iso": "archive",

    # Изображения
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".gif": "image",
    ".bmp": "image",
    ".webp": "image",
    ".svg": "image",
    ".tiff": "image",
    ".tif": "image",
    ".ico": "image",
    ".avif": "image",
    ".heic": "image",
    ".heif": "image",

    # Текст
    ".txt": "text",
    ".log": "text",
    ".csv": "text",
    ".md": "text",
    ".rst": "text",
    ".ini": "text",
    ".cfg": "text",
    ".conf": "text",
    ".env": "text",

    # Код
    ".py": "code",
    ".js": "code",
    ".ts": "code",
    ".jsx": "code",
    ".tsx": "code",
    ".html": "code",
    ".htm": "code",
    ".css": "code",
    ".scss": "code",
    ".json": "code",
    ".xml": "code",
    ".yaml": "code",
    ".yml": "code",
    ".toml": "code",
    ".sql": "code",
    ".java": "code",
    ".c": "code",
    ".cpp": "code",
    ".h": "code",
    ".hpp": "code",
    ".cs": "code",
    ".go": "code",
    ".rs": "code",
    ".rb": "code",
    ".php": "code",
    ".sh": "code",
    ".bat": "code",
    ".ps1": "code",
    ".dockerfile": "code",
    ".makefile": "code",

    # Документы
    ".docx": "document",
    ".doc": "document",
    ".odt": "document",
    ".rtf": "document",
    ".pdf": "pdf",

    # PowerPoint
    ".pptx": "pptx",
    ".ppt": "pptx",

    # Аудио
    ".mp3": "audio",
    ".wav": "audio",
    ".ogg": "audio",
    ".flac": "audio",
    ".aac": "audio",
    ".wma": "audio",
    ".m4a": "audio",
    ".opus": "audio",
    ".aiff": "audio",
    ".ape": "audio",

    # Видео
    ".mp4": "video",
    ".avi": "video",
    ".mkv": "video",
    ".mov": "video",
    ".wmv": "video",
    ".flv": "video",
    ".webm": "video",
    ".m4v": "video",
    ".mpeg": "video",
    ".mpg": "video",
    ".3gp": "video",
}


def detect_file_type(file_path: str) -> str:
    """Определить тип файла по расширению."""
    _, ext = os.path.splitext(file_path.lower())

    if ext in EXTENSION_MAP:
        return EXTENSION_MAP[ext]

    # Fallback: MIME-тип
    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type:
        if mime_type.startswith("image/"):
            return "image"
        if mime_type.startswith("audio/"):
            return "audio"
        if mime_type.startswith("video/"):
            return "video"
        if mime_type.startswith("text/") or mime_type == "application/json":
            return "text"
        if mime_type in ("application/pdf",
                         "application/msword",
                         "application/vnd.openxmlformats-officedocument.wordprocessingml.document"):
            return "document"
        if mime_type.startswith("application/") and "zip" in mime_type:
            return "archive"

    return "unknown"


def get_preview_text(file_path: str, max_lines: int = 100) -> str:
    """Прочитать первые строки текстового файла с правильной кодировкой."""
    import chardet

    # Читаем байты
    try:
        with open(file_path, "rb") as f:
            raw = f.read()
    except Exception:
        return f"[Не удалось прочитать файл: {file_path}]"

    # ПРОВЕРКА НА БИНАРНЫЕ ФАЙЛЫ — null байты = точно не текст
    if b'\x00' in raw[:8192]:
        return "[Бинарный файл — не может быть прочитан как текст]"

    # Определяем кодировку
    if raw.startswith(b'\xef\xbb\xbf'):
        encoding = 'utf-8-sig'  # UTF-8 с BOM
    else:
        detected = chardet.detect(raw)
        encoding = detected['encoding'] or 'utf-8'
        # Fallback на популярные кодировки
        if encoding in ('ascii', None, 'UTF-16', 'UTF-32'):
            encoding = 'utf-8'

    # Пробуем прочитать
    try:
        text = raw.decode(encoding)
    except (UnicodeDecodeError, LookupError):
        # Fallback: Windows-1251 (для русских файлов)
        try:
            text = raw.decode('windows-1251')
        except Exception:
            # Последний вариант: UTF-8 с заменой
            text = raw.decode('utf-8', errors='replace')

    # Убираем BOM если остался
    if text.startswith('\ufeff'):
        text = text[1:]

    # Разбиваем на строки
    lines = text.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines.append(f"... ({max_lines} строк показано)")

    return '\n'.join(lines)


def _is_clean_text(text: str) -> bool:
    """Проверяет что текст не содержит странных символов."""
    # Убираем BOM если есть
    if text.startswith('\ufeff'):
        text = text[1:]
    
    garbage_count = 0
    total = len(text)
    if total == 0:
        return True

    for ch in text:
        cp = ord(ch)
        # Пропускаем нормальные символы
        if cp < 128:
            continue  # ASCII
        if 0x0400 <= cp <= 0x04FF:
            continue  # Кириллица
        if 0x3040 <= cp <= 0x30FF:
            continue  # Хирагана/Катакана
        if 0x4E00 <= cp <= 0x9FFF:
            continue  # CJK
        if 0xAC00 <= cp <= 0xD7AF:
            continue  # Корейский
        # Остальные символы считаем мусором
        garbage_count += 1

    # Если мусора меньше 5% — текст чистый
    return garbage_count / total < 0.05
