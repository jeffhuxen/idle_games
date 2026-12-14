"""Capture the two actual Qt windows offscreen without touching a user's save."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_SCALE_FACTOR"] = "1"
from main import Controller, QApplication, Session
from PyQt6.QtGui import QPainter, QImage, QColor
from PyQt6.QtTest import QTest

def capture(c,name,width=160,hour=11,height=940,gap=80):
    c.prefs.update(compact=width==80,width=width if width>=120 else 160)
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
        capture(c,'harbors',180,11,1000)
        c.game.advance(7000)
        capture(c,'crossing',gap=840)
        capture(c,'minimum',120,19,680)
        c.game.advance(67000)
        capture(c,'turtle',160,11,940)
        capture(c,'compact',80,11,880)
        c.game.advance(275000)
        capture(c,'night',180,22,1080)
        for win in c.desktop.windows:
            win.setHeight(740)
        QTest.qWait(50)
        c.strips[0].scroll_by(1200)
        capture(c,'deep',180,12,740)
        for view,page in zip(c.strips,('Upgrades','Guide')):
            view.navigate(page)
        capture(c,'controls',160,12,740)
        for view,page in zip(c.strips,('Menu','Fleet')):
            view.navigate(page)
        capture(c,'menu',120,12,740)
        for view in c.strips:
            view.navigate('')
            view.scroll = 0
        c.game.advance(28800000)
        capture(c,'full',180,18,1306)
        s.close()
