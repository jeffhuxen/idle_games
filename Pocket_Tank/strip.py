"""Each window owns navigation and scrolling. Both read the same ocean."""
import math
import time
from PyQt6.QtCore import Qt, QRect, QTimer
from PyQt6.QtQuick import QQuickPaintedItem
import town
import ocean
import sprites
from game import LOAD, TOWNS, ROUTES, SPECIES, UPGRADES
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

    def scene(self,a,top,bottom,compact=False):
        g,w,p = self.c.game,a.w,a.p
        reduced = self.c.prefs['reduced']
        t = 0 if reduced else g.elapsed/1000
        night = town.lighting(time.localtime().tm_hour if self.hour is None else self.hour)
        scale = w/160
        height = bottom-top
        sky = round(town.HEIGHT*scale)
        crop = max(0,sky+round(115*scale)-height)
        depth = max(height-sky,round(ocean.DEPTH*scale))
        self.limit = max(0,sky-crop+depth-height)
        self.scroll = min(self.scroll,self.limit)
        surface = top+sky-crop-(0 if compact else self.scroll)
        p.save()
        p.setClipRect(0,top,w,height)
        if surface>top:
            p.save()
            p.translate(0,surface-sky)
            p.scale(scale,sky/town.HEIGHT)
            town.draw(p,self.west,t,night,g.stage)
            p.restore()
        p.save()
        scale = depth/ocean.DEPTH
        p.translate(w/2-80*scale,surface)
        p.scale(scale,scale)
        ocean.draw(p,self.west,g,t,reduced,w/scale)
        p.restore()
        if not compact:
            for i,r in enumerate(g.routes):
                if r.last_pay and r.time<LOAD and r.eastbound(i)==self.west:
                    x = round(w*(46 if self.west else 114)/160)
                    lift = 0 if reduced else round(r.time/125)
                    y = surface+round((ROUTES[i][4]-35)*scale)-lift
                    a.box(x-27,y-9,54,19,'#de0a182b')
                    a.icon('coin',x-23,y-4,1)
                    a.text(x-12,y-10,38,20,'+'+str(r.last_pay),GOLD,13,True)
        p.restore()
        loc = ocean.pearl_position(g,self.west)
        if not compact:
            def hotspot(key,x,y,r):
                rect = QRect(round(w/2+(x-80)*scale)-r,surface+round(y*scale)-r,2*r+1,2*r+1)
                visible = rect.intersected(QRect(0,top,w,height))
                if not visible.isEmpty():
                    a.hits[key] = visible
            if loc:
                hotspot('pearl'+str(g.pearl),*loc,17)
            hotspot('chest',80,784,round(24*scale))
            self.bar(a,top,bottom)
            if self.scroll:
                a.button('surface',8,top+8,w-18,'↑  Surface',h=26)

    def compact(self,a):
        g, w, h = self.c.game, a.w, a.h
        self.scene(a,65,h-61,True)
        a.box(0,0,w,65,PANEL)
        a.text(0,2,w,18,'CORAL' if self.west else 'PEARL',PAPER,12,True)
        a.icon('coin' if self.west else 'box',w//2-10,21)
        a.text(2,41,w-4,21,short(g.coins if self.west else g.trips),GOLD,14,True)
        a.meter(6,h-49,w-12,g.routes[0].progress,GREEN)
        a.button('expand',5,h-34,w-10,'Expand',True,h=27)
        a.hits['expand'] = QRect(0,0,w,h)

    def home(self,a):
        g, w, h = self.c.game, a.w, a.h
        a.box(0,0,w,84,PANEL)
        a.box(0,0,w,3,GOLD if self.west else GREEN)
        a.sign(12,TOWNS[0 if self.west else 1].upper(),PAPER)
        a.box(10,35,w-20,1,BORDER)
        a.icon('coin' if self.west else 'box',10,47)
        if self.west:
            amount = short(g.coins)+' coins'
            detail = '+'+short(g.rate)+' / min'
        else:
            amount = short(g.trips)+(' delivery' if g.trips==1 else ' deliveries')
            detail = f'{len(g.routes)} / {len(ROUTES)} carriers'
        a.text(36,38,w-40,24,amount,GOLD if self.west else PAPER,16,True,LEFT)
        a.text(36,59,w-40,18,detail,MUTED,12,False,LEFT)
        a.hits['Fleet'] = QRect(0,0,w,84)
        bottom = h-114
        self.scene(a,84,bottom)
        a.box(0,bottom,w,114,PANEL)
        a.box(0,bottom,w,2,BORDER)
        if self.west:
            i,r = min(enumerate(g.routes),key=lambda pair:pair[1].duration-pair[1].time)
            dest = ('→ Pearl Key' if r.eastbound(i) else '← Coral Bay')
            a.text(10,bottom+6,w-48,22,dest,PAPER,15,True,LEFT)
            a.text(w-38,bottom+6,28,22,f'{math.ceil((r.duration-r.time)/1000)}s',GREEN,14,True,RIGHT)
            a.text(10,bottom+27,w-20,20,f'{ROUTES[i][0]}  ·  {g.cargo(i)} goods',MUTED,13,False,LEFT)
            a.meter(10,bottom+51,w-20,r.time/r.duration,GREEN)
            a.hits['route'] = QRect(0,bottom,w,62)
            ready = any(g.cost(i) and g.cost(i)<=g.coins for i in range(3))
            a.button('Upgrades',8,h-46,w-56,'Upgrades' + (' ↑' if ready else ''),True,h=36)
            a.button('Menu',w-42,h-46,34,'',h=36)
            # Pixel gear.
            x,y = w-26,h-30
            for u,v in ((0,8),(6,6),(8,0),(6,-6)):
                for d in (1,-1):
                    a.box(x+u*d-2,y+v*d-2,5,5,PAPER)
            for r,c in ((8,PAPER),(4,SLATE)):
                sprites.oval(a.p,c,x,y,r)
        else:
            a.text(10,bottom+6,w-20,22,f'Species   {g.found} / {len(SPECIES)}',GREEN,15,True,LEFT)
            if g.found<len(SPECIES):
                goal,name = SPECIES[g.found]
                detail = f'{name} at {goal:,}'
                before = SPECIES[g.found-1][0]
                fraction = (g.trips-before)/(goal-before)
            else:
                detail,fraction = 'Guide complete!',1
            a.text(10,bottom+27,w-20,20,detail,MUTED,13,False,LEFT)
            a.meter(10,bottom+51,w-20,fraction,GOLD)
            half = (w-22)//2
            a.button('Guide',8,h-46,half,'Guide',h=36)
            a.button('Log',14+half,h-46,half,'Log',h=36)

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
        if self.page == 'Guide':
            content = self.guide(a)
        elif self.page == 'Fleet':
            content = self.fleet(a)
        elif self.page == 'Upgrades':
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
        a.icon('coin',10,10)
        a.text(38,6,w-46,27,short(g.coins)+' coins',GOLD,16,True,LEFT)
        y = 40
        for i,name in enumerate(UPGRADES):
            level,price = g.levels[i],g.cost(i)
            a.box(0,y,w,1,BORDER)
            a.text(8,y+8,w-16,23,name,PAPER,15,True,LEFT)
            a.text(8,y+30,w-16,20,f'Level {level}',GREEN,13,False,LEFT)
            y += 53
            if price:
                details = ('+25% of base cargo on all routes.',
                           '+5% of base speed from the next trip.',
                           f'{g.price} → {g.price+1} coins per good.')
                y = a.wrap(y,details[i])
            can = price is not None and g.coins>=price
            a.button('buy'+str(i),9,y+3,w-18,f'{price:,} coins' if price else 'Max level',can,can)
            y += 48
        return a.wrap(y,'Tap either town name to see your fleet and income.')+8

    def guide(self,a):
        g,w = self.c.game,a.w
        y = a.wrap(9,f'{g.found} of {len(SPECIES)} species',GREEN,15)
        y = a.wrap(y,'Each new species adds 1 coin per good. Keep delivering to attract more.')+6
        for i,(goal,name) in enumerate(SPECIES):
            a.box(8,y,w-16,1,BORDER)
            if i < g.found:
                sprite = sprites.swimmer(i)
                a.p.drawImage(QRect(3,y+8,42,28),sprite)
                detail = 'Discovered'
            else:
                a.text(6,y,36,42,'?',BORDER,21,True)
                detail = f'{goal:,} trips'
            a.text(45,y+4,w-50,19,name,PAPER,14,True,LEFT)
            a.text(45,y+22,w-50,18,detail,GREEN if i<g.found else MUTED,12,False,LEFT)
            y += 44
        return y+4

    def fleet(self,a):
        g,w = self.c.game,a.w
        y = a.wrap(9,f'{g.price} coins per good',GOLD,14)
        y = a.wrap(y,'The fleet trades both ways. Every tenth delivery pays double.')+5
        for i,(name,goal,*_) in enumerate(ROUTES):
            a.box(8,y,w-16,1,BORDER)
            a.p.drawImage(w//2-42,y+2,sprites.swimmer((-1,6,9)[i],1,i>0))
            a.text(8,y+54,w-16,22,name,PAPER,16,True)
            y += 78
            if i>=len(g.routes):
                y = a.wrap(y,f'Joins after {goal} deliveries.')+6
            else:
                y = a.wrap(y,f'{g.cargo(i)} goods every {g.duration(i)/1000:.1f}s',GREEN)
                y = a.wrap(y,short(g.routes[i].trips)+' deliveries')+6
        return a.wrap(y,'The estimate includes double pay. Pearls and treasure are extra.')+6

    def log(self,a):
        g,w = self.c.game,a.w
        y = 12
        if self.c.session.summary:
            y = a.wrap(y,self.c.session.summary,GOLD,14)+6
        y = a.wrap(y,f'{g.trips:,} deliveries · {g.pearls:,} pearls',GREEN,14)
        y = a.wrap(y,'Click glowing pearls for extra coins. Scroll to the seabed for treasure.')+8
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
        a.text(6,y,w-12,25,'Pocket Tank',GREEN,15,True)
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
        elif not page:
            for view in self.c.strips:
                if not view.page:
                    self.scene_scroll = view.scroll
        self.toast = ''
        self.page = page
        self.scroll = 0 if page else self.scene_scroll
        self.update()

    def activate(self,key):
        c = self.c
        d,prefs = c.desktop,c.prefs
        c.session.tick()
        if key in ('Log','Upgrades','Menu','Fleet','Guide'):
            self.navigate(key)
        elif key=='route':
            self.navigate('Fleet')
        elif key=='chest':
            amount = c.game.open_chest(self.west)
            if amount:
                self.flash(f'Treasure! +{amount}')
                c.session.save()
            else:
                ms = c.game.chests[int(not self.west)]-c.game.elapsed
                self.flash(f'Refills in {math.ceil(ms/1000)}s')
        elif key.startswith('pearl'):
            amount = c.game.collect(int(key[5:]))
            if amount:
                self.flash(f'Pearl! +{amount} coins')
                c.session.save()
        elif key=='back':
            self.navigate('')
        elif key=='surface':
            for view in c.strips:
                view.scene_scroll = 0
                if not view.page:
                    view.scroll = 0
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
            for view in self.c.strips:
                if view is self or (not self.page and not view.page):
                    view.scroll = max(0,min(view.limit,view.scroll+step))
                    view.update()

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
