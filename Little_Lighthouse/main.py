"""Little Lighthouse, a two-sided desktop idle game."""
import argparse
import os
import signal
import sys

os.environ.setdefault('QT_QUICK_BACKEND', 'software')
os.environ['QSG_RENDER_LOOP'] = 'basic'

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QApplication

from town import app_icon
from desktop import Desktop
from session import Session, Running, data_home
from strip import Strip


class Controller:
    def __init__(self, app, session, manual=False):
        self.session = session
        self.game, self.prefs = session.game, session.prefs
        app.setWindowIcon(QIcon(QPixmap.fromImage(app_icon())))
        self.desktop = Desktop(app, self.prefs, manual)
        self.strips = [Strip(self, win, i == 0) for i, win in enumerate(self.desktop.windows)]
        self.timer = QTimer()
        self.timer.timeout.connect(self.pulse)
        self.desktop.show()
        self.pulse()

    def pulse(self):
        before = self.game.time // 1000
        self.session.tick()
        if self.session.restore.exists():
            self.session.restore.unlink(missing_ok=True)
            self.desktop.show()
        if self.desktop.hidden:
            delay = 1000
        else:
            delay = 500 if self.prefs['reduced'] else 83
            for view in self.strips:
                if not view.page or self.game.time // 1000 != before:
                    view.update()
        if self.timer.interval() != delay:
            self.timer.start(delay)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manual', action='store_true', help='Use two movable windows')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName('Little Lighthouse')
    app.setDesktopFileName('little-lighthouse')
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
        print(f'Little Lighthouse: {err}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
