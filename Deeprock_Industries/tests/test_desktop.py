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
            win = component.createWithInitialProperties(dict(mine=left))
            self.assertTrue(win,component.errorString())
            self.assertEqual(win.property('mine'),left)
            self.assertTrue(win.flags() & Qt.WindowType.WindowDoesNotAcceptFocus)

    def test_production_and_profiles(self):
        g = self.c.game
        l,r = self.l,self.r
        self.advance(19500)
        self.click(r,'Upgrades')
        self.click(r,('buy',0))
        self.assertEqual((g.cash,g.upgrades[0].level),(6,2))
        self.click(r,'back')
        self.click(l,('person',0))
        self.assertEqual(l.page,'Profile')
        self.click(l,('focus','Drill'))
        self.assertEqual(g.workers[0].focus,'Drill')
        self.click(l,('friend',1))
        self.assertEqual(l.person,1)
        self.click(l,'back')
        self.click(l,'Crew')
        self.click(l,('person',2))
        self.click(l,'back')
        self.assertEqual(l.page,'Crew')
        self.click(l,'back')
        self.click(l,'Log')
        self.click(l,'Report')
        self.click(r,'Report')
        self.assertEqual(l.page,r.page)
        self.click(l,'back')
        self.assertEqual(l.page,'Log')
        self.advance(8*3600_000)
        self.assertGreater(g.launches,0)
        self.click(l,'back')
        self.click(r,'back')
        self.assertGreater(l.camera,0)
        self.assertGreater(r.camera,0)

    def test_drag_and_camera(self):
        l,r = self.l,self.r
        self.advance(1000_000)
        self.assertEqual(l.camera,l.extent)
        self.assertEqual(r.camera,r.extent)
        self.click(l,'jump')
        self.assertEqual(l.camera,0)
        QTest.mousePress(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,420))
        QTest.mouseMove(l.window(),QPoint(80,240))
        QTest.mouseRelease(l.window(),Qt.MouseButton.LeftButton,pos=QPoint(80,240))
        self.assertAlmostEqual(l.camera,90)
        self.assertEqual(r.camera,r.extent)
        self.click(r,'jump')
        self.assertEqual(r.camera,0)
        r.scroll_by(-200)
        self.assertEqual(r.camera,100)
        self.assertAlmostEqual(l.camera,90)
        self.click(l,'jump')
        self.click(l,'jump')
        self.assertEqual(l.camera,l.extent)

    def test_fast_scroll_both_directions(self):
        self.advance(8*3600_000)
        for view in (self.l,self.r):
            rect = view.hits['seek']
            QTest.mousePress(view.window(),Qt.MouseButton.LeftButton,pos=rect.center())
            self.assertAlmostEqual(view.camera/view.extent,0.5,places=2)
            end = rect.topLeft() if view.left else rect.bottomLeft()
            QTest.mouseMove(view.window(),end)
            QTest.mouseRelease(view.window(),Qt.MouseButton.LeftButton,pos=end)
            self.assertEqual(view.camera,0)
            self.assertFalse(view.follow)
            self.click(view,'jump')
            self.assertTrue(view.follow)

    def test_settings_and_restore(self):
        d = self.d
        l,r = self.l,self.r
        self.assertEqual([w.width() for w in d.windows],[180,180])
        self.assertLess(d.windows[0].geometry().right(),d.windows[1].geometry().left())
        self.click(r,'Menu')
        self.click(r,'Guide')
        self.click(r,'back')
        self.click(r,'reduced')
        self.assertTrue(self.c.prefs['reduced'])
        for _ in range(6):
            self.click(r,'smaller')
        self.assertEqual([w.width() for w in d.windows],[120,120])
        self.click(r,'compact')
        self.assertEqual([w.width() for w in d.windows],[80,80])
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
        self.assertEqual(self.c.game.time,81)
        d.show()
        self.assertTrue(all(w.isVisible() for w in d.windows))
