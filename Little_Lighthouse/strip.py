"""Each window owns navigation and scrolling. Both read the same bay."""
import math
from PyQt6.QtCore import Qt, QRect, QTimer
from PyQt6.QtQuick import QQuickPaintedItem
import ocean
from game import BOATS, FISH, TOWN, CYCLE
from panels import PAGES, status
from paint import Paint, PANEL, INK, SLATE, BORDER, GOLD, GREEN, MUTED, PAPER, LEFT, RIGHT


def short(n):
    if n < 100000:
        return f'{n:,}'
    for power, suffix in ((12,'T'),(9,'B'),(6,'M'),(3,'k')):
        if n >= 10**power:
            return f'{n/10**power:.1f}{suffix}'


class Strip(QQuickPaintedItem):
    hour = None  # Optional fixed lighting for the render tests.

    def __init__(self, controller, window, west):
        super().__init__(window.contentItem())
        self.c, self.west = controller, west
        self.setSize(window.size().toSizeF())
        window.widthChanged.connect(self.setWidth)
        window.heightChanged.connect(self.setHeight)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.setOpaquePainting(True)
        self.page = ''
        self.previous = None
        self.scroll = self.scene_scroll = self.limit = 0
        self.hover = self.start = None
        self.drag = False
        self.hits = {}
        self.toast = ''
        self.timeout = QTimer(self,singleShot=True)
        self.timeout.timeout.connect(lambda: self.flash(''))

    def flash(self, label):
        self.toast = label
        if label:
            self.timeout.start(2400)
        self.update()

    def paint(self,p):
        w,h = int(self.width()), int(self.height())
        if w < 50 or h < 230:
            return
        a = Paint(p,w,h,self.hover,self.start is not None)
        a.box(0,0,w,h,INK)
        if w < 100:
            self.compact(a)
        elif self.page:
            self.panel(a)
        else:
            self.home(a)
        self.hits = a.hits
        if self.toast and w>=100:
            a.box(3,h-88,w-6,39,INK)
            a.box(4,h-87,w-8,37,SLATE)
            a.text(6,h-87,w-12,37,self.toast,GREEN,14,True)

    def scene(self,a,top,bottom,scroll):
        a.p.save()
        a.p.translate(0,top)
        a.p.setClipRect(0,0,a.w,bottom-top)
        self.limit = ocean.draw(a.p,self.west,self.c.game,a.w,bottom-top,scroll,
                                self.c.prefs['reduced'],self.hour)
        a.p.restore()

    def compact(self,a):
        g, w, h = self.c.game, a.w, a.h
        self.scene(a,78,h-78,0)
        a.box(0,0,w,78,PANEL)
        a.text(0,3,w,19,'SEA' if self.west else 'PORT',PAPER,12,True)
        a.icon('fish' if self.west else 'coin',w//2-(13 if self.west else 10),25)
        a.text(2,46,w-4,24,short(g.sold if self.west else g.coins),GOLD,15,True)
        delay,_ = g.next_sale()
        a.text(2,h-73,w-4,21,f'{math.ceil(delay/1000)}s' if self.west else f'{g.population} folk',PAPER,12,True)
        a.meter(6,h-47,w-12,1-delay/CYCLE,GREEN)
        a.button('expand',5,h-34,w-10,'Expand',True,h=27)
        a.hits['expand'] = QRect(0,0,w,h)

    def home(self,a):
        g, w, h = self.c.game, a.w, a.h
        west = self.west
        accent = GREEN if west else GOLD
        top,bottom = 94,h-120
        a.box(0,0,w,top,PANEL)
        a.sign(13,'OPEN SEA' if west else 'PORT LUMA',PAPER)
        a.box(10,37,w-20,1,BORDER)
        a.icon('fish' if west else 'coin',10,46)
        unit = ' fish' if w < 145 and g.sold >= 1000 else ' fish sold'
        amount = short(g.sold)+unit if west else short(g.coins)+' coins'
        a.text(41 if west else 36,42,w-52,26,amount,accent,17,True,LEFT)
        detail = (f'{g.fleet} boat'+('s' if g.fleet>1 else '')+f'  ·  {g.found}/{len(FISH)} species'
                  if west else f'{g.population:,} residents  ·  Lv {g.stage+1}')
        if g.time-g.last_time<4000:
            detail = ('Landed '+FISH[g.last_fish][1] if west else f'+{g.last_sale:,} coins')
        if not west and self.c.session.summary and g.time-self.c.session.return_time<12000:
            detail = 'Away  +'+short(self.c.session.earnings)+' coins'
        a.text(7,67,w-14,20,detail,MUTED,13)
        a.box(0,top-2,w,2,accent)
        self.scene(a,top,bottom,self.scroll)
        self.scroll = min(self.scroll,self.limit)
        self.bar(a,top,bottom)
        if self.scroll:
            a.button('surface',8,top+9,w-18,'↑  Surface',h=26)
        a.box(0,bottom,w,120,PANEL)
        a.box(0,bottom,w,2,BORDER)
        if west:
            delay,i = g.next_sale()
            a.box(10,bottom+16,9,9,BOATS[i][5])
            a.text(25,bottom+8,w-69,24,BOATS[i][0],PAPER,16,True,LEFT)
            a.text(w-43,bottom+8,33,24,f'{math.ceil(delay/1000)}s',GREEN,15,True,RIGHT)
            detail = status(g,i)+f'  ·  {g.load(i)} fish'
            if g.whale:
                detail = f'White whale  ·  {g.bonus}×'
            a.text(10,bottom+31,w-20,21,detail,MUTED,13,False,LEFT)
            a.meter(10,bottom+57,w-20,1-delay/CYCLE,GREEN)
            split = (w-22)*2//5
            a.button('Fleet',8,h-46,split,'Fleet',h=36)
            a.button('Fish book',14+split,h-46,w-22-split,'Fish book',h=36)
            a.hits['fleet_info'] = QRect(0,0,w,top)
        else:
            if g.stage+1<len(TOWN):
                target,name,_ = TOWN[g.stage+1]
            else:
                target,name = (g.sold//500+1)*500,'New resident'
            a.text(10,bottom+8,w-20,24,name,PAPER,16,True,LEFT)
            a.text(10,bottom+31,w-20,21,f'{short(g.sold)} / {short(target)} fish',MUTED,13,False,LEFT)
            start = TOWN[g.stage][0] if g.stage+1<len(TOWN) else target-500
            a.meter(10,bottom+57,w-20,(g.sold-start)/(target-start),GOLD)
            ready = any(g.cost(i) and g.cost(i)<=g.coins for i in range(3))
            split = (w-22)*3//5
            a.button('Upgrades',8,h-46,split,'Upgrades',ready,h=36)
            a.button('Menu',14+split,h-46,w-22-split,'Menu',h=36)
            a.hits['Log'] = QRect(0,0,w,top)
            a.hits['town_info'] = QRect(0,bottom,w,68)
        a.text(w-17,42,13,24,'›',accent,16,True)

    def bar(self,a,top,bottom):
        if self.limit:
            h = bottom-top
            line = max(18,h*h//(self.limit+h))
            y = top+(h-line)*min(self.scroll,self.limit)//self.limit
            a.box(a.w-3,top,3,h,'#35101726')
            a.box(a.w-3,y,3,line,'#aaffefcd')

    def panel(self,a):
        w,h = a.w,a.h
        a.box(0,0,w,48,PANEL)
        a.text(4,0,w-8,46,self.page,GOLD,18,True)
        a.offset = 48-self.scroll
        a.p.save()
        a.p.translate(0,a.offset)
        a.p.setClipRect(0,self.scroll,w,h-96)
        content = PAGES[self.page](a,self.c)
        a.p.restore()
        self.limit = max(0,content+96-h)
        if self.scroll>self.limit:
            self.scroll = self.limit
            QTimer.singleShot(0,self.update)
        self.bar(a,48,h-48)
        a.offset = 0
        a.box(0,h-48,w,48,PANEL)
        a.button('back',8,h-40,w-16,'‹  Back')

    def at(self,point):
        if self.toast and self.height()-88 <= point.y() < self.height()-48:
            return None
        if self.page and point.y()<48:
            return None
        for key,rect in reversed(self.hits.items()):
            if rect.contains(point) and (not self.page or key=='back' or point.y()<self.height()-48):
                return key
        return None

    def navigate(self,page):
        if not self.page:
            self.scene_scroll = self.scroll
        self.previous = (self.page,self.scroll) if self.page and page else None
        self.toast = ''
        self.page = page
        self.scroll = 0 if page else self.scene_scroll
        self.update()

    def activate(self,key):
        c = self.c
        d,prefs = c.desktop,c.prefs
        c.session.tick()
        key = {'town_info':'Log','fleet_info':'Fleet'}.get(key,key)
        if key in PAGES:
            self.navigate(key)
        elif key=='back':
            if self.previous:
                self.page,self.scroll = self.previous
                self.previous = None
            else:
                self.navigate('')
        elif key=='surface':
            self.scroll = 0
        elif key.startswith('buy'):
            i = int(key[-1])
            if c.game.buy(i):
                self.flash(f'Level {c.game.levels[i]} reached')
                c.session.save()
        elif key=='quit':
            d.app.quit()
        elif key in ('hide','pass'):
            self.navigate('')
            if key=='hide':
                d.hide()
            else:
                d.click_through(True)
        else:
            if key in ('larger','smaller'):
                prefs['width'] = max(120,min(180,prefs['width']+(10 if key=='larger' else -10)))
            elif key in ('expand','compact'):
                prefs['compact'] = key=='compact'
                for view in c.strips:
                    if view.page:
                        view.navigate('')
            elif key=='monitor':
                names = [s.name() for s in d.app.screens()]
                prev = d.windows[0].screen().name()
                prefs['monitor'] = names[(names.index(prev)+1)%len(names)]
            elif key in ('overlay','reduced'):
                prefs[key] = not prefs[key]
            if key != 'reduced':
                d.configure()
            c.session.save()
        for view in c.strips:
            view.update()

    def hoverMoveEvent(self,event):
        self.hover = event.position().toPoint()
        self.setCursor(Qt.CursorShape.PointingHandCursor if self.at(self.hover) else Qt.CursorShape.ArrowCursor)
        self.update()

    def hoverLeaveEvent(self,event):
        self.hover = None
        self.update()

    def scroll_by(self,step):
        if self.width()>=100:
            self.scroll = max(0,min(self.limit,self.scroll+step))
            self.update()

    def wheelEvent(self,event):
        self.scroll_by(-event.pixelDelta().y() or -round(event.angleDelta().y()/2))
        event.accept()

    def mousePressEvent(self,event):
        self.start = self.hover = event.position().toPoint()
        self.drag = False
        self.update()

    def mouseMoveEvent(self,event):
        self.hover = event.position().toPoint()
        if self.start and (self.drag or abs(self.hover.y()-self.start.y())>4):
            self.drag = True
            self.scroll_by(self.start.y()-self.hover.y())
            self.start = self.hover

    def mouseReleaseEvent(self,event):
        self.hover = event.position().toPoint()
        target = self.at(self.hover)
        start, self.start = self.start, None
        if target and not self.drag and self.at(start)==target:
            self.activate(target)
        self.update()
