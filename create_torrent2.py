"""Создание тестового .torrent с правильным bencode"""
import sys
import os
import hashlib

sys.path.insert(0, '.')
from core.torrent_client import bencode

# Создаём тестовый HTML
html = b'<!DOCTYPE html><html><body><h1>Test Game</h1></body></html>'

# Создаём info dict — КЛЮЧИ ДОЛЖНЫ БЫТЬ СТРОКАМИ!
info = {
    'name': 'TestGame',
    'piece length': 16384,
    'pieces': hashlib.sha1(html).digest(),
    'files': [{
        'path': ['index.html'],
        'length': len(html),
    }]
}

# Создаём torrent dict — КЛЮЧИ СТРОКАМИ!
torrent = {
    'announce': 'http://tracker.example.com:80/announce',
    'info': info,
}

# Кодируем
torrent_data = bencode(torrent)

with open('test_game.torrent', 'wb') as f:
    f.write(torrent_data)

print(f'Создан test_game.torrent: {len(torrent_data)} байт')
print(f'Первые 50 байт: {torrent_data[:50]}')

# Проверяем что можем распарсить
from core.torrent_client import bdecode
parsed, _ = bdecode(torrent_data)
print(f'Проверка: name={parsed[b"info"][b"name"]}')
print('✅ Валидный .torrent!')
