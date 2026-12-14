"""Render clean screenshots using an isolated offscreen Qt desktop and save."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPainter, QColor
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

from main import Controller
from storage import Session, Store


def capture():
    docs = Path(__file__).resolve().parents[1] / 'docs'
    with TemporaryDirectory() as root:
        config = Path(root) / 'screen.json'
        config.write_text('{"screens":[{"name":"Test","width":1280,"height":960,"dpr":1}]}')
        app = QApplication(['preview', '-platform', 'offscreen:configfile='+str(config)])
        now = 1_000_000
        with patch('storage.utc_ms', lambda: now), patch('storage.monotonic_ms', lambda: now):
            session = Session(Store(root))
            session.state['seed'] = 42
            c = Controller(app, session)
            c.timer.stop()
            c.hour = 18
            left, right = c.views

            def snap(name, elapsed=0):
                nonlocal now
                now += elapsed * 1000
                if elapsed > 3:
                    right.message('')
                c.pulse()
                QTest.qWait(25)
                # Offscreen Qt has no wallpaper or initialized desktop backing store.
                image = QImage(app.primaryScreen().size(), QImage.Format.Format_RGB32)
                image.fill(QColor('#19202b'))
                painter = QPainter(image)
                for win in c.desktop.windows:
                    painter.drawImage(win.position(), win.grabWindow())
                painter.end()
                assert image.save(str(docs / (name+'.png')))

            def click(view, *target):
                rect = next(r for r, a in view.hits if a[:len(target)] == target)
                QTest.mouseClick(view.window(), Qt.MouseButton.LeftButton, pos=rect.center())
                c.timer.stop()
                QTest.qWait(20)

            snap('return', 44)
            click(right, 'forge')
            snap('workshop')
            click(right, 'buy', 'forge')
            snap('normal', 38)
            snap('trophy', 22)
            click(right, 'hire')
            click(right, 'buy', 'hire', 'pip')
            click(right, 'menu')
            for width in (150, 140, 130, 120):
                click(right, 'set', 'width', width)
            click(right, 'back')
            snap('minimum', 21)
            click(right, 'menu')
            click(right, 'set', 'compact', True)
            snap('compact')
            click(left, 'set', 'compact', False)
            c.pulse()
            click(right, 'journal')
            snap('away', 10*60*60)
            session.close()


if __name__ == '__main__':
    capture()
