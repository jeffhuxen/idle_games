"""Two independent Qt Quick surfaces. Only Dock.qml requires KDE."""
from pathlib import Path

from PyQt6.QtCore import QObject, QEvent, QUrl, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtQml import QQmlComponent, QQmlEngine
from PyQt6.QtQuick import QQuickWindow
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon


class Desktop(QObject):
    changed = pyqtSignal()

    def __init__(self, app, prefs, icon, manual=False):
        super().__init__()
        self.app = app
        self.prefs = prefs
        self.engine = QQmlEngine()
        self.layer = app.platformName() == 'wayland' and not manual
        self.windows = []
        self.hidden = False
        self.tray = QSystemTrayIcon(icon, self)
        self.menu = QMenu()
        self.menu.addAction('Show both windows', self.restore)
        self.menu.addAction('Hide both windows', self.hide)
        self.menu.addAction('Restore interaction', self.restore)
        self.menu.addSeparator()
        self.menu.addAction('Quit Dungeon && Tavern', app.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.setToolTip('Dungeon & Tavern')
        self.tray.activated.connect(self.tray_click)
        if self.can_hide:
            self.tray.show()
        self.component = self.load('Dock' if self.layer else 'Manual')
        if self.layer and self.component.isError():
            print(self.component.errorString())
            self.layer = False
            self.component = self.load('Manual')
        if self.component.isError():
            raise RuntimeError(self.component.errorString())
        for left, title in [(True, 'Dungeon'), (False, 'The Crooked Crown')]:
            win = self.component.createWithInitialProperties({'leftSide': left, 'title': title})
            if not isinstance(win, QQuickWindow):
                raise RuntimeError(self.component.errorString() or 'Could not create window')
            win.installEventFilter(self)
            self.windows.append(win)
        self.configure()
        app.screenRemoved.connect(self.reconfigure)
        app.screenAdded.connect(self.reconfigure)

    def load(self, name):
        return QQmlComponent(self.engine, QUrl.fromLocalFile(str(Path(__file__).with_name(name+'.qml'))))

    @property
    def can_hide(self):
        return QSystemTrayIcon.isSystemTrayAvailable()

    def reconfigure(self, _screen):
        QTimer.singleShot(0, self.configure)

    def configure(self):
        if not self.app.screens():
            return
        screen = next((s for s in self.app.screens() if s.name() == self.prefs.get('monitor')),
                      self.app.primaryScreen())
        width = 64 if self.prefs.get('compact') else self.prefs.get('width', 160)
        for i, win in enumerate(self.windows):
            moving = win.screen() != screen
            visible = win.isVisible()
            if moving:
                win.hide()
                win.setScreen(screen)
            win.setProperty('reserve', self.prefs.get('dock', True))
            win.setProperty('stripWidth', width)
            win.setWidth(width)
            if self.layer:
                if moving or not visible:
                    win.setHeight(screen.geometry().height())
            else:
                rect = screen.availableGeometry()
                if moving or not visible:
                    win.setHeight(max(400, rect.height()-60))
                win.setPosition(rect.right()+1-width if i else rect.x(), rect.y()+30)
            if visible and moving:
                win.show()
        self.changed.emit()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Close and watched in self.windows:
            self.app.quit()
        return False

    def tray_click(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.restore() if self.hidden else self.hide()

    def hide(self):
        if not self.can_hide:
            return
        self.hidden = True
        for win in self.windows:
            win.hide()
        self.changed.emit()

    def restore(self):
        self.hidden = False
        for win in self.windows:
            win.show()
        self.changed.emit()
