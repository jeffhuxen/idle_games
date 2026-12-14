"""Pixel drawing in a 100-unit-wide world. Static layers are cached as images."""
from functools import lru_cache
from math import sin, cos, pi
from random import Random

from PyQt6.QtCore import Qt, QPoint, QRect
from PyQt6.QtGui import QColor, QImage, QPainter, QPolygon, QRadialGradient

INK = '#182744'
CREAM = '#fff4cc'
GOLD = '#ffca54'
WHITE = '#fffdf0'


@lru_cache(512)
def color(c):
    return QColor(c)


def mix(a,b,f):
    a,b = color(a),color(b)
    return QColor(*(round(x+(y-x)*f) for x,y in zip(a.getRgb()[:3],b.getRgb()[:3])))


class Canvas:
    def __init__(self,h,w=100):
        self.img = QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
        self.img.fill(0)
        self.p = QPainter(self.img)

    def done(self):
        self.p.end()
        return self.img

    def box(self,x,y,w,h,c):
        self.p.fillRect(round(x),round(y),round(w),round(h),color(c) if isinstance(c,str) else c)

    def dot(self,x,y,c):
        self.box(x,y,1,1,c)

    def oval(self,x,y,rx,ry,c):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(color(c))
        self.p.drawEllipse(QRect(round(x-rx),round(y-ry),rx*2+1,ry*2+1))

    def poly(self,points,c):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(color(c))
        self.p.drawPolygon(QPolygon([QPoint(round(x),round(y)) for x,y in points]))

    def line(self,x,y,xx,yy,c):
        self.p.setPen(color(c))
        self.p.drawLine(round(x),round(y),round(xx),round(yy))

    def glow(self,x,y,r,c):
        gradient = QRadialGradient(x+.5,y+.5,r)
        gradient.setColorAt(0,color(c))
        edge = QColor(c)
        edge.setAlpha(0)
        gradient.setColorAt(1,edge)
        self.p.fillRect(round(x-r),round(y-r),r*2+1,r*2+1,gradient)

    def spark(self,x,y,c=WHITE):
        self.box(x-1,y,3,1,c)
        self.box(x,y-2,1,5,c)

    def band(self,y,h,a,b):
        for j in range(h):
            self.box(0,y+j,100,1,mix(a,b,j/h))

    def blit(self,img,x=0,y=0):
        self.p.drawImage(round(x),round(y),img)


# Sky, horizon, cloud highlights and shadows, distant land, open sea, inshore water
LIGHT = {
    'sun': ('#439dec','#ffe5ad','#fff8dc','#ffcca3','#577e9b','#2784bc','#22bbbd'),
    'dusk': ('#624d9c','#ffb053','#ffdd9b','#e87883','#595589','#715098','#2899aa'),
    'moon': ('#111739','#605898','#8784be','#45467e','#282c59','#232d68','#166a8b'),
}


def season(hour):
    return 'sun' if 8 <= hour < 17 else 'dusk' if 5 <= hour < 20 else 'moon'


@lru_cache(12)
def backdrop(s,west,light):
    a = Canvas(s)
    sky, horizon, cloud, shadow, land, deep, water = LIGHT[light]
    h = s//3
    a.band(0,h,sky,horizon)
    rand = Random(105+west)
    if light == 'moon':
        for _ in range(55):
            a.dot(rand.randrange(100),rand.randrange(h),'#9efffedd')
    x,y = (67,h-40) if west else (20,h-50)
    if west:
        a.glow(x,y,34,'#61fff2b4')
        a.oval(x,y,12,12,CREAM)
        if light == 'moon':
            for dx,dy,r in ((-6,2,2),(4,-7,2),(1,5,1),(7,-4,1)):
                a.oval(x+dx,y+dy,r,r,'#f0dbad')
    for i in range(11):
        cx = rand.choice([2,14,90,99]) if i<6 else rand.randrange(100)
        cy = rand.randrange(10,h-53) if i<6 else h-rand.randrange(5,27)
        for j in range(3):
            r = rand.randrange(4,11)
            xx = cx+j*9-9
            a.oval(xx,cy-r//2,r+2,r,cloud)
            a.oval(xx+1,cy-r//2+3,r+3,r-1,shadow)
        a.box(cx-26,cy,53,3,cloud)
        a.box(cx-14,cy+5,29,1,shadow)
    a.band(h,s-h,deep,water)
    # Hazy headlands recede behind the shoreline.
    for edge in (0,100):
        for j,c in enumerate((shadow,land)):
            for i in range(39-12*j):
                ht = int((39-12*j-i)*(.46+.17*cos(i*.26+j))+rand.random()*2)
                xx = abs(edge-i)
                a.box(xx,h-ht+j,1,ht+2,c)
                if rand.random()<.6:
                    a.box(xx,h+4+j,1,rand.randrange(1,6),'#440e2751')
    for _ in range(90):
        x,y = rand.randrange(100),rand.randrange(h+1,s)
        a.box(x,y,rand.randrange(1,10),1,'#24001743')
    return a.done()


def surface(a,s,t,west,light):
    a.blit(backdrop(s,west,light))
    h = s//3
    # Wind ripples. Light breaks into shorter bands near the horizon.
    for i in range(135 if west else 60):
        y = h+2+i*67%(s-h-3)
        x = (i*43+3*sin(i+t)+t*(1+i%3))%110-7
        a.box(x,y,2+i%7,1,'#4974f6ee' if i%3 else '#4dc4fff6')
        if sin(t*2+i)>.96:
            a.dot(x-2,y,CREAM)
    if west:
        for i in range(38):
            x = 67+sin(i*13+t)*(5+i*.43)
            y = h+1+int(i**1.26)
            a.box(x,y,2+int(4+4*cos(t*2+i)),1,'#86fff1b0')
            if sin(i+t*2)>.93:
                a.spark(x,y,'#fbffe9')
    if light=='moon':
        for i in range(7):
            if sin(t+i*13)>.75:
                a.spark(7+(i*39)%89,12+i*31%(h-29))
    for i in range(3):
        x = (t*4+32+9*i)%135-14
        y = h-62+sin(t*.8+i)*3+i*5
        c = CREAM if light=='moon' else INK
        for d in (-1,1):
            a.line(x,y,x+d*2,y-1-sin(t*4+i),c)
            a.dot(x+d*3,y-sin(t*4+i),c)


def fish(a,x,y,c,d=1,style=0):
    """A small portrait reused for schools and the catch book."""
    x,y = round(x),round(y)
    a.poly([(x-3*d,y),(x-7*d,y-3),(x-7*d,y+4)],c)
    a.oval(x,y,5,3,INK)
    a.oval(x,y,4,2,c)
    if style%3 == 1:
        for dx in (-2,1):
            a.box(x+dx*d,y-2,1,4,CREAM)
    elif style%3 == 2:
        a.box(x-3,y-1,6,1,'#74384974')
    a.box(x-2,y+2,5,1,CREAM)
    a.dot(x+d*3,y-1,INK)
    a.line(x-1*d,y,x-2*d,y+1,'#990d3560')
