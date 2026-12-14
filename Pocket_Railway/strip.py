"""Each window owns navigation and scrolling. Both read the same railway."""
import math
import time
from PyQt6.QtCore import Qt, QRect, QTimer
from PyQt6.QtQuick import QQuickPaintedItem
import landscape
from game import PHASES, RANKS, UPGRADES
from paint import Paint, PANEL, INK, SLATE, BORDER, GOLD, GREEN, MUTED, PAPER, LEFT, RIGHT


def short(n):
    if n < 100000:
        return f'{n:,}'
    for power, suffix in ((12,'T'),(9,'B'),(6,'M'),(3,'k')):
        if n >= 10**power:
            return f'{n/10**power:.1f}{suffix}'


class Strip(QQuickPaintedItem):
    hour = None  # Optional fixed lighting for the render tests.

    def __init__(self, controller, window, mine):
        super().__init__(window.contentItem())
        self.c, self.mine = controller, mine
        self.setSize(window.size().toSizeF())
        window.widthChanged.connect(self.setWidth)
        window.heightChanged.connect(self.setHeight)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.setOpaquePainting(True)
        self.page = ''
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
        if w < 50 or h < 200:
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

    def compact(self,a):
        g, w, h = self.c.game, a.w, a.h
        p = a.p
        p.save()
        p.translate(0,78)
        p.setClipRect(0,0,w,h-154)
        # Keep the full platform visible, then show a slice of the depths.
        p.save()
        p.scale(w/160,w/160)
        landscape.surface(p,self.mine,g,0 if self.c.prefs['reduced'] else g.elapsed/1000,
                          landscape.season(time.localtime().tm_hour if self.hour is None else self.hour),self.c.prefs['reduced'])
        p.restore()
        p.translate(-86 if self.mine else -44,round(324*w/160))
        p.scale(1,max(1,(h-154-round(324*w/160))/840))
        t = 0 if self.c.prefs['reduced'] else g.elapsed/1000
        if self.mine:
            landscape.underground.draw(p,t,g.levels[0])
        else:
            landscape.ocean.draw(p,t,g.levels[2])
        p.restore()
        a.box(0,0,w,78,PANEL)
        a.text(0,3,w,19,'MINE' if self.mine else 'PORT',PAPER,12,True)
        a.icon('ore' if self.mine else 'coin',w//2-11,25)
        a.text(2,46,w-4,24,str(g.stock) if self.mine else short(g.coins),GOLD,15,True)
        a.text(2,h-73,w-4,21,PHASES[g.phase],PAPER,12,True)
        a.meter(6,h-47,w-12,g.progress,GREEN)
        a.button('expand',5,h-34,w-10,'Expand',True,h=27)
        a.hits['expand'] = QRect(0,0,w,h)

    def home(self,a):
        g, w, h = self.c.game, a.w, a.h
        a.box(0,0,w,102,PANEL)
        a.box(0,0,w,3,GOLD if self.mine else GREEN)
        a.sign(14,'IRONPEAK' if self.mine else 'PORT AZURE',PAPER)
        a.box(8,40,w-16,1,BORDER)
        a.icon('ore' if self.mine else 'coin',11,51)
        amount = f'{g.stock} / {g.storage} ore' if self.mine else short(g.coins)+' coins'
        a.text(41,46,w-48,26,amount,PAPER if self.mine else GOLD,16,True,LEFT)
        detail = ('Storage full' if g.stock==g.storage else f'+{g.rate*6} ore / min') if self.mine else (
            'Gold ship · 2× pay' if g.special else f'{g.price} coins / ore')
        a.text(10,71,w-20,21,detail,GOLD if g.special and not self.mine else MUTED,13,False,LEFT)
        a.box(0,100,w,2,INK)
        top,bottom = 102,h-133
        a.p.save()
        a.p.translate(0,top)
        a.p.setClipRect(0,0,w,bottom-top)
        self.limit = landscape.draw(a.p,self.mine,g,w,bottom-top,self.scroll,
                                    self.c.prefs['reduced'],self.hour)
        a.p.restore()
        self.scroll = min(self.scroll,self.limit)
        self.bar(a,top,bottom)
        if self.scroll:
            a.button('surface',8,top+9,w-18,'↑  Surface',h=26)
        a.box(0,bottom,w,133,PANEL)
        a.box(0,bottom,w,2,BORDER)
        if self.mine:
            a.text(10,bottom+8,w-46,24,PHASES[g.phase],PAPER,15,True,LEFT)
            a.text(w-36,bottom+8,26,24,f'{math.ceil(g.remaining/1000)}s',GREEN,14,True,RIGHT)
            amount = g.cargo
            if g.phase == 0:
                amount = min(g.stock,g.max_load)
            a.text(10,bottom+29,w-20,21,('Ready' if g.phase==0 else 'Cargo')+f'  {amount} ore',
                   MUTED,13,False,LEFT)
            a.meter(10,bottom+56,w-20,g.progress,GREEN)
            ready = any(g.cost(i) and g.cost(i)<=g.coins for i in range(3))
            a.button('Upgrades',8,h-56,w-16,'Upgrades' + ('  ↑' if ready else ''),True,h=42)
        else:
            a.icon('box',10,bottom+10)
            a.text(35,bottom+8,w-44,24,short(g.exported)+' sold',PAPER,15,True,LEFT)
            a.text(10,bottom+31,w-20,20,short(g.trips)+(' trip' if g.trips==1 else ' trips'),MUTED,13,False,LEFT)
            if g.phase==3 and g.trips:
                a.text(10,bottom+51,w-20,20,f'+{g.last_sale:,} coins',GOLD,14,True,LEFT)
            else:
                a.text(10,bottom+51,w-20,20,RANKS[g.rank][1]+' trade',GREEN,13,True,LEFT)
            half = (w-22)//2
            a.button('Log',8,h-56,half,'Log',h=42)
            a.button('Menu',14+half,h-56,half,'Menu',h=42)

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
        if self.page == 'Upgrades':
            content = self.upgrades(a)
        elif self.page == 'Menu':
            content = self.menu(a)
        else:
            content = self.log(a)
        a.p.restore()
        self.limit = max(0,content+96-h)
        if self.scroll>self.limit:
            self.scroll = self.limit
            QTimer.singleShot(0,self.update)
        self.bar(a,48,h-48)
        a.offset = 0
        a.box(0,h-48,w,48,PANEL)
        a.button('back',8,h-40,w-16,'‹  Back')

    def upgrades(self,a):
        w, g = a.w,self.c.game
        a.text(8,6,w-16,27,short(g.coins)+' coins',GOLD,16,True)
        y = 40
        for i,name in enumerate(UPGRADES):
            level,price = g.levels[i],g.cost(i)
            a.box(0,y,w,1,BORDER)
            a.text(8,y+8,w-16,23,name,PAPER,15,True,LEFT)
            a.text(8,y+30,w-16,20,f'Level {level}',GREEN,13,False,LEFT)
            y += 53
            description = (f'{g.rate*6} ore/min', f'{g.max_load} ore per train',
                           f'{g.price} coins/ore')[i]
            if price:
                description = (f'{g.rate*6} → {g.rate*6+6} ore/min. +6 storage.',
                               f'{g.max_load} → {g.max_load+3} ore per train. 0.1s faster.',
                               f'{g.price} → {g.price+1} coins per ore.')[i]
            y = a.wrap(y,description)
            can = price is not None and g.coins>=price
            a.button('buy'+str(i),9,y+3,w-18,f'{price:,} coins' if price else 'Max level',can,can)
            y += 48
        return a.wrap(y,'Tools help when trains leave light. Upgrade rolling stock when ore piles up.')+8

    def log(self,a):
        g, w = self.c.game,a.w
        y = 12
        if self.c.session.summary:
            y = a.wrap(y,'While away',GOLD,14)
            y = a.wrap(y,self.c.session.summary,PAPER)+6
        y = a.wrap(y,f'{g.exported:,} ore sold in {g.trips:,} trips.',GREEN,14)
        if g.rank+1<len(RANKS):
            trips, rank = RANKS[g.rank+1]
            y = a.wrap(y,f'{rank} trade at {trips:,} trips. +1 coin per ore.')
        y = a.wrap(y,'Every 17th ship pays double.')+8
        for ms,msg in g.log:
            a.box(10,y,w-20,1,BORDER)
            a.text(10,y+5,w-20,20,f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}',GOLD,12,True,LEFT)
            y = a.wrap(y+26,msg,PAPER)+8
        return y

    def menu(self,a):
        d, prefs, w = self.c.desktop,self.c.prefs,a.w
        y = 8
        def button(key,label):
            nonlocal y
            a.button(key,8,y,w-16,label)
            y += 40
        a.text(6,y,w-12,25,'Pocket Railway',GREEN,15,True)
        y += 30
        a.text(6,y,w-12,20,f"Width  {prefs['width']} px",PAPER,13)
        y += 26
        half = (w-22)//2
        a.button('smaller',8,y,half,'−',enabled=prefs['width']>120)
        a.button('larger',14+half,y,half,'+',enabled=prefs['width']<180)
        y += 40
        button('compact','Compact')
        button('reduced','Motion  '+('low' if prefs['reduced'] else 'full'))
        if len(d.app.screens())>1:
            button('monitor',prefs['monitor'] or 'Main display')
        if d.docked:
            button('overlay','Mode  '+('overlay' if prefs['overlay'] else 'dock'))
        else:
            y = a.wrap(y,'Movable windows')
            button('overlay','On top  '+('on' if prefs['overlay'] else 'off'))
        if prefs['overlay']:
            button('pass','Click-through')
        button('hide','Hide both')
        y = a.wrap(y,'Use the tray or launch again to restore both windows and clicks.')+4
        button('quit','Save & quit')
        return y+6

    def at(self,point):
        if self.page and point.y()<48:
            return None
        for key,rect in reversed(self.hits.items()):
            if rect.contains(point) and (not self.page or key=='back' or point.y()<self.height()-48):
                return key
        return None

    def navigate(self,page):
        if not self.page:
            self.scene_scroll = self.scroll
        self.page = page
        self.scroll = 0 if page else self.scene_scroll
        self.update()

    def activate(self,key):
        c = self.c
        d,prefs = c.desktop,c.prefs
        c.session.tick()
        if key in ('Log','Upgrades','Menu'):
            self.navigate(key)
        elif key=='back':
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
