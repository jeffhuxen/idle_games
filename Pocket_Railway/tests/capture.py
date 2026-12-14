"""Capture the two actual Qt windows offscreen without touching a user's save."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from main import Controller, QApplication, Session
from PyQt6.QtGui import QPainter, QImage, QColor
from PyQt6.QtTest import QTest

def capture(c,name,width=160,hour=11,height=940,gap=80):
    c.prefs.update(compact=width==64,width=width if width>=120 else 160)
    c.desktop.configure()
    for win,view in zip(c.desktop.windows,c.strips):
        win.setHeight(height)
        view.hour=hour
        view.update()
    QTest.qWait(50)
    img=QImage(2*width+gap,height,QImage.Format.Format_RGB32)
    img.fill(QColor('#192537'))
    p=QPainter(img)
    for i,win in enumerate(c.desktop.windows):
        im=win.grabWindow()
        assert not im.isNull()
        p.drawImage((width+gap)*i,0,im)
    p.end()
    img.save('docs/'+name+'.png')


if __name__ == '__main__':
    app=QApplication([])
    with TemporaryDirectory() as folder:
        s=Session(Path(folder),lambda:0,lambda:0)
        c=Controller(app,s,True)
        c.timer.stop()
        c.game.advance(7850)
        capture(c,'crossing',gap=960)
        capture(c,'minimum',120,19,740)
        capture(c,'compact',64,1,740)
        c.game.advance(48000)
        capture(c,'railway',160,10)
        capture(c,'night',180,22,1080)
        for view,page in zip(c.strips,('Upgrades','Menu')):
            view.navigate(page)
        capture(c,'controls',120,12,740)
        c.game.advance(16*26000-55850+12600)
        c.strips[0].navigate('Log')
        c.strips[1].navigate('')
        capture(c,'gold',160,10)
        s.close()
