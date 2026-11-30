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
    ".pdf": "document",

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
    """Определить тип файла по расширению.

    Возвращает: 'archive', 'image', 'text', 'code', 'document', 'audio', 'video', 'unknown'
    """
    _, ext = os.path.splitext(file_path.lower())

    # Проверка расширений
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
    """Прочитать первые строки текстового файла."""
    import chardet

    try:
        with open(file_path, "rb") as f:
            raw = f.read(10 * 1024)  # 10KB

        encoding = chardet.detect(raw)["encoding"] or "utf-8"

        with open(file_path, "r", encoding=encoding, errors="replace") as f:
            lines = []
            for i, line in enumerate(f):
                if i >= max_lines:
                    lines.append(f"... ({max_lines} строк показано)")
                    break
                lines.append(line.rstrip())

        return "\n".join(lines)
    except Exception:
        return f"[Не удалось прочитать файл: {file_path}]"
