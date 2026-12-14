"""Drive both Qt windows with pointer events using a virtual clock."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from main import Controller, QApplication, Session
from PyQt6.QtCore import QUrl, Qt, QPoint
from PyQt6.QtQml import QQmlEngine, QQmlComponent
from PyQt6.QtTest import QTest


class DesktopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.folder = TemporaryDirectory()
        self.ms = 0
        self.s = Session(Path(self.folder.name),lambda:self.ms,lambda:self.ms)
        self.c = Controller(self.app,self.s,True)
        self.c.timer.stop()
        self.l,self.r = self.c.strips
        self.d = self.c.desktop
        for win in self.d.windows:
            win.setHeight(800)
        QTest.qWait(35)

    def tearDown(self):
        self.d.hide()
        self.s.close()
        self.folder.cleanup()

    def advance(self,ms):
        self.ms += ms
        self.c.pulse()
        self.c.timer.stop()
        QTest.qWait(35)

    def click(self,view,key):
        self.assertIn(key,view.hits)
        point = view.hits[key].center()
        self.assertEqual(view.at(point),key)
        QTest.mouseClick(view.window(),Qt.MouseButton.LeftButton,pos=point)
        QTest.qWait(35)

    def test_dock_qml(self):
        engine = QQmlEngine()
        component = QQmlComponent(engine,QUrl.fromLocalFile(str(Path('Dock.qml').absolute())))
        if 'is not installed' in component.errorString():
            self.skipTest('KDE layer shell unavailable')
        for left in (True,False):
            win = component.createWithInitialProperties(dict(west=left))
            self.assertTrue(win,component.errorString())
            self.assertEqual(win.property('west'),left)
            self.assertTrue(win.flags() & Qt.WindowType.WindowDoesNotAcceptFocus)

    def test_crossing_and_controls(self):
        g = self.c.game
        l,r = self.l,self.r
        self.click(r,'pearl0')
        self.assertEqual(g.coins,24)
        self.advance(7000)
        self.assertEqual(g.routes[0].position(0),160)
        self.advance(5000)
        self.assertEqual(g.coins,48)
        self.click(l,'Upgrades')
        self.click(l,'buy0')
        self.assertEqual((g.coins,g.levels),(24,[2,1,1]))
        self.click(l,'back')
        for view,key in ((l,'Fleet'),(r,'Guide'),(r,'Log')):
            self.click(view,key)
            self.assertEqual(view.page,key)
            self.click(view,'back')
        self.advance(28800000)
        self.assertEqual(g.found,16)
        for view in (l,r):
            self.assertFalse(view.window().grabWindow().isNull())

    def test_dive(self):
        l,r = self.l,self.r
        QTest.mousePress(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,420))
        QTest.mouseMove(l.window(),QPoint(80,240))
        QTest.mouseRelease(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,240))
        self.assertEqual((l.scroll,r.scroll),(180,180))
        l.scroll_by(3000)
        self.advance(0)
        self.click(l,'chest')
        self.click(r,'chest')
        self.assertEqual(self.c.game.coins,144)
        self.click(r,'surface')
        self.assertEqual((l.scroll,r.scroll),(0,0))

    def test_settings_and_restore(self):
        d = self.d
        l,r = self.l,self.r
        self.assertEqual([w.width() for w in d.windows],[180,180])
        self.assertLess(d.windows[0].geometry().right(),d.windows[1].geometry().left())
        self.click(l,'Menu')
        self.click(r,'Guide')
        self.click(r,'back')
        self.click(l,'reduced')
        self.assertTrue(self.c.prefs['reduced'])
        for _ in range(6):
            self.click(l,'smaller')
        self.assertEqual([w.width() for w in d.windows],[120,120])
        self.click(l,'compact')
        self.assertEqual([w.width() for w in d.windows],[80,80])
        self.click(l,'expand')
        self.assertEqual([w.width() for w in d.windows],[120,120])
        self.click(l,'Menu')
        self.click(l,'overlay')
        self.click(l,'pass')
        self.assertTrue(d.passthrough)
        for w in d.windows:
            self.assertTrue(w.flags() & Qt.WindowType.WindowTransparentForInput)
        self.s.restore.touch()
        self.advance(1000)
        self.assertFalse(d.passthrough)
        self.click(l,'Menu')
        self.click(l,'hide')
        self.assertTrue(all(not w.isVisible() for w in d.windows))
        self.advance(80000)
        self.assertEqual(self.c.game.elapsed,81000)
        d.show()
        self.assertTrue(all(w.isVisible() for w in d.windows))
