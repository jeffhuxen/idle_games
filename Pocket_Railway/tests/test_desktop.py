import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from main import Controller, QApplication, Session
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtQml import QQmlEngine, QQmlComponent
from PyQt6.QtTest import QTest
from landscape import train_pose


class DesktopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.folder = TemporaryDirectory()
        cls.ms = 0
        cls.session = Session(Path(cls.folder.name),lambda:cls.ms,lambda:cls.ms)
        cls.c = Controller(cls.app,cls.session,True)
        cls.c.timer.stop()
        cls.left,cls.right = cls.c.strips
        QTest.qWait(50)

    @classmethod
    def tearDownClass(cls):
        cls.c.desktop.hide()
        cls.session.close()
        cls.folder.cleanup()

    def click(self,view,key):
        QTest.qWait(40)
        self.assertIn(key,view.hits)
        point = view.hits[key].center()
        self.assertEqual(view.at(point),key)
        QTest.mouseClick(view.window(), Qt.MouseButton.LeftButton, pos=point)
        QTest.qWait(40)

    def test_dock_qml(self):
        engine = QQmlEngine()
        component = QQmlComponent(engine,QUrl.fromLocalFile(str(Path('Dock.qml').absolute())))
        if 'is not installed' in component.errorString():
            self.skipTest('KDE layer shell unavailable')
        for mine in (True,False):
            win = component.createWithInitialProperties(dict(mine=mine))
            self.assertTrue(win,component.errorString())
            self.assertEqual(win.property('mine'),mine)
            self.assertTrue(win.flags() & Qt.WindowType.WindowDoesNotAcceptFocus)

    def test_window_flow(self):
        d = self.c.desktop
        g = self.c.game
        self.assertEqual([win.width() for win in d.windows],[160,160])
        self.assertLess(d.windows[0].geometry().right(),d.windows[1].geometry().left())
        for ms, expected in ((0,(80,False,0)), (5000,(80,False,12)), (9000,(160,False,12)),
                             (13000,(240,False,12)), (18000,(240,True,0)), (22000,(160,True,0))):
            type(self).ms = ms
            self.c.pulse()
            self.c.timer.stop()
            self.assertEqual(train_pose(g),expected)
        self.assertEqual(g.coins,48)
        l,r = self.left,self.right
        l.scroll_by(100)
        self.assertEqual((l.scroll,r.scroll),(100,0))
        self.click(l,'surface')
        self.assertEqual(l.scroll,0)
        self.click(l,'Upgrades')
        self.click(l,'buy0')
        self.assertEqual((g.coins,g.levels),(8,[2,1,1]))
        self.click(l,'back')
        self.click(r,'Log')
        self.assertEqual(r.page,'Log')
        self.click(r,'back')
        self.click(r,'Menu')
        self.click(r,'reduced')
        self.assertTrue(self.c.prefs['reduced'])
        for _ in range(4):
            self.click(r,'smaller')
        self.assertEqual([win.width() for win in d.windows],[120,120])
        for _ in range(6):
            self.click(r,'larger')
        self.assertEqual([win.width() for win in d.windows],[180,180])
        self.click(r,'compact')
        self.assertEqual([win.width() for win in d.windows],[64,64])
        self.click(l,'expand')
        self.assertEqual([win.width() for win in d.windows],[180,180])
        self.click(r,'Menu')
        self.click(r,'overlay')
        self.click(r,'pass')
        self.assertTrue(d.passthrough)
        for win in d.windows:
            self.assertTrue(win.flags() & Qt.WindowType.WindowTransparentForInput)
        self.session.restore_request.touch()
        self.c.pulse()
        self.c.timer.stop()
        self.assertFalse(d.passthrough)
        self.click(r,'Menu')
        self.click(r,'hide')
        self.assertTrue(all(not win.isVisible() for win in d.windows))
        type(self).ms += 80000
        self.c.pulse()
        self.c.timer.stop()
        self.assertEqual(g.elapsed,102000)
        self.assertGreater(g.coins,8)
        d.show()
        self.assertTrue(all(win.isVisible() for win in d.windows))
