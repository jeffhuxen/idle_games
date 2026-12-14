"""Pixel sprites face east. Carrier poses and guide portraits use the same artwork."""
from functools import lru_cache
from math import sin
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QColor, QImage, QPainter, QPolygon

INK = '#10213d'
WHITE = '#fff8d2'


@lru_cache(1024)
def color(c):
    return QColor(c)


def box(p, c, x, y, w=1, h=1):
    p.fillRect(x, y, w, h, color(c))


def line(p, c, x, y, u, v, size=1):
    steps = max(1, abs(u-x), abs(v-y))
    for i in range(steps+1):
        box(p, c, x+round((u-x)*i/steps), y+round((v-y)*i/steps), size, size)


def oval(p, c, x, y, a, b=None):
    b = a if b is None else b
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color(c))
    p.drawEllipse(x-a, y-b, 2*a+1, 2*b+1)


def poly(p, c, *pairs):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color(c))
    p.drawPolygon(QPolygon([QPoint(x, y) for x, y in pairs]))


def eye(p, x, y, size=2):
    oval(p, WHITE, x, y, size)
    oval(p, INK, x+1, y, size-1)
    box(p, '#ffffff', x, y-1)


def bubble(p, x, y, size=3):
    oval(p, '#7395fffa', x, y, size)
    oval(p, '#73358ab7', x, y, size-1)
    box(p, '#dffffe', x-1, y-size+1, 2)


def pearl(p, x, y, t):
    for r in (16, 12, 10):
        oval(p, '#28ffec85', x, y, r)
    for r, c in enumerate(('#925378', '#ffc271', '#fff3af', '#a671b0', '#efb6df', '#fff1ed')):
        oval(p, c, x, y, 9-r)
    oval(p, '#ffffff', x-2, y-3, 3)
    box(p, '#87fff7', x+2, y+4, 3, 2)
    for i, (dx, dy) in enumerate(((-12,-8), (9,9), (7,-9))):
        n = round(2+sin(t*4+i*2)*2)
        box(p, WHITE, x+dx-n, y+dy, n*2+1)
        box(p, WHITE, x+dx, y+dy-n, 1, n*2+1)


def crate(p, x, y):
    box(p, INK, x, y, 16, 13)
    box(p, '#a54d27', x+1, y+1, 14, 11)
    box(p, '#f5a544', x+1, y+1, 14, 2)
    box(p, '#ffdd79', x+1, y+1, 14)
    for j in (2, 11):
        box(p, '#ffcb61', x+j, y+2, 2, 9)
        box(p, '#874932', x+j, y+8, 2, 2)
    line(p, '#ffad46', x+4, y+10, x+10, y+3, 1)
    line(p, '#ffad46', x+4, y+3, x+10, y+10, 1)


