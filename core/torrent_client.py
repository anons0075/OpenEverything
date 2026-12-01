"""
Встроенный торрент-клиент для скачивания .torrent файлов
"""
import os
import struct
import hashlib
import urllib.request
import urllib.parse
import time
import threading
import socket
import select
from collections import defaultdict


def bdecode(data):
    """Раскодировать bencoded данные."""
    data = data.strip()
    if not data:
        raise ValueError("Empty data")
    if data[0:1] == b'l':
        return bdecode_list(data[1:])
    elif data[0:1] == b'd':
        return bdecode_dict(data[1:])
    elif data[0:1] == b'i':
        return bdecode_int(data[1:])
    elif data[0:1].isdigit():
        return bdecode_string(data)
    else:
        raise ValueError(f"Unknown bencode: {data[:20]}")


def bdecode_list(data):
    lst = []
    idx = 0
    while idx < len(data) and data[idx:idx+1] != b'e':
        val, size = bdecode(data[idx:])
        lst.append(val)
        idx += size
    return lst, idx + 1


def bdecode_dict(data):
    d = {}
    idx = 0
    while idx < len(data) and data[idx:idx+1] != b'e':
        key, size = bdecode_string(data[idx:])
        idx += size
        val, size = bdecode(data[idx:])
        d[key] = val
        idx += size
    return d, idx + 1


def bdecode_int(data):
    idx = data.index(b'e', 1)
    return int(data[1:idx]), idx + 1


def bdecode_string(data):
    colon = data.index(b':', 1)
    length = int(data[:colon])
    string = data[colon+1:colon+1+length]
    return string, colon + 1 + length


def bencode(data):
    """Кодировать данные в bencode."""
    if isinstance(data, int):
        return b'i' + str(data).encode() + b'e'
    elif isinstance(data, bytes):
        return str(len(data)).encode() + b':' + data
    elif isinstance(data, str):
        return bencode(data.encode('utf-8'))
    elif isinstance(data, list):
        r = [b'l']
        for item in data:
            r.append(bencode(item))
        r.append(b'e')
        return b''.join(r)
    elif isinstance(data, dict):
        r = [b'd']
        for k in sorted(data.keys()):
            r.append(bencode(k))
            r.append(bencode(data[k]))
        r.append(b'e')
        return b''.join(r)
    raise ValueError(f"Cannot bencode {type(data)}")


