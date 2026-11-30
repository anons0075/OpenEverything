# -*- mode: python ; coding: utf-8 -*-
import os

# Путь к Python для встраивания
python_home = r"C:\Python315"

# Собираем бинарники Python (формат: (source, dest))
python_binaries = []
for item in ['python.exe', 'pythonw.exe', 'python315.dll', 'python315.zip']:
    src = os.path.join(python_home, item)
    if os.path.exists(src):
        python_binaries.append((src, '.'))

# DLLs из DLLs и dlls
for d in ['DLLs', 'dlls']:
    src_dir = os.path.join(python_home, d)
    if os.path.isdir(src_dir):
        for f in os.listdir(src_dir):
            if f.endswith(('.dll', '.pyd')):
                src = os.path.join(src_dir, f)
                python_binaries.append((src, '.'))

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=python_binaries,
    datas=[('assets/icon.ico', 'assets')],
    hiddenimports=[
        'gui.game_converter',
        'gui.media_grid',
        'handlers.archive',
        'handlers.image',
        'handlers.text',
        'handlers.code',
        'handlers.document',
        'handlers.pdf',
        'handlers.pptx',
        'core.detector',
        'core.handler',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='OpenEverything',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/icon.ico'],
)
