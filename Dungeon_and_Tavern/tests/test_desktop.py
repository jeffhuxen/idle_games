import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['QT_QUICK_BACKEND'] = 'software'
import unittest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from desktop import Desktop

app = QApplication.instance() or QApplication([])


class DesktopTest(unittest.TestCase):
    def test_two_strips(self):
        d = Desktop(app, {}, QIcon())
        dock = d.load('Dock')
        if not dock.isError():
            for left in (True, False):
                window = dock.createWithInitialProperties({'leftSide': left})
                self.assertEqual(window.width(), 160)
                window.deleteLater()
        d.restore()
        app.processEvents()
        for width in (160, 120, 180, 64, 160):
            d.prefs.update(compact=width == 64, width=width)
            d.configure()
            app.processEvents()
            l, r = d.windows
            self.assertEqual((l.width(), r.width()), (width, width))
            self.assertLess(l.x()+l.width(), r.x())
        if d.can_hide:
            d.hide()
        else:
            for w in d.windows:
                w.hide()
        self.assertFalse(any(w.isVisible() for w in d.windows))
        d.restore()
        self.assertTrue(all(w.isVisible() for w in d.windows))
        for w in d.windows:
            w.close()