class TorrentClient:
    """BitTorrent client."""

    PROTOCOL = b"BitTorrent protocol"

    def __init__(self, torrent_path, download_dir=None, progress_callback=None):
        self.torrent_path = torrent_path
        self.download_dir = download_dir or os.path.dirname(torrent_path)
        self.progress_callback = progress_callback
        self.info = None
        self.info_bytes = None
        self.files = []
        self.total_size = 0
        self.downloaded = 0
        self.peers = []
        self.running = False
        self.cancelled = False
        self.piece_length = 0
        self.num_pieces = 0
        self.pieces = b''
        self.chunks = {}
        self.has = set()
        self._lock = threading.Lock()

    def _info_hash(self):
        return hashlib.sha1(self.info_bytes).digest()

    def parse_torrent(self):
        """Parse .torrent file."""
        with open(self.torrent_path, 'rb') as f:
            data = f.read()

        if not data or len(data) < 50:
            raise Exception("Файл слишком маленький для .torrent!")

        if data[0:1] != b'd':
            try:
                preview = data[:100].decode('utf-8', errors='replace')
            except Exception:
                preview = data[:100].hex()
            raise Exception(f"Файл НЕ является .torrent!\nНачинается с: {preview[:50]}")

        try:
            self.info, _ = bdecode(data)
        except ValueError as e:
            try:
                preview = data[:200].decode('utf-8', errors='replace')
            except Exception:
                preview = data[:200].hex()
            raise Exception(f"Не удалось распарсить .torrent!\nПервые 100 байт: {preview[:100]}\nОшибка: {e}")

        self.info_bytes = bencode(self.info)
        info_dict = self.info.get(b'info', self.info.get('info', {}))

        if isinstance(info_dict, bytes):
            info_dict, _ = bdecode(info_dict)

        self.piece_length = info_dict.get(b'piece length', info_dict.get(b'piece length', 0))
        self.pieces = info_dict.get(b'pieces', info_dict.get(b'pieces', b''))
        self.num_pieces = len(self.pieces) // 20

        if b'files' in info_dict or 'files' in info_dict:
            base_path = info_dict.get(b'name', info_dict.get(b'name', b'')).decode('utf-8', errors='replace')
            for file_info in info_dict.get(b'files', info_dict.get('files', [])):
                path_parts = [p.decode('utf-8', errors='replace') for p in file_info.get(b'path', file_info.get('path', [b'']))]
                rel = os.path.join(*path_parts)
                length = file_info.get(b'length', file_info.get('length', 0))
                self.files.append({'path': os.path.join(base_path, rel), 'length': length, 'relative_path': rel})
        else:
            filename = info_dict.get(b'name', info_dict.get(b'name', b'unknown')).decode('utf-8', errors='replace')
            length = info_dict.get(b'length', info_dict.get('length', 0))
            self.files.append({'path': filename, 'length': length, 'relative_path': filename})

        self.total_size = sum(f['length'] for f in self.files)
        return True

    def get_trackers(self):
        trackers = []
        if b'trackers' in self.info:
            for group in self.info[b'trackers']:
                if group and len(group) > 0:
                    trackers.append(group[0].decode('utf-8', errors='replace'))
        defaults = [
            'http://tracker.openbittorrent.com:80/announce',
            'udp://open.stealth.si:80/announce',
            'udp://tracker.openbittorrent.com:80/announce',
            'udp://tracker.opentrackr.org:1337',
            'udp://exodus.desync.com:6969/announce',
        ]
        if not trackers:
            trackers = defaults
        return trackers

    def _parse_peers_bytes(self, data):
        peers = []
        for i in range(0, len(data) - 5, 6):
            ip = '.'.join(str(b) for b in data[i:i+4])
            port = struct.unpack('>H', data[i+4:i+6])[0]
            peers.append((ip, port))
        return peers

    def _announce(self, tracker, compact=True):
        info_hash = self._info_hash()
        peers = []
        try:
            if tracker.startswith('udp://'):
                return self._udp_announce(tracker, info_hash)
            params_encoded = urllib.parse.urlencode({
                'info_hash': info_hash,
                'peer_id': 'GE000000000000000000',
                'port': '6881',
                'uploaded': '0',
                'downloaded': '0',
                'left': str(self.total_size),
                'compact': '1' if compact else '0',
                'event': 'started',
            }).encode()
            req = urllib.request.Request(tracker, data=params_encoded)
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
            if raw and raw[0:1] == b'<':
                return []
            if raw and raw[0:1] == b'd':
                try:
                    decoded = bdecode(raw)
                    if isinstance(decoded, dict):
                        pdata = decoded.get(b'peers', b'')
                        if pdata:
                            peers = self._parse_peers_bytes(pdata)
                except Exception:
                    pass
        except Exception as e:
            print(f"  WARN tracker {tracker}: {e}")
        return peers

    def _udp_announce(self, tracker_url, info_hash):
        try:
            from urllib.parse import urlparse
            parsed = urlparse(tracker_url)
            host = parsed.hostname or 'tracker.openbittorrent.com'
            port = parsed.port or 80
            if not host or not port:
                return []
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(10)
            import uuid
            tid = uuid.uuid4().bytes
            msg = struct.pack('>qIIIIII', 0x0000000000000047, 0x0002, tid)
            sock.sendto(msg, (host, port))
            resp = sock.recv(4096)
            if len(resp) < 16:
                sock.close()
                return []
            conn_id = resp[:8]
            msg = struct.pack('>qIIIIII', conn_id, 0x0005, tid, 0, 0, 50, 0)
            sock.sendto(msg, (host, port))
            resp = sock.recv(4096)
            sock.close()
            if len(resp) < 20:
                return []
            return self._parse_peers_bytes(resp[20:])
        except Exception as e:
            return []

    def get_peers(self):
        trackers = self.get_trackers()
        all_peers = set()
        for t in trackers[:8]:
            if self.cancelled:
                break
            for compact in (True, False):
                peers = self._announce(t, compact=compact)
                for p in peers:
                    all_peers.add(p)
                if peers:
                    break
        self.peers = list(all_peers)
        return self.peers

    def _connect_peer(self, peer, timeout=10):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((peer[0], peer[1]))
        except Exception:
            try:
                sock.close()
            except Exception:
                pass
            return None
        try:
            info_hash = self._info_hash()
            handshake = struct.pack('B', len(self.PROTOCOL)) + self.PROTOCOL
            handshake += struct.pack('B', 0) * 4
            handshake += struct.pack('B', len(b'GE000000000000000000'))
            handshake += b'GE000000000000000000'
            handshake += info_hash
            sock.sendall(handshake)
            resp = b''
            start = time.time()
            while len(resp) < 49 and (time.time() - start) < timeout:
                try:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    resp += chunk
                except socket.timeout:
                    time.sleep(0.1)
            if len(resp) < 49:
                sock.close()
                return None
            plen = struct.unpack('B', resp[0:1])[0]
            if plen != len(self.PROTOCOL) or resp[1:1+plen] != self.PROTOCOL:
                sock.close()
                return None
            if resp[45:49] != info_hash:
                sock.close()
                return None
            return sock
        except Exception:
            try:
                sock.close()
            except Exception:
                pass
            return None

    def _send_bitmessage(self, sock, msg_id, payload):
        length = struct.pack('>I', len(payload) + 1)
        sock.sendall(length + struct.pack('B', msg_id) + payload)

    def _recv_bitmessage(self, sock, timeout=60):
        data = b''
        start = time.time()
        while len(data) < 4 and (time.time() - start) < timeout:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    return None
                data += chunk
            except socket.timeout:
                time.sleep(0.1)
        if len(data) < 4:
            return None
        msg_len = struct.unpack('>I', data[:4])[0]
        if msg_len > 5 * 1024 * 1024:
            return None
        while len(data) < 4 + msg_len and (time.time() - start) < timeout:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                data += chunk
            except socket.timeout:
                time.sleep(0.1)
        if len(data) < 4 + msg_len:
            return None
        return data[4:]

    def _piece_hash(self, index):
        if index < 0 or index >= self.num_pieces:
            return None
        start = index * 20
        end = start + 20
        return hashlib.sha1(self.pieces[start:end]).digest()

    def download(self):
        if not self.files:
            self.parse_torrent()

        if len(self.files) == 1:
            folder_name = os.path.splitext(self.files[0]['path'])[0]
        else:
            folder_name = self.info.get(b'info', {}).get(b'name', b'untitled').decode('utf-8', errors='replace')
        self.download_dir = os.path.join(self.download_dir, folder_name)
        os.makedirs(self.download_dir, exist_ok=True)

        self.get_peers()
        if not self.peers:
            raise Exception("Не удалось найти пиры! Используйте qBittorrent.")

        import tempfile
        temp_dir = tempfile.mkdtemp(prefix="torrent_dl_")
        temp_file = os.path.join(temp_dir, "download.tmp")

        self.chunks = {}
        self.has = set()

        max_concurrent = min(10, len(self.peers))
        connected = []
        for peer in self.peers[:max_concurrent]:
            if self.cancelled:
                break
            sock = self._connect_peer(peer)
            if sock:
                connected.append(sock)

        if not connected:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise Exception("Не удалось подключиться к пирам!")

        piece_size = self.piece_length or self.total_size
        num_blocks = max(1, piece_size // (16 * 1024))

        for sock in connected:
            try:
                for i in range(self.num_pieces):
                    self._send_bitmessage(sock, 8, struct.pack('>III', i, 0, piece_size))
            except Exception:
                pass

        downloaded_bytes = 0
        last_progress = 0
        timeout_count = 0
        max_timeouts = 30

        while len(self.has) < self.num_pieces and not self.cancelled:
            readable = []
            for sock in connected:
                try:
                    readable.append(sock)
                except Exception:
                    pass
            if not readable:
                break
            try:
                ready, _, _ = select.select(readable, [], [], 1.0)
            except Exception:
                break
            if not ready:
                timeout_count += 1
                if timeout_count > max_timeouts and downloaded_bytes > 0:
                    break
                continue
            timeout_count = 0

            for sock in ready:
                try:
                    data = self._recv_bitmessage(sock, timeout=5)
                    if not data:
                        continue
                    msg_id = data[0]
                    payload = data[1:]

                    if msg_id == 7 and len(payload) >= 8:
                        piece_idx = struct.unpack('>I', payload[:4])[0]
                        begin = struct.unpack('>I', payload[4:8])[0]
                        block_data = payload[8:]
                        if piece_idx not in self.chunks:
                            self.chunks[piece_idx] = b''
                        self.chunks[piece_idx] += block_data

                        expected_size = min(piece_size, self.total_size - piece_idx * piece_size)
                        if len(self.chunks[piece_idx]) >= expected_size:
                            piece_data = self.chunks[piece_idx][:expected_size]
                            actual_hash = hashlib.sha1(piece_data).digest()
                            expected_hash = self._piece_hash(piece_idx)
                            if actual_hash == expected_hash:
                                self.has.add(piece_idx)
                                downloaded_bytes += min(piece_size, self.total_size - piece_idx * piece_size)
                                pct = int(downloaded_bytes * 100 / self.total_size)
                                if pct - last_progress >= 5:
                                    last_progress = pct
                                    if self.progress_callback:
                                        self.progress_callback(pct, f"Скачано {pct}%")
                            else:
                                if piece_idx in self.chunks:
                                    del self.chunks[piece_idx]
                except Exception as e:
                    continue

        for sock in connected:
            try:
                sock.close()
            except Exception:
                pass

        if not self.chunks:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise Exception("Не удалось скачать данные!")

        with open(temp_file, 'wb') as f:
            for piece_idx in sorted(self.chunks.keys()):
                f.write(self.chunks[piece_idx])

        if os.path.exists(temp_file):
            with open(temp_file, 'rb') as f:
                content = f.read()
            out_path = os.path.join(self.download_dir, os.path.basename(self.files[0]['relative_path']) if self.files else 'downloaded')
            os.makedirs(os.path.dirname(out_path) or self.download_dir, exist_ok=True)
            with open(out_path, 'wb') as f:
                f.write(content)
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            if self.progress_callback:
                self.progress_callback(100, "Скачано!")
        return True


