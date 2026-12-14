"""Capture the real Qt surfaces, with a shortened desktop gap."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from main import Controller, QApplication, Session
from PyQt6.QtGui import QPainter, QImage, QColor
from PyQt6.QtTest import QTest


def capture(c,name,width=180,hour=11,height=992,gap=44):
    c.prefs.update(compact=width==80,width=width if width>=120 else 180)
    c.desktop.configure()
    for win,view in zip(c.desktop.windows,c.strips):
        win.setHeight(height)
        view.hour=hour
        view.update()
    QTest.qWait(60)
    img=QImage(2*width+gap,height,QImage.Format.Format_RGB32)
    img.fill(QColor('#101523'))
    p=QPainter(img)
    for i,win in enumerate(c.desktop.windows):
        im=win.grabWindow()
        assert not im.isNull()
        p.drawImage((width+gap)*i,0,im)
    p.end()
    assert img.save('docs/'+name+'.png')


if __name__ == '__main__':
    app=QApplication([])
    with TemporaryDirectory() as folder:
        s=Session(Path(folder),lambda:0,lambda:0)
        c=Controller(app,s,True)
        c.timer.stop()
        c.game.advance(21)
        capture(c,'day')
        capture(c,'desktop',gap=1080)
        capture(c,'minimum',120,22,740)
        capture(c,'compact',80,10,740)
        c.game.advance(240)
        for view,page in zip(c.strips,('Profile','Upgrades')):
            view.navigate(page)
        capture(c,'controls',160,12,790)
        for view,page in zip(c.strips,('Crew','Menu')):
            view.navigate(page)
        capture(c,'settings',120,12,740)
        for view in c.strips:
            view.navigate('')
        c.game.advance(964-c.game.time)
        capture(c,'launch',180,22,960)
        s.close()
