"""Drive the real Qt Quick windows with mouse events and a controllable clock."""
import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['QT_QUICK_BACKEND'] = 'software'

import tempfile
import unittest
from unittest.mock import patch

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest
from main import Controller
from storage import Session, Store
import game

app = QApplication.instance() or QApplication([])
app.setQuitOnLastWindowClosed(False)


class Play(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.now = 1_000_000
        for clock in ('utc_ms', 'monotonic_ms'):
            mock = patch('storage.'+clock, lambda: self.now)
            mock.start()
            self.addCleanup(mock.stop)
        self.session = Session(Store(temp.name))
        self.addCleanup(self.session.close)
        self.s = self.session.state
        self.c = Controller(app, self.session, manual=True)
        self.c.timer.stop()
        self.l, self.r = self.c.views
        self.render()

    def render(self):
        self.c.redraw()
        QTest.qWait(15)
        for w in self.c.desktop.windows:
            self.assertFalse(w.grabWindow().isNull())

    def tearDown(self):
        self.c.timer.stop()
        for win in self.c.desktop.windows:
            win.hide()
            win.deleteLater()
        QTest.qWait(5)

    def jump(self, seconds):
        self.now += seconds*1000
        self.c.pulse()
        self.render()

    def click(self, view, *target):
        match = next((rect for rect, action in view.hits if action[:len(target)] == target), None)
        self.assertIsNotNone(match, (target, view.hits))
        QTest.mouseClick(view.window(), Qt.MouseButton.LeftButton, pos=match.center())
        self.render()

    def test_forge_boss_and_return(self):
        self.jump(44)
        self.click(self.r, 'forge')
        self.assertEqual(self.r.page, ('forge',))
        self.click(self.r, 'buy','forge','steve')
        self.assertEqual(self.s['gear'][0], 1)
        self.jump(39)
        self.assertEqual(self.s['floor'], 5)
        self.click(self.l, 'hero','steve')
        self.assertEqual(self.l.page, ('hero','steve'))
        self.jump(5)
        self.assertEqual(self.s['pack']['trophies'], ['Crooked crown'])
        self.jump(16)
        self.assertEqual(self.s['trophies'], {'Crooked crown':1})
        self.click(self.r, 'trophy', 'Crooked crown')
        self.assertEqual(self.r.page, ('trophy', 'Crooked crown'))
        self.click(self.r, 'back')
        self.click(self.r, 'hire')
        self.click(self.r, 'buy','hire','pip')
        self.assertEqual(game.active(self.s), ['steve','pip'])
        self.click(self.l, 'back')
        self.assertFalse(self.l.page)

    def test_menu_compact_and_scroll(self):
        self.jump(36000)
        self.assertEqual(self.s['floor'], 1263)
        self.l.scroll_by(-200)
        self.render()
        before = self.l.scroll
        self.click(self.l, 'party')
        self.click(self.l, 'back')
        self.assertEqual(self.l.scroll, before)
        self.click(self.r, 'journal')
        self.r.scroll_by(80)
        self.render()
        self.assertEqual(self.l.scroll, before)
        self.assertEqual(self.r.scroll, 80)
        self.jump(20)
        self.assertEqual(self.l.scroll, before)
        self.click(self.l, 'follow')
        self.assertGreater(self.l.scroll, before)
        self.click(self.r, 'back')
        self.click(self.r, 'menu')
        for width in (150,140,130,120):
            self.click(self.r, 'set','width',width)
            self.assertEqual(self.l.width(), width)
        self.click(self.r, 'set','reduced',True)
        self.click(self.r, 'set','compact',True)
        self.assertEqual(self.r.width(), 64)
        self.jump(15)
        self.click(self.l, 'set','compact',False)
        self.assertEqual(self.r.width(), 120)
        self.assertEqual(self.c.frame, 0)

    def test_retire_rehire_and_wall(self):
        self.jump(900)
        for _ in range(6):
            if self.s['phase'] == 'rest':
                break
            self.jump(self.s['remaining_ms']//1000)
        self.click(self.r, 'hire')
        self.click(self.r, 'buy', 'hire', 'pip')
        self.click(self.l, 'party')
        self.click(self.l, 'hero', 'steve')
        self.click(self.l, 'retire', 'steve')
        self.assertFalse(self.s['retired'])
        self.click(self.l, 'buy', 'retire', 'steve')
        self.assertEqual(self.s['retired'], ['steve'])
        self.click(self.r, 'hero', 'steve')
        self.assertEqual(self.r.page, ('hero', 'steve'))
        self.click(self.r, 'back')
        for key in ('jun', 'successor'):
            self.click(self.r, 'hire')
            self.click(self.r, 'buy', 'hire', key)
        self.assertEqual(game.active(self.s), ['jun', 'pip', 'heir1'])
        self.jump(22)
        self.assertEqual(self.s['trip']['roster'], game.active(self.s))
        self.click(self.l, 'party')
        self.l.scroll_by(9999)
        self.render()
        self.click(self.l, 'wall')
        self.click(self.l, 'hero', 'steve')
        self.assertEqual(self.l.page, ('hero','steve'))

    def test_hidden_and_restored(self):
        with patch.object(type(self.c.desktop), 'can_hide', True):
            self.c.desktop.hide()
            self.assertFalse(self.l.window().isVisible())
            self.now += 44000
            self.c.pulse()
            self.c.desktop.restore()
            self.render()
            self.assertTrue(self.r.window().isVisible())
            self.assertEqual(self.s['wallet'], dict(gold=12,ore=3))
            self.assertEqual(self.s['attempts'], 3)
