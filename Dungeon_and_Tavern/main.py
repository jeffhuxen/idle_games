"""Dungeon & Tavern desktop entry point."""
import argparse
import os
import sys
import signal

# Keep both tiny surfaces on the GUI thread, with no dedicated GPU render loops.
os.environ.setdefault('QT_QUICK_BACKEND', 'software')
os.environ['QSG_RENDER_LOOP'] = 'basic'

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QApplication

from desktop import Desktop
from storage import Session, Store, SaveError, data_dir
from view import Strip
import sprites


class Controller:
    hour = None
    frame = 0

    def __init__(self, app, session, manual=False):
        self.session = session
        icon = QIcon(QPixmap.fromImage(sprites.icon('lantern').scaled(48, 48)))
        app.setWindowIcon(icon)
        self.desktop = Desktop(app, session.state['preferences'], icon, manual)
        self.views = [Strip(win, i == 0, self) for i, win in enumerate(self.desktop.windows)]
        self.timer = QTimer()
        self.timer.timeout.connect(self.pulse)
        self.desktop.changed.connect(self.refresh)
        self.desktop.restore()
        if session.store.recovered:
            self.views[1].message('Backup restored')

    def refresh(self):
        reduced = self.session.state['preferences'].get('reduced')
        if reduced:
            self.frame = 0
        self.timer.start(1000 if self.desktop.hidden else 250 if reduced else 125)
        self.redraw()

    def redraw(self):
        if not self.desktop.hidden:
            for view in self.views:
                view.update()

    def pulse(self):
        previous = self.session.state['journal'][0]
        phase = self.session.state['phase']
        self.session.tick()
        if self.desktop.hidden:
            return
        if not self.session.state['preferences'].get('reduced'):
            self.frame = (self.frame+1)%8
        # Pages only need repainting when the underlying choices or events change.
        changed = previous is not self.session.state['journal'][0] or phase != self.session.state['phase']
        for view in self.views:
            if changed or not view.page or view.width() == 64:
                view.update()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manual', action='store_true', help='Use ordinary windows even on KDE')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName('Dungeon & Tavern')
    app.setQuitOnLastWindowClosed(False)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: app.quit())
    try:
        session = Session(Store(data_dir()))
        try:
            controller = Controller(app, session, args.manual)
            result = app.exec()
            controller.timer.stop()
            return result
        finally:
            session.close()
    except (SaveError, OSError, RuntimeError) as e:
        print(f'Dungeon & Tavern: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
