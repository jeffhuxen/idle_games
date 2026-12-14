"""Independent navigation, camera and input for one edge of the screen."""
import math
import time

from PyQt6.QtCore import QRect, Qt, QTimer
from PyQt6.QtGui import QPainter
from PyQt6.QtQuick import QQuickPaintedItem

import factory
import mine
from art import box, sprite, truck
from hud import Hud, icon, short, INK, BASE, PANEL, SLATE, EDGE, DIM, WHITE, GOLD, MINT, LEFT
from panels import PAGES


def sunlight(hour):
    return round(max(0,min(1, (hour-5)/2, (20-hour)/2)), 2)


class Strip(QQuickPaintedItem):
    hour = None  # Can be fixed for screenshots.

    def __init__(self,controller,window,left):
        super().__init__(window.contentItem())
        self.c, self.left = controller,left
        self.world = mine if left else factory
        self.setSize(window.size().toSizeF())
        window.widthChanged.connect(self.setWidth)
        window.heightChanged.connect(self.setHeight)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.setOpaquePainting(True)
        self.page, self.person = '',0
        self.history = []
        self.scroll = self.limit = 0
        self.camera = self.extent = 0
        self.follow = None
        self.scrubbing = False
        self.hits = {}
        self.hover = self.start = None
        self.drag = False
        self.notice = ''
        self.fade = QTimer(self,singleShot=True)
        self.fade.timeout.connect(self.clear_notice)

    def clear_notice(self):
        self.notice = ''
        self.update()

    def flash(self,message):
        self.notice = message
        self.fade.start(1700)
        self.update()

    def paint(self,p):
        if self.width()<60 or self.height()<240:
            return
        a = Hud(p,self)
        box(p,0,0,a.w,a.h,BASE)
        if a.w < 110:
            self.compact(a)
        elif self.page:
            self.panel(a)
        else:
            self.home(a)
        self.hits = a.hits
        if self.notice and a.w>=110:
            box(p,5,a.h-92,a.w-10,36,INK)
            box(p,7,a.h-90,a.w-14,32,SLATE)
            a.text(9,a.h-90,a.w-18,32,self.notice,MINT,14,True)

    def scene(self,a,top,bottom,compact=False):
        g,p,w = self.c.game,a.p,a.w
        scale = w/90
        height = math.ceil((bottom-top)/scale)
        self.extent = max(0,self.world.length(g)-height)
        # Show the road first on short displays. Start tracking the frontier
        # when the first new gallery or floor opens.
        if self.follow is None and (g.galleries>4 if self.left else g.floors>5):
            self.follow = True
        if self.follow:
            self.camera = self.extent
        self.camera = min(self.camera,self.extent)
        t = g.time + self.c.session.remainder/1000
        if self.c.prefs['reduced']:
            t = int(t/2)*2
        local = time.localtime()
        hour = self.hour if self.hour is not None else local.tm_hour+local.tm_min/60
        image = sprite(90,height)
        q = QPainter(image)
        try:
            people = self.world.draw(q,height,self.camera,g,t,sunlight(hour))
        finally:
            q.end()
        p.drawImage(QRect(0,top,w,bottom-top),image)
        if compact:
            return
        for i,x,y in people:
            cy = top+round(y*scale)
            y1,y2 = max(top,cy-17),min(bottom,cy+17)
            if y1<y2 and a.hotspot(('person',i),round(x*scale)-14,y1,28,y2-y1):
                label = g.workers[i].name
                y3 = cy-43 if cy-top>44 else cy+17
                x3 = max(2,min(w-60,round(x*scale)-29))
                box(p,x3,y3,58,23,INK)
                a.text(x3,y3,58,23,label,WHITE,13,True)
        offset = self.camera if self.left else self.extent-self.camera
        self.bar(a,top,bottom,offset*scale,self.extent*scale)
        if self.extent:
            a.hotspot('seek',w-10,top,10,bottom-top)
        if self.hover and top<=self.hover.y()<bottom:
            y = (self.hover.y()-top if self.left else bottom-self.hover.y())/scale
            if self.scrubbing:
                y = height/2
            distance = self.camera+y
            if self.left:
                n = int((distance-mine.ROAD)//mine.STEP)+1
                return ('Surface' if n<1 else 'Drill head' if n>g.galleries
                        else f'{n*10:,} m  ·  {mine.stratum(n)}')
            n = int((distance-factory.STREET)//factory.STORY)+1
            if n>g.floors:
                return 'Launch pad' if g.floors>=20 else 'Tower crane'
            return 'Road' if n<1 else f'F{n:,}  ·  {factory.floor_name(n)}'

    def compact(self,a):
        p,g,w,h = a.p,self.c.game,a.w,a.h
        a.text(2,2,w-4,23,'MINE' if self.left else 'FACTORY',a.accent,13,True)
        a.text(2,23,w-4,24,f'{short(g.depth)} m' if self.left else f'F{short(g.floors)}',WHITE,14,True)
        self.scene(a,49,h-72,True)
        a.text(2,h-69,w-4,23,f'{short(g.ore)} ore' if self.left else '$'+short(g.cash),GOLD,14,True)
        a.button('expand',6,h-39,w-12,'Expand',a.accent,h=31)
        a.hotspot('expand',0,0,w,h)

    def home(self,a):
        g,p,w,h = self.c.game,a.p,a.w,a.h
        top,bottom = 100,h-120
        location = self.scene(a,top,bottom)
        a.title('DEEPROCK' if self.left else 'INDUSTRIES')
        over = self.extent and a.hotspot('jump',0,36,w,top-36)
        if over:
            box(p,0,36,w,top-36,PANEL)
        p.drawImage(10,44,icon('pick' if self.left else 'plant'))
        value = f'{g.depth:,.1f} m' if self.left else f'Floor {g.floors:,}'
        a.text(42,39,w-51,30,value,WHITE,20,True,LEFT)
        progress = g.drilling/g.gallery_cost if self.left else g.build
        a.meter(10,69,w-20,progress,a.accent)
        label = f'{g.seam} seam' if self.left else f'Building floor {g.floors+1:,}'
        if location:
            label = location
        elif over:
            if self.camera:
                label = '↑  Surface' if self.left else '↓  Ground'
            else:
                label = '↓  Follow drill' if self.left else '↑  Follow roof'
        a.text(8,78,w-16,21,label,a.accent if over or location else DIM,13,False)
        box(p,0,top-2,w,2,INK)
        box(p,0,bottom,w,120,PANEL)
        box(p,0,bottom,w,2,EDGE)
        over = a.hotspot('Report',0,bottom,w,67)
        if over:
            box(p,0,bottom+2,w,65,SLATE)
        p.drawImage(11,bottom+12,icon('ore' if self.left else 'coin'))
        n = f'{short(g.ore)} ore' if self.left else '$'+short(g.cash)
        a.text(44,bottom+5,w-53,30,n,WHITE if self.left else GOLD,19,True,LEFT)
        phase = g.time%20
        if self.left:
            detail = f'{g.cargo} ore  ·  {10-phase}s' if phase<10 else f'Loading  ·  {20-phase}s'
            truck(p,24,bottom+56,phase<10)
        else:
            detail = f'{short(g.stock)} ore  ·  ${short(g.price)}'
            p.drawImage(12,bottom+41,icon('ore'))
        a.text(44,bottom+34,w-53,30,detail,DIM,13,False,LEFT)
        box(p,9,bottom+66,w-18,1,SLATE)
        if self.left:
            a.button('Crew',8,h-45,w-60,f'Crew  ·  {len(g.workers)}',GOLD,h=36)
            a.button('Log',w-46,h-45,38,'@log',h=36)
        else:
            ready = any(u.cost<=g.cash for u in g.upgrades)
            a.button('Upgrades',8,h-45,w-60,'Upgrades',MINT,h=36)
            if ready:
                box(p,w-62,h-47,12,12,INK)
                box(p,w-60,h-45,8,8,GOLD)
            a.button('Menu',w-46,h-45,38,'@menu',h=36)
        if self.hover:
            target = self.at(self.hover,a.hits)
            hint = {'Log':'Shift log','Menu':'Settings','Report':'Production report'}.get(target)
            if hint:
                box(p,6,bottom-31,w-12,26,INK)
                a.text(8,bottom-31,w-16,26,hint,WHITE,13,True)

    @staticmethod
    def bar(a,top,bottom,offset,extent):
        if extent:
            h = bottom-top
            size = max(18,round(h*h/(extent+h)))
            y = top+round((h-size)*min(offset,extent)/extent)
            active = not a.view.page and (a.view.scrubbing or
                     (a.view.hover is not None and a.view.hover.x()>=a.w-10))
            width = 8 if active else 3
            box(a.p,a.w-width,top,width,h,'#800b101e')
            box(a.p,a.w-width,y,width,size,a.accent if active else '#c9fffad8')

    def panel(self,a):
        w,h,p,g = a.w,a.h,a.p,self.c.game
        name = {'Report':'Production','Guide':'How to play','Log':'Shift log',
                'Profile':g.workers[self.person].name}.get(self.page,self.page)
        box(p,0,0,w,46,PANEL)
        box(p,0,0,w,3,a.accent)
        a.text(8,3,w-16,43,name,a.accent,18,True)
        a.offset = 46-self.scroll
        p.save()
        p.setClipRect(0,46,w,h-96)
        p.translate(0,a.offset)
        content = PAGES[self.page](a,g)
        p.restore()
        self.limit = max(0,content+96-h)
        if self.scroll>self.limit:
            self.scroll = self.limit
            QTimer.singleShot(0,self.update)
        self.bar(a,46,h-50,self.scroll,self.limit)
        a.offset = 0
        box(p,0,h-50,w,50,PANEL)
        a.button('back',8,h-42,w-16,'‹  Back' if self.page!='Upgrades' else '‹  Back    $'+short(g.cash))

    def at(self,point,hits=None):
        if point is None:
            return None
        for key,rect in reversed((self.hits if hits is None else hits).items()):
            if self.page and key!='back' and not 46<=point.y()<self.height()-50:
                continue
            if rect.contains(point):
                return key
        return None

    def navigate(self,page,person=0):
        if page:
            self.history.append((self.page,self.scroll,self.person))
        else:
            self.history.clear()
        self.page,self.scroll,self.person = page,0,person
        self.notice = ''
        self.hits = {}
        self.update()

    def activate(self,key):
        c,d,prefs = self.c,self.c.desktop,self.c.prefs
        c.session.tick()
        if key in PAGES:
            self.navigate(key)
        elif key=='back':
            self.page,self.scroll,self.person = self.history.pop()
            self.notice = ''
            self.hits = {}
        elif key=='jump' and self.extent:
            self.follow = not self.camera
            self.camera = self.extent if self.follow else 0
        elif isinstance(key,tuple):
            action,value = key
            if action=='person':
                self.navigate('Profile',value)
            elif action=='friend':
                self.person,self.scroll = value,0
            elif action=='buy' and c.game.buy(value):
                u = c.game.upgrades[value]
                self.flash(f'{u.name}  ·  Lv {u.level}')
                c.session.save()
            elif action=='focus' and c.game.set_focus(self.person,value):
                c.session.save()
                self.flash('Assigned to '+value)
        elif key=='quit':
            d.app.quit()
        elif key in ('hide','pass'):
            self.navigate('')
            if key=='hide':
                d.hide()
            else:
                d.click_through(True)
        elif key in ('larger','smaller','compact','expand','monitor','overlay','reduced'):
            if key in ('larger','smaller'):
                prefs['width'] = max(120,min(180,prefs['width']+(10 if key=='larger' else -10)))
            elif key in ('expand','compact'):
                prefs['compact'] = key=='compact'
                for view in c.strips:
                    view.navigate('')
            elif key=='monitor':
                names = [s.name() for s in d.app.screens()]
                prev = d.windows[0].screen().name()
                prefs['monitor'] = names[(names.index(prev)+1)%len(names)]
            else:
                prefs[key] = not prefs[key]
            if key!='reduced':
                d.configure()
            c.session.save()
        for view in c.strips:
            view.update()

    def scroll_by(self,step):
        if self.page:
            self.scroll = max(0,min(self.limit,self.scroll+step))
        elif self.extent and self.width()>=110:
            change = step*90/self.width()
            self.camera = max(0,min(self.extent,self.camera+(change if self.left else -change)))
            self.follow = self.camera==self.extent
        self.update()

    def wheelEvent(self,event):
        self.scroll_by(-event.pixelDelta().y() or -round(event.angleDelta().y()/2))
        event.accept()

    def hoverMoveEvent(self,event):
        self.hover = event.position().toPoint()
        self.setCursor(Qt.CursorShape.PointingHandCursor if self.at(self.hover) else Qt.CursorShape.ArrowCursor)
        self.update()

    def hoverLeaveEvent(self,event):
        self.hover = None
        self.update()

    def mousePressEvent(self,event):
        self.start = self.hover = event.position().toPoint()
        self.drag = False
        self.scrubbing = self.at(self.start)=='seek'
        if self.scrubbing:
            self.seek(self.start.y())
        self.update()

    def seek(self,y):
        rect = self.hits.get('seek')
        if rect:
            fraction = max(0,min(1,(y-rect.top())/(rect.height()-1)))
            self.camera = self.extent*(fraction if self.left else 1-fraction)
            self.follow = self.camera == self.extent
            self.update()

    def mouseMoveEvent(self,event):
        self.hover = event.position().toPoint()
        if self.scrubbing:
            self.seek(self.hover.y())
            return
        if self.start is not None and (self.drag or abs(self.hover.y()-self.start.y())>4):
            self.drag = True
            self.scroll_by(self.start.y()-self.hover.y())
            self.start = self.hover

    def mouseReleaseEvent(self,event):
        self.hover = event.position().toPoint()
        target = self.at(self.hover)
        start,self.start = self.start,None
        if self.scrubbing:
            self.scrubbing = False
        elif target and not self.drag and self.at(start)==target:
            self.activate(target)
        self.update()
