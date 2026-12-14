"""Two passive desktop surfaces with tray and relaunch recovery."""
from pathlib import Path

from PyQt6.QtCore import QObject, QTimer, QEvent, QUrl, Qt
from PyQt6.QtGui import QColor
from PyQt6.QtQml import QQmlEngine, QQmlComponent
from PyQt6.QtQuick import QQuickWindow
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon


class Desktop(QObject):
    def __init__(self, app, prefs, manual):
        super().__init__()
        self.app, self.prefs = app, prefs
        self.hidden = self.passthrough = False
        self.tray = QSystemTrayIcon(app.windowIcon(), self)
        self.menu = QMenu()
        self.tray.setToolTip('Little Lighthouse')
        self.menu.addAction('Show and enable both sides', self.show)
        self.menu.addAction('Hide both sides', self.hide)
        self.menu.addSeparator()
        self.menu.addAction('Save and quit', app.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.tray_click)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()

        self.docked = app.platformName() == 'wayland' and not manual
        if self.docked:
            self.engine = QQmlEngine()
            url = QUrl.fromLocalFile(str(Path(__file__).with_name('Dock.qml')))
            self.component = QQmlComponent(self.engine, url)
            if self.component.isError():
                print(self.component.errorString(), 'Using movable windows.')
                self.docked = False
        self.windows = []
        for west in (True, False):
            if self.docked:
                win = self.component.createWithInitialProperties(dict(west=west))
                if not win:
                    raise RuntimeError(self.component.errorString())
            else:
                win = QQuickWindow()
                win.setColor(QColor('#101929'))
                win.setMinimumHeight(420)
            win.setTitle('Little Lighthouse — ' + ('Open Sea' if west else 'Port Luma'))
            win.installEventFilter(self)
            self.windows.append(win)
        self.configure()
        app.screenAdded.connect(self.screens_changed)
        app.screenRemoved.connect(self.screens_changed)

    def screens_changed(self, screen):
        QTimer.singleShot(0, self.configure)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Close and obj in self.windows:
            self.app.quit()
        return False

    def configure(self):
        prefs = self.prefs
        screen = next((s for s in self.app.screens() if s.name() == prefs['monitor']),
                      self.app.primaryScreen())
        if not screen:
            return
        span = 64 if prefs['compact'] else prefs['width']
        for right, win in enumerate(self.windows):
            moving = win.screen() != screen
            visible = win.isVisible()
            if moving:
                win.hide()
                win.setScreen(screen)
            if self.docked:
                win.setProperty('overlay', prefs['overlay'])
                win.setProperty('span', span)
                win.setWidth(span)
                if moving or not visible:
                    win.setHeight(screen.geometry().height())
            else:
                win.setFlag(Qt.WindowType.WindowStaysOnTopHint, prefs['overlay'])
                if win.maximumWidth() != span:
                    win.setMinimumWidth(64)
                    win.setMaximumWidth(span)
                    win.setMinimumWidth(span)
                win.setWidth(span)
                area = screen.availableGeometry()
                if moving or not visible:
                    win.setHeight(max(420, area.height()-80))
                win.setPosition(area.right()+1-span if right else area.x(), area.y()+40)
            if visible and moving:
                win.show()

    def click_through(self, enabled):
        self.passthrough = enabled
        for win in self.windows:
            win.setFlag(Qt.WindowType.WindowTransparentForInput, enabled)

    def tray_click(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.hidden or self.passthrough:
                self.show()
            else:
                self.hide()

    def show(self):
        self.hidden = False
        self.click_through(False)
        for win in self.windows:
            win.show()

    def hide(self):
        self.hidden = True
        for win in self.windows:
            win.hide()
