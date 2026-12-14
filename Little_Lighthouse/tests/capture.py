"""Capture the real Qt surfaces, with a shortened desktop gap."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_SCALE_FACTOR"] = "1"
from main import Controller, QApplication, Session
from PyQt6.QtGui import QPainter, QImage, QColor
from PyQt6.QtTest import QTest


def capture(c,name,width=180,hour=11,height=992,gap=44):
    c.prefs.update(compact=width==64,width=width if width>=120 else 180)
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
        capture(c,'start')
        c.game.advance(128000)
        capture(c,'minimum',120,22,740)
        capture(c,'compact',64,10,918)
        c.game.advance(1800000)
        capture(c,'day')
        capture(c,'desktop',gap=1080)
        capture(c,'night',180,22,1080)
        c.game.advance(35000)
        capture(c,'whale',180,22,960)
        for view,page in zip(c.strips,('Fleet','Upgrades')):
            view.navigate(page)
        capture(c,'controls',160,12,790)
        for view,page in zip(c.strips,('Fish book','Menu')):
            view.navigate(page)
        capture(c,'settings',120,12,740)
        for view in c.strips:
            view.navigate('')
        c.game.advance(16000000)
        capture(c,'dusk',180,18,960)
        s.close()
