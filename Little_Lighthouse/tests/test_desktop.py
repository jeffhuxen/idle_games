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

    def test_settings_and_restore(self):
        d = self.d
        l,r = self.l,self.r
        self.assertEqual([w.width() for w in d.windows],[180,180])
        self.assertLess(d.windows[0].geometry().right(),d.windows[1].geometry().left())
        self.click(r,'Menu')
        self.click(r,'Log')
        self.click(r,'back')
        self.click(r,'reduced')
        self.assertTrue(self.c.prefs['reduced'])
        for _ in range(6):
            self.click(r,'smaller')
        self.assertEqual([w.width() for w in d.windows],[120,120])
        self.click(r,'compact')
        self.assertEqual([w.width() for w in d.windows],[64,64])
        self.click(l,'expand')
        self.assertEqual([w.width() for w in d.windows],[120,120])
        self.click(r,'Menu')
        self.click(r,'overlay')
        self.click(r,'pass')
        self.assertTrue(d.passthrough)
        for w in d.windows:
            self.assertTrue(w.flags() & Qt.WindowType.WindowTransparentForInput)
        self.s.restore.touch()
        self.advance(1000)
        self.assertFalse(d.passthrough)
        self.click(r,'Menu')
        self.click(r,'hide')
        self.assertTrue(all(not w.isVisible() for w in d.windows))
        self.advance(80000)
        self.assertEqual(self.c.game.time,81000)
        d.show()
        self.assertTrue(all(w.isVisible() for w in d.windows))

    def test_sales_and_menus(self):
        l,r = self.l,self.r
        self.click(l,'Fish book')
        self.click(r,'Upgrades')
        self.assertNotIn('buy0',r.hits)
        self.advance(16000)
        self.click(r,'buy0')
        self.assertEqual(self.s.game.coins,0)
        self.assertEqual(self.s.game.levels[0],1)
        self.click(r,'back')
        self.click(l,'back')
        self.click(l,'Fleet')
        self.click(r,'Log')
        self.advance(80000)
        self.assertEqual((l.page,r.page),('Fleet','Log'))
        self.assertEqual(self.s.game.fleet,2)
        self.click(r,'back')
        self.click(r,'Menu')
        self.click(r,'Log')
        self.click(r,'back')
        self.assertEqual(r.page,'Menu')

    def test_scroll(self):
        l,r = self.l,self.r
        QTest.mousePress(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,420))
        QTest.mouseMove(l.window(),QPoint(80,240))
        QTest.mouseRelease(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,240))
        QTest.qWait(40)
        self.assertEqual((l.scroll,r.scroll),(180,0))
        self.click(l,'Fish book')
        self.assertEqual(l.scroll,0)
        l.scroll_by(500)
        self.click(l,'back')
        self.assertEqual(l.scroll,180)
        self.click(l,'surface')
        self.assertEqual(l.scroll,0)

    def test_seam_and_whale(self):
        from ocean import boat_position
        self.advance(12000)
        self.assertLess(boat_position(self.s.game,0,340)[0],100)
        self.advance(1000)
        self.assertEqual(boat_position(self.s.game,0,340)[0],100)
        self.advance(3000)
        self.assertGreater(boat_position(self.s.game,0,340)[0],100)
        self.advance(70000)
        self.assertTrue(self.s.game.whale)
        self.advance(10000)
        self.assertEqual(self.s.game.last_whale,96000)
        self.assertFalse(self.s.game.whale)
