"""Pocket Tank, a two-sided idle ocean for Linux desktops."""
import argparse
import os
import signal
import sys

os.environ.setdefault('QT_QUICK_BACKEND', 'software')
os.environ['QSG_RENDER_LOOP'] = 'basic'

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QApplication

from desktop import Desktop
from session import Session, Running, data_home
import sprites
from strip import Strip


class Controller:
    def __init__(self, app, session, manual=False):
        self.session = session
        self.game, self.prefs = session.game, session.prefs
        app.setWindowIcon(QIcon(QPixmap.fromImage(sprites.icon())))
        self.desktop = Desktop(app, self.prefs, manual)
        self.strips = [Strip(self, win, i == 0) for i, win in enumerate(self.desktop.windows)]
        self.timer = QTimer()
        self.timer.timeout.connect(self.pulse)
        self.desktop.show()
        self.pulse()

    def pulse(self):
        previous = self.game.log[0] if self.game.log else None
        self.session.tick()
        if self.session.restore.exists():
            self.session.restore.unlink(missing_ok=True)
            self.desktop.show()
        delay = 80
        if not self.desktop.hidden:
            for view in self.strips:
                if not view.page or (self.game.log and previous is not self.game.log[0]):
                    view.update()
            if self.prefs['reduced']:
                delay = 500
        else:
            delay = 1000
        if self.timer.interval() != delay:
            self.timer.start(delay)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manual', action='store_true', help='Use two ordinary windows')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName('Pocket Tank')
    app.setQuitOnLastWindowClosed(False)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: app.quit())
    try:
        session = Session(data_home())
        try:
            controller = Controller(app, session, args.manual)
            code = app.exec()
            controller.timer.stop()
            return code
        finally:
            session.close()
    except Running as err:
        print(err)
        return 0
    except (OSError, RuntimeError) as err:
        print(f'Pocket Tank: {err}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
