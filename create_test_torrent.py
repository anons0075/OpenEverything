import hashlib, os, struct

# Создаём тестовый HTML файл
html_content = b'''<!DOCTYPE html>
<html>
<head><title>Test Game</title></head>
<body><h1>My Game</h1>
<script>alert('Game Started!');</script>
</body></html>'''

# Создаём директорию
os.makedirs('test_game', exist_ok=True)
with open('test_game/index.html', 'wb') as f:
    f.write(html_content)

# Создаём .torrent
piece_length = 16384
pieces = hashlib.sha1(html_content).digest()

info = {
    b'name': b'TestGame',
    b'piece length': piece_length,
    b'pieces': pieces,
    b'files': [{
        b'path': [b'index.html'],
        b'length': len(html_content),
    }]
}

def bencode(v):
    if isinstance(v, str): v = v.encode()
    if isinstance(v, bytes): return str(len(v)).encode() + b':' + v
    if isinstance(v, dict):
        r = [b'd']
        for k, val in v.items():
            r.append(bencode(k))
            r.append(bencode(val))
        r.append(b'e')
        return b''.join(r)
    if isinstance(v, list):
        r = [b'l']
        for item in v:
            r.append(bencode(item))
        r.append(b'e')
        return b''.join(r)
    if isinstance(v, int):
        return b'i' + str(v).encode() + b'e'
    raise ValueError

info_bytes = bencode(info)
torrent = {
    b'announce': b'http://tracker.example.com:80/announce',
    b'info': info,
}

with open('test_game.torrent', 'wb') as f:
    f.write(bencode(torrent))

print(f'Создан test_game.torrent: {os.path.getsize("test_game.torrent")} байт')
print(f'Info hash: {hashlib.sha1(info_bytes).hexdigest()}')
