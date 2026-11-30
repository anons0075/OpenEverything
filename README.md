# OpenEverything — Универсальный просмотрщик файлов

Одна программа для всех файлов. Перетащил → открылось.

## Возможности

| Категория | Форматы |
|-----------|---------|
| **Архивы** | ZIP, RAR, 7Z, TAR, GZ, BZ2, XZ — просмотр содержимого + распаковка |
| **Изображения** | PNG, JPG, JPEG, GIF, BMP, WEBP, SVG, TIFF, ICO |
| **Текст** | TXT, LOG, CSV, MD, RST, INI, CFG, CONF, ENV |
| **Код** | PY, JS, TS, JSX, TSX, HTML, CSS, SCSS, JSON, XML, YAML, TOML, SQL, JAVA, C, CPP, CS, GO, RS, RB, PHP, SH, BAT, PS1, Dockerfile |
| **Аудио** | MP3, WAV, OGG, FLAC, AAC, WMA, M4A, OPUS — воспроизведение + метаданные |

## Установка

```bash
pip install PyQt5 rarfile Pillow python-docx mutagen chardet
```

## Запуск

```bash
python main.py
```

Или двойной клик по `run.bat`.

## Как использовать

1. **Drag & Drop** — перетащи файл в окно программы
2. **Кнопка** — нажми "Открыть файл"
3. **История** — двойной клик по недавнему файлу

## Архитектура

```
OpenEverything/
├── main.py              ← точка входа
├── gui/
│   └── main_window.py   ← главное окно, drag & drop, история
├── core/
│   ├── detector.py      ← определение типа файла
│   └── handler.py       ← роутер обработчиков
├── handlers/
│   ├── archive.py       ← ZIP, RAR, 7Z, TAR, GZ
│   ├── image.py         ← изображения
│   ├── text.py          ← текст + код
│   └── audio.py         ← аудио + воспроизведение
└── requirements.txt
```

## Расширение

Чтобы добавить новый формат:

1. Создай `handlers/myformat.py` с классом, наследуемым от `BaseHandler`
2. Добавь расширения в `extensions = [".myext"]`
3. Зарегистрируй в `gui/main_window.py._register_handlers()`

## Стек

- **PyQt5** — графический интерфейс
- **rarfile** — RAR архивы
- **Pillow** — изображения
- **mutagen** — аудио метаданные
- **chardet** — определение кодировки текста
- **7-Zip CLI** — 7Z архивы (автоматически находит установку)

## Планы

- [ ] DOCX — рендер текста и картинок
- [ ] PDF — рендер страниц
- [ ] XLSX — табличный просмотр
- [ ] Видео — встроенный плеер
- [ ] Сборка в .exe через PyInstaller
