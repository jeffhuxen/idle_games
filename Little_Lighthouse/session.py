"""Single writer, atomic local checkpoints, and elapsed time including suspend."""
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import time

from game import Game

DEFAULTS = dict(width=180, compact=False, overlay=False, reduced=False, monitor='')
WEEK = 7 * 86400


def data_home():
    return Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share') / 'little-lighthouse'


def boot_ms():
    return time.clock_gettime_ns(time.CLOCK_BOOTTIME) // 1_000_000


def utc_ms():
    return time.time_ns() // 1_000_000


def encode(data):
    return json.dumps(data, separators=(',', ':'), allow_nan=False).encode()


def replace(path, content):
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('wb') as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class Running(RuntimeError):
    pass


class Session:
    def __init__(self, folder, boot=boot_ms, utc=utc_ms):
        self.boot, self.utc = boot, utc
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder/'game.json'
        self.backup = folder/'game.bak'
        self.restore = folder/'show'
        self.lock = (folder/'game.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            self.restore.touch()
            raise Running('Already running. Requested both windows to reopen.') from None

        self.last = self.boot()
        self.good = None
        self.summary = ''
        self.return_time = self.earnings = 0
        try:
            self.read()
            self.save()
        except Exception:
            self.lock.close()
            raise

    def read(self):
        for path in (self.path, self.backup):
            if not path.exists():
                continue
            raw = path.read_bytes()
            try:
                data = json.loads(raw)
                if data.pop('digest') != sha256(encode(data)).hexdigest():
                    continue
                if data['version'] != 1:
                    raise RuntimeError(f'Unsupported version in {path}')
                prefs = DEFAULTS | data['settings']
                if (type(data['utc']) is not int or prefs['width'] not in range(120,181,10)
                        or any(type(prefs[k]) is not type(v) for k,v in DEFAULTS.items())):
                    continue
                game = Game.from_dict(data['game'])
            except (ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError):
                continue
            self.game, self.prefs, self.good = game, prefs, raw
            self.advance(max(0, self.utc() - data['utc']))
            if path == self.backup:
                game.note('Recovered the previous checkpoint.')
            return
        if self.path.exists() or self.backup.exists():
            raise RuntimeError(f'Unreadable saves preserved in {self.path.parent}')
        self.game, self.prefs = Game(), DEFAULTS.copy()

    def advance(self, ms):
        if ms <= 0:
            return
        g = self.game
        coins, trips, found = g.coins, g.trips, g.found
        g.advance(min(ms, WEEK*1000))
        if ms >= 60000:
            away = '7 days (limit)' if ms > WEEK*1000 else f'{ms//60000:,} min'
            self.return_time, self.earnings = g.time, g.coins-coins
            self.summary = (f'Away for {away}. {g.trips-trips:,} landings, '
                            f'{g.coins-coins:,} coins and {g.found-found} new species.')
            g.note(self.summary)

    def tick(self):
        now = self.boot()
        self.advance(max(0, now - self.last))
        self.last = now
        if now-self.last_save >= 30000:
            self.save()

    def save(self):
        data = dict(version=1, utc=self.utc(), game=self.game.to_dict(),
                    settings=self.prefs)
        data['digest'] = sha256(encode(data)).hexdigest()
        raw = encode(data)
        if self.good:
            replace(self.backup, self.good)
        replace(self.path, raw)
        self.good = raw
        self.last_save = self.last

    def close(self):
        try:
            self.tick()
            self.save()
        finally:
            self.lock.close()
