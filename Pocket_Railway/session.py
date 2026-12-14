"""Local checkpoints, one writer and one suspend-aware clock for both windows."""
import fcntl
import json
import os
from pathlib import Path
import time

from game import Railway, WEEK

DEFAULTS = dict(width=160, compact=False, overlay=False, reduced=False, monitor='')


def data_home():
    return Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share') / 'pocket-railway'


def boot_ms():
    return time.clock_gettime_ns(time.CLOCK_BOOTTIME) // 1000000


def utc_ms():
    return time.time_ns() // 1000000


class Session:
    def __init__(self, folder, boot=boot_ms, utc=utc_ms):
        self.boot, self.utc = boot, utc
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder/'railway.json'
        self.backup = folder/'railway.bak'
        self.restore_request = folder/'show'
        self.lock = (folder/'railway.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            self.restore_request.touch()
            raise RuntimeError('Railway already running. Requested both windows to reopen.') from None
        self.last = self.boot()
        self.last_save = self.last
        self.summary = ''
        self.good = None
        self.recovered = False
        try:
            checkpoint = self.read()
            if checkpoint is not None:
                self.advance(max(0, self.utc() - checkpoint))
            if self.recovered:
                self.game.note("Restored the backup save.")
            self.save()
        except Exception:
            self.lock.close()
            raise

    def read(self):
        for path in (self.path, self.backup):
            if not path.exists():
                continue
            try:
                raw = path.read_bytes()
                data = json.loads(raw)
                if data['version'] != 1:
                    raise RuntimeError(f'Unsupported save version in {path}')
                game = Railway(**data['game'])
                game.validate()
                prefs = DEFAULTS | data['preferences']
                if type(data['utc']) is not int or prefs['width'] not in range(120, 181):
                    raise ValueError
                if any(type(prefs[k]) is not type(v) for k, v in DEFAULTS.items()):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                continue
            self.game, self.prefs, self.good = game, prefs, raw
            if path == self.backup:
                self.recovered = True
            return data['utc']
        if self.path.exists() or self.backup.exists():
            raise RuntimeError(f'No readable checkpoint. Preserved saves in {self.path.parent}')
        self.game, self.prefs = Railway(), DEFAULTS.copy()
        self.game.note('The Ironpeak line is open. Trains run automatically.')
        return None

    def advance(self, delta):
        g = self.game
        coins, trips = g.coins, g.trips
        g.advance(min(WEEK, delta))
        if delta >= 60000:
            count = g.trips - trips
            self.summary = f'{count:,} trips  +{g.coins-coins:,} coins'
            gap = '7 days (limit)' if delta > WEEK else f'{delta//60000:,} min'
            g.note(f'Away for {gap}. {self.summary}.')

    def tick(self):
        now = self.boot()
        phase = self.game.phase
        delta, self.last = max(0, now-self.last), now
        self.advance(delta)
        if phase != self.game.phase or delta >= 5000 or now - self.last_save >= 30000:
            self.save()

    @staticmethod
    def replace(path, raw):
        tmp = path.with_suffix('.tmp')
        with tmp.open('wb') as file:
            file.write(raw)
            file.flush()
            os.fsync(file)
        os.replace(tmp, path)

    def save(self):
        raw = json.dumps(dict(version=1, utc=self.utc(), game=self.game.as_dict(),
                              preferences=self.prefs), separators=(',', ':')).encode()
        if self.good is not None:
            self.replace(self.backup, self.good)
        self.replace(self.path, raw)
        self.good = raw
        self.last_save = self.last

    def close(self):
        try:
            self.tick()
            self.save()
        finally:
            self.lock.close()