def sub(p, beat):
    # Brass periscope, rudder and a screw turning behind the hull.
    box(p, INK, -6,-21,5,14)
    box(p, '#ffc836', -5,-20,3,12)
    box(p, INK, -5,-22,10,6)
    box(p, '#ffac22', -5,-21,8,4)
    box(p, '#fff6a7', -4,-21,7)
    box(p, '#54ffff', 3,-21,2,4)
    box(p, INK,-12,-15,21,8)
    box(p, '#da6423',-11,-14,19,7)
    box(p, '#ffdf41',-10,-14,17,4)
    box(p, INK,-33,-3,14,7)
    box(p, '#f48931',-33,-2,12,4)
    h = 4+3*beat
    for d in (-1,1):
        oval(p,INK,-31,d*(h//2+2),3,h//2+1)
        oval(p,'#ef6434',-31,d*(h//2+2),2,h//2)
        box(p,'#ffcf78',-32,d*(h//2+2),2,2)
        poly(p, INK,(-24,0),(-28,13*d),(-22,13*d),(-9,5*d))
        poly(p, '#f95a2c',(-23,0),(-26,11*d),(-22,11*d),(-9,5*d))
    for y,w,h,c in ((1,26,14,INK),(1,24,12,'#b74623'),(-1,24,10,'#f5991a'),
                    (-3,23,8,'#ffcc24'),(-5,20,5,'#ffe441')):
        oval(p,c,0,y,w,h)
    box(p,WHITE,-11,-10,22,2)
    box(p,'#ffcc35',-13,9,28)
    for x in range(-15,17,5):
        box(p,'#8c392a',x,10,1,2)
    for x,r in ((-14,4),(-3,5),(12,9)):
        for j,c in enumerate((INK,'#ae6441','#fff4ad','#184770','#1699b4')):
            oval(p,c,x,0,r-j)
        box(p,'#69ebfc',x-r+3,-r//2+1,r-2,2)
        box(p,'#f9ffff',x-1,-r//2,2,2)
    line(p,'#95faff',10,4,16,-2,2)
    box(p,INK,23,-3,5,7)
    box(p,'#fff68a',24,-2,4,5)
    box(p,'#fffef0',26,-2,2,4)
    box(p,INK,-19,-13,4,7)
    box(p,'#ff5141',-19,-14,4,4)
    box(p,'#ffebd4',-18,-14,2,2)


FINS = {
    0: ('#782834','#ef4925','#ff802d','#ffe17a'),
    1: ('#182454','#3742ba','#488bff','#71eeff'),
    2: ('#8d3f22','#ee8125','#ffcb1d','#fff999'),
    5: ('#7e2157','#db2960','#ff6194','#ffcca5'),
    7: ('#353253','#dc9328','#ffcf19','#ffff9d'),
    10: ('#791e49','#bb3347','#ff7246','#ffe7ac'),
    14: ('#aa4421','#f89323','#ffda3b','#ffffbd'),
}


def fish(p, kind, beat):
    dark, mid, body, lit = FINS[kind]
    fat = kind in (2,7)
    h = 8 if fat else 6
    end = -14+beat
    poly(p,dark,(end,-6),(end+5,-4),(-4,0),(end+4,5),(end,6),(end+1,0))
    poly(p,lit if kind == 1 else body,(end+1,-4),(-6,0),(end+1,4),(end+2,0))
    poly(p,dark,(-6,0),(-5,-h-3),(0,-h-3),(6,-h+2))
    box(p,mid,-4,-h-2,4,3)
    if kind == 10:
        for x in range(-6,6,3):
            line(p,lit,x,0,x-2,-10+beat,2)
            line(p,mid,x,0,x-4,9-beat,2)
    oval(p,dark,1,0,10,h)
    oval(p,mid,1,0,9,h-1)
    oval(p,body,1,-1,9,h-2)
    box(p,lit,-3,1-h,8,1)
    box(p,lit,0,h-2,6)
    if kind in (0,7,10):
        for x in (-5,2):
            hh = h-1-(x<0)
            box(p,dark,x-1,-hh,4,hh*2+1)
            box(p,WHITE if kind!=7 else INK,x,-hh,2,hh*2+1)
    elif kind == 1:
        line(p,dark,-6,1,-1,-2,2)
        box(p,dark,-1,-3,6,2)
        box(p,lit,0,-2,2)
    elif kind == 14:
        for x,y in ((-5,1),(-1,-4),(5,2)):
            box(p,WHITE,x,y,4,3)
    box(p,mid,-3,beat,4,3)
    box(p,lit,-3,beat,3)
    eye(p,6,-1)
    box(p,dark,9,2,2)


def turtle(p, beat):
    for d in (-1,1):
        x = d*12
        y = (13 if d==1 else 10)+beat*2
        poly(p,INK,(x-5,2),(x+5,2),(x+2,y),(x-8,y+3))
        poly(p,'#039578',(x-3,3),(x+4,3),(x,y-1),(x-6,y+2))
        box(p,'#8bdc63',x-2,y-3,3,2)
    for x,y,a,b in ((-2,2,21,8),(20,0,9,7)):
        oval(p,INK,x,y,a,b)
        oval(p,'#8bc740',x,y,a-1,b-1)
        oval(p,'#ffdc74',x,y+3,a-3,2)
    oval(p,'#b3ee55',20,-2,7,3)
    eye(p,23,-2,3)
    box(p,INK,25,2,4)
    oval(p,INK,-3,-2,18,11)
    oval(p,'#146751',-3,-2,16,10)
    for x,y in ((-12,-5),(-2,-8),(7,-5),(-8,1),(2,1)):
        oval(p,'#3bad48',x,y,4,3)
        box(p,'#b2ec4b',x-2,y-3,5)
    box(p,'#fff491',-19,5,32,2)
    box(p,INK,-18,7,31)


def manta(p, beat):
    line(p,INK,-36,3+beat*2,-9,0,2)
    for d in (1,-1):
        h = d*(20-3*beat)
        poly(p,INK,(-15,0),(-13,h),(-10,h),(18,0))
        poly(p,'#7297ef',(-13,0),(-12,h-d*3),(15,0))
    oval(p,INK,2,0,22,8)
    oval(p,'#b1fafe',2,0,21,7)
    oval(p,'#4154b2',2,-2,20,5)
    for x in range(-13,11,5):
        box(p,'#72fff1',x,-4 if x%2 else -2,2,2)
    eye(p,15,-2,3)
    line(p,'#5885dc',18,2,27,-1,3)


def whale(p, kind, beat):
    blue, glow = {11:('#192540','#8eb3c6'),13:('#3169a5','#69bfda'),
                  15:('#5537a6','#ed9efd')}[kind]
    poly(p,blue,(-18,-1),(-39,-10+beat*2),(-35,0),(-39,10+beat*2))
    poly(p,INK,(-10,-3),(-8,-20),(-3,-19),(6,-4))
    oval(p,INK,2,0,30,13)
    oval(p,blue,2,0,29,12)
    oval(p,'#c4eced',6,6,24,6)
    oval(p,blue,-2,0,25,6)
    oval(p,WHITE,10,-4,6,3)
    poly(p,blue,(-7,2),(8,3),(-7,17+beat),(-12,17+beat))
    eye(p,21,-3)
    box(p,INK,20,3,12)
    box(p,glow,-9,-11,22)
    if kind != 11:
        for j in range(16):
            box(p,glow,-19+(j*7)%25,-7+(j*13)%10,2,2)


def image(w,h):
    img = QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    return img


@lru_cache(112)
def swimmer(kind, frame=0, cargo=False):
    img = image(84,56)
    p = QPainter(img)
    p.translate(42,29)
    beat = (0,1,2,1)[frame]
    if kind == -1:
        sub(p,beat)
    elif kind in FINS:
        fish(p,kind,beat)
    elif kind in (3,8,12):
        c,lit = {3:('#ed62ba','#ffbcdf'),8:('#e35446','#ff9d69'),
                 12:('#39b9e4','#96fffd')}[kind]
        for i in range(-8,10,4):
            for j in range(7):
                x = i+round(2*sin(frame*1.57+j+i))
                box(p,lit if i else c,x,2+j*2,2,3)
        oval(p,c,0,-3,10+beat,8)
        oval(p,lit,-1,-6,7,4)
        box(p,WHITE,-6,-8,6,2)
        if kind == 8:
            eye(p,-4,-2)
            eye(p,4,-2)
        else:
            box(p,lit,-10-beat,2,21+2*beat,2)
    elif kind == 4:
        poly(p,'#ffa223',(-17+beat,-6),(-5,0),(-17+beat,6))
        for i in range(-8,10,4):
            for d in (-1,1):
                line(p,'#ffd564',i,0,i,(13-abs(i)//2)*d,2)
        oval(p,'#9d4c2f',0,0,12,10)
        oval(p,'#ffbd18',0,0,11,9)
        oval(p,'#fff1b2',0,4,10,5)
        for x,y in ((-6,-3),(-3,-6),(1,-4),(-1,0)):
            box(p,'#d76520',x,y,2,2)
        oval(p,'#ff8b2c',-6,2,3,2+beat)
        eye(p,6,-3,3)
        box(p,'#ff783a',10,1,4,3)
    elif kind == 6:
        turtle(p,beat)
    elif kind == 9:
        manta(p,beat)
    else:
        whale(p,kind,beat)
    if cargo:
        crate(p,-10,-23 if kind==6 else -18)
    p.end()
    return img


def icon():
    img = image(64,64)
    p = QPainter(img)
    oval(p,INK,31,31,31)
    oval(p,'#1483a1',31,31,29)
    p.translate(34,33)
    p.scale(1.75,1.75)
    fish(p,0,1)
    p.end()
    return img.scaled(128,128)
