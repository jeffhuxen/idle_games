"""20 seconds of the turtle and sub sharing the bay. Requires ffmpeg."""
import os
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['QT_SCALE_FACTOR'] = '1'

from main import Controller, QApplication, Session
from PyQt6.QtGui import QPainter, QImage, QColor
from PyQt6.QtTest import QTest


def preview():
    app = QApplication([])
    with TemporaryDirectory() as tmp:
        now = 0
        folder = Path(tmp)
        session = Session(folder, lambda:now, lambda:now)
        c = Controller(app,session,True)
        for view in c.strips:
            view.hour = 12
            view.window().setHeight(960)
        for frame in range(200):
            now = 62000+frame*100
            c.pulse()
            c.timer.stop()
            QTest.qWait(18)
            out = QImage(392,960,QImage.Format.Format_RGB32)
            out.fill(QColor('#101523'))
            p = QPainter(out)
            for i,win in enumerate(c.desktop.windows):
                p.drawImage(i*212,0,win.grabWindow())
            p.end()
            assert out.save(str(folder/f'{frame:03d}.png'))
        session.close()
        run(['ffmpeg','-v','error','-y','-framerate','10','-i',str(folder/'%03d.png'),
             '-filter_complex','split[x][y];[x]palettegen[p];[y][p]paletteuse=dither=none',
             '-loop','0','docs/play.gif'],check=True)


if __name__ == '__main__':
    preview()
