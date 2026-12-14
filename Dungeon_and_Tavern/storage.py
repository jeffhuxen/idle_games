"""Single-writer checkpointing and elapsed time accounting. No Qt dependency."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

import balance
import game

VERSION = 1


class SaveError(Exception):
    pass


def data_dir():
    base = os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share'
    return Path(base) / 'dungeon-and-tavern'


def utc_ms():
    return time.time_ns() // 1_000_000


def monotonic_ms():
    # On Linux this monotonic clock also counts time spent suspended.
    if hasattr(time, 'CLOCK_BOOTTIME'):
        return time.clock_gettime_ns(time.CLOCK_BOOTTIME) // 1_000_000
    return time.monotonic_ns() // 1_000_000


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


class Store:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.lock = (self.root / 'game.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.close()
            raise SaveError('Dungeon & Tavern is already running. Check the system tray.') from None
        self.path = self.root / 'game.json'
        self.backup = self.root / 'game.bak'
        self.good = None
        self.recovered = False

    def close(self):
        self.lock.close()

    def load(self):
        for path in (self.path, self.backup):
            if not path.exists():
                continue
            try:
                raw = path.read_bytes()
                data = json.loads(raw)
                if not isinstance(data, dict):
                    continue
                if data.get('version', 0) > VERSION:
                    raise SaveError('This save requires a newer Dungeon & Tavern.')
                digest = data.pop('sha256')
                if data['version'] != VERSION or hashlib.sha256(encode(data)).hexdigest() != digest:
                    continue
                state, stamp = data['state'], int(data['utc_ms'])
                self.good = raw
                self.recovered = path == self.backup
                return state, stamp
            except (ValueError, TypeError, KeyError):
                continue
        if self.path.exists() or self.backup.exists():
            raise SaveError(f'Cannot read either save in {self.root}. Both files were preserved.')
        return game.new_game(), None

    def _replace(self, path, payload):
        with tempfile.NamedTemporaryFile(dir=self.root, delete=False) as temp:
            try:
                temp.write(payload)
                temp.flush()
                os.fsync(temp.fileno())
                temp.close()
                os.replace(temp.name, path)
            finally:
                Path(temp.name).unlink(missing_ok=True)

    def save(self, state, stamp):
        if self.lock.closed:
            raise SaveError('Save is closed')
        data = dict(version=VERSION, utc_ms=stamp, state=state)
        data['sha256'] = hashlib.sha256(encode(data)).hexdigest()
        payload = encode(data)
        self._replace(self.backup, self.good or payload)
        self._replace(self.path, payload)
        self.good = payload


class Session:
    """The only caller of advance for both windows, even when hidden."""
    def __init__(self, store):
        self.store = store
        self.state, checkpoint = store.load()
        self.mono = monotonic_ms()
        self.wall = utc_ms()
        if checkpoint is not None:
            game.advance_away(self.state, max(0, self.wall - checkpoint))
        self.save()

    def save(self):
        self.store.save(self.state, self.wall)
        self.saved = self.mono

    def tick(self):
        now, wall = monotonic_ms(), utc_ms()
        elapsed = max(0, now - self.mono)
        if not hasattr(time, 'CLOCK_BOOTTIME') and wall - self.wall > elapsed + 2000:
            elapsed = wall - self.wall
        self.mono, self.wall = now, wall
        if elapsed >= balance.AWAY_SUMMARY_MS:
            game.advance_away(self.state, elapsed)
            self.save()
        elif game.advance(self.state, elapsed) or now - self.saved >= 30_000:
            self.save()

    def command(self, cmd, quote=None):
        self.tick()
        if quote is not None and not any(
                row['cmd'] == cmd and (row['gold'], row['ore']) == quote
                for row in game.offers(self.state)):
            return 'Order changed'
        error = game.apply_command(self.state, cmd)
        if not error:
            self.save()
        return error

    def close(self):
        try:
            self.tick()
            self.save()
        finally:
            self.store.close()
