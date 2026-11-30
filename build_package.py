"""
Скрипт для создания установочного пакета OpenEverything.
Собирает .exe, HTML страницу и всё необходимое в одну папку.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(PROJECT_DIR, "dist_package")
BUILD_DIR = os.path.join(PROJECT_DIR, "build")
EXE_DIR = os.path.join(PROJECT_DIR, "dist")


def clean():
    """Очистить предыдущие сборки."""
    for path in [DIST_DIR, BUILD_DIR]:
        if os.path.exists(path):
            shutil.rmtree(path)
            print(f"  Удалено: {path}")


def build_exe():
    """Собрать .exe через PyInstaller."""
    print("\n[1/3] Сборка .exe...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--onefile",
        "--name", "OpenEverything",
        "--windowed",
        "--icon=assets/icon.ico",
        "--add-data", "assets/icon.ico;assets",
        "--add-data", "README.md;.",
        "main.py"
    ]
    result = subprocess.run(cmd, cwd=PROJECT_DIR)
    if result.returncode != 0:
        print("  ❌ Ошибка сборки .exe")
        sys.exit(1)
    print("  ✅ .exe собран")


def create_package():
    """Создать установочный пакет."""
    print("\n[2/3] Создание пакета...")
    os.makedirs(DIST_DIR, exist_ok=True)

    # Копируем .exe
    exe_src = os.path.join(EXE_DIR, "OpenEverything.exe")
    exe_dst = os.path.join(DIST_DIR, "OpenEverything.exe")
    if os.path.exists(exe_src):
        shutil.copy2(exe_src, exe_dst)
        print(f"  ✅ Скопирован: OpenEverything.exe")
    else:
        print("  ⚠️ .exe не найден, пропускаем")

    # Копируем HTML страницу
    html_src = os.path.join(PROJECT_DIR, "index.html")
    html_dst = os.path.join(DIST_DIR, "index.html")
    if os.path.exists(html_src):
        shutil.copy2(html_src, html_dst)
        print(f"  ✅ Скопирован: index.html")

    # Копируем README
    readme_src = os.path.join(PROJECT_DIR, "README.md")
    readme_dst = os.path.join(DIST_DIR, "README.md")
    if os.path.exists(readme_src):
        shutil.copy2(readme_src, readme_dst)
        print(f"  ✅ Скопирован: README.md")

    # Создаём .bat для запуска
    bat_content = """@echo off
title OpenEverything
start "" "OpenEverything.exe"
exit
"""
    bat_dst = os.path.join(DIST_DIR, "Запуск.bat")
    with open(bat_dst, "w", encoding="utf-8") as f:
        f.write(bat_content)
    print(f"  ✅ Создан: Запуск.bat")

    # Создаём .url для прямой ссылки
    url_content = "[InternetShortcut]\nURL=file:///" + exe_dst.replace("\\", "/") + "\n"
    url_dst = os.path.join(DIST_DIR, "Скачать.url")
    with open(url_dst, "w", encoding="utf-8") as f:
        f.write(url_content)

    # Показываем размер
    total_size = 0
    for root, dirs, files in os.walk(DIST_DIR):
        for file in files:
            total_size += os.path.getsize(os.path.join(root, file))
    size_mb = total_size / (1024 * 1024)
    print(f"\n  📦 Пакет готов: {DIST_DIR}")
    print(f"  📏 Размер: {size_mb:.1f} МБ")
    print(f"\n  Файлы в пакете:")
    for item in sorted(os.listdir(DIST_DIR)):
        item_path = os.path.join(DIST_DIR, item)
        if os.path.isfile(item_path):
            fsize = os.path.getsize(item_path) / (1024 * 1024)
            print(f"    - {item} ({fsize:.1f} МБ)")


def create_zip():
    """Создать ZIP архив."""
    import zipfile
    zip_path = os.path.join(PROJECT_DIR, "OpenEverything_v1.0.zip")
    print(f"\n[3/3] Создание ZIP: {zip_path}")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(DIST_DIR):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, PROJECT_DIR)
                zf.write(file_path, arcname)
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"  ✅ ZIP создан: {size_mb:.1f} МБ")


def main():
    print("=" * 50)
    print("  OpenEverything — Сборка пакета")
    print("=" * 50)

    clean()
    build_exe()
    create_package()
    create_zip()

    print("\n" + "=" * 50)
    print("  ✅ ГОТОВО!")
    print("=" * 50)
    print(f"\n  Пакет: {DIST_DIR}")
    print(f"  ZIP:   OpenEverything_v1.0.zip")
    print("\n  Для загрузки с сайта:")
    print("    1. Размести index.html на хостинге")
    print("    2. Положи OpenEverything.exe рядом с index.html")
    print("    3. Или загрузи OpenEverything_v1.0.zip")


if __name__ == "__main__":
    main()
