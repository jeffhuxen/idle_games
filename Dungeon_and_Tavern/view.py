"""Input, navigation and painting for a single strip."""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtQuick import QQuickPaintedItem

from paint import Paint
from panels import Pages, TITLES
import scenes


class Strip(QQuickPaintedItem):
    def __init__(self, window, left, controller):
        super().__init__(window.contentItem())
        self.left, self.controller = left, controller
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.setOpaquePainting(True)
        self.setWidth(window.width())
        self.setHeight(window.height())
        window.widthChanged.connect(self.setWidth)
        window.heightChanged.connect(self.setHeight)
        self.page = ()
        self.history = []
        self.hover = self.pressed = None
        self.drag = False
        self.tracking = True
        self.scroll = self.limit = 0
        self.hits = []
        self.toast = ''
        self.timeout = QTimer(self, singleShot=True)
        self.timeout.timeout.connect(lambda: self.message(''))

    def message(self, label):
        self.toast = label
        if label:
            self.timeout.start(2200)
        self.update()

    def paint(self, painter):
        w, h = int(self.width()), int(self.height())
        if w < 60 or h < 200:
            return
        c = self.controller
        s = c.session.state
        p = Paint(painter, w, h, self.left, self.hover, self.pressed is not None)
        if w < 100:
            scenes.compact(p, s, c.frame)
        elif self.page:
            p.fill(0, 0, w, 46, p.panel)
            p.text(4, 0, w-8, 45, TITLES[self.page[0]], p.accent, 17, True)
            p.fill(0, 45, w, 1, p.edge)
            p.begin(46, h-50, self.scroll)
            content = Pages(p, s, c.desktop).draw(self.page)
            p.end()
            self.limit = max(0, content-h+96)
            if self.scroll > self.limit:
                self.scroll = self.limit
                QTimer.singleShot(0, self.update)
            self.scrollbar(p, 46, h-50)
            p.fill(0, h-50, w, 50, p.panel)
            p.button(7, h-41, w-14, '‹  Back', ('back',), h=34)
        else:
            scenes.header(p, s)
            scene = scenes.Scene(p, s, c.frame, c.hour)
            height = h-236
            if self.left:
                self.scroll, self.limit = scene.dungeon(height, self.scroll, self.tracking)
            else:
                self.scroll, self.limit = scene.tavern(height, self.scroll, self.tracking)
            if not self.left or not self.tracking:
                self.scrollbar(p, 86, h-150)
            scenes.footer(p, s, h-150, self.tracking)
        if self.toast and w >= 100:
            p.frame(4, h-81, w-8, 31, p.bg, p.accent)
            p.text(7, h-81, w-14, 30, self.toast, p.accent, 13, True)
        self.hits = p.hits

    def scrollbar(self, p, top, bottom):
        if self.limit:
            height = bottom-top
            size = max(18, height*height//(height+self.limit))
            y = top+(height-size)*self.scroll//self.limit
            p.fill(p.w-4, top, 4, height, '#80121822')
            p.fill(p.w-4, y, 3, size, p.accent)

    def at(self, point):
        return next((action for rect, action in reversed(self.hits) if rect.contains(point)), None)

    def hoverMoveEvent(self, event):
        self.hover = event.position().toPoint()
        shape = Qt.CursorShape.PointingHandCursor if self.at(self.hover) else Qt.CursorShape.ArrowCursor
        self.setCursor(shape)
        self.update()

    def hoverLeaveEvent(self, event):
        self.hover = None
        self.update()

    def scroll_by(self, dy):
        if self.width() < 100:
            return
        if not self.page:
            self.tracking = False
        self.scroll = min(self.limit, max(0, self.scroll+dy))
        self.update()

    def wheelEvent(self, event):
        self.scroll_by(-event.pixelDelta().y() or -round(event.angleDelta().y()*.45))
        event.accept()

    def mousePressEvent(self, event):
        self.pressed = self.hover = event.position().toPoint()
        self.target = self.at(self.pressed)
        self.drag = False
        self.update()

    def mouseMoveEvent(self, event):
        point = event.position().toPoint()
        if self.pressed is not None and (self.drag or abs(point.y()-self.pressed.y())>4):
            self.drag = True
            self.scroll_by(self.pressed.y()-point.y())
            self.pressed = point

    def mouseReleaseEvent(self, event):
        self.pressed = None
        if not self.drag and self.target and self.at(event.position().toPoint()) == self.target:
            self.invoke(self.target)
        self.update()

    def invoke(self, action):
        c = self.controller
        s = c.session.state
        op, *args = action
        self.message('')
        if op == 'back':
            self.page, self.scroll = self.history.pop()
        elif op == 'follow':
            self.tracking = True
        elif op == 'buy':
            kind, who, gold, ore = args
            cmd = dict(action=kind, hero=who)
            error = c.session.command(cmd, (gold, ore))
            if error:
                self.message(error)
                return
            self.page, self.scroll = self.history[0]
            self.history.clear()
            self.message('Queued for return' if cmd in s['pending'] else
                         {'hire':'Hero joined', 'forge':'Coat reinforced', 'retire':'Retired'}[kind])
        elif op == 'set':
            key, value = args
            c.session.tick()
            s['preferences'][key] = value
            c.session.save()
            if key == 'compact' and value:
                self.page, self.scroll = self.history[0]
                self.history.clear()
            c.desktop.configure()
        elif op == 'hide':
            c.desktop.hide()
        elif op == 'quit':
            c.desktop.app.quit()
        else:
            self.history.append((self.page, self.scroll))
            self.page, self.scroll = action, 0
        c.redraw()
