"""The east skyline. Heights and scroll positions are measured up from the road."""
from functools import lru_cache
from math import cos, sin, pi
from random import Random

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPainter

from art import box as b, line, poly, glow, truck, worker

W, STORY, STREET, ROOF = 90, 45, 24, 74
INK = '#10192f'
NIGHT = '#192844'
DARK = '#293e5d'
STEEL = '#506786'
LIGHT = '#89a5b8'
SILVER = '#c5dfe2'
CREAM = '#fff2ba'
GOLD = '#ffcc44'
YELLOW = '#ffe680'
AMBER = '#e58722'
RUST = '#9f4829'
RED = '#ee5439'
TEAL = '#3dc9c1'
ICE = '#acfff1'


def length(game):
    return STREET + STORY * game.floors + ROOF


def mix(a, z, f):
    f = min(max(f, 0), 1)
    return '#' + ''.join('%02x' % round(int(a[i:i+2], 16) * (1-f) + int(z[i:i+2], 16)*f)
                         for i in (1, 3, 5))


def layer(w, h):
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    return img, QPainter(img)


def disc(p, x, y, r, c):
    for j in range(-r, r+1):
        w = int((r*r+r-j*j)**0.5)
        b(p, x-w, y+j, w*2+1, 1, c)


@lru_cache(24)
def horizon(day):
    """Paint sky from the valley to the star belt once per lighting change."""
    h = 1140
    im, p = layer(W, h)
    rng = Random(17)
    colors = ((0,'#fdf1b2','#725281'), (140,'#9af5ef','#434373'),
              (300,'#42bde6','#222957'), (500,'#2183ce','#171e46'),
              (750,'#344684','#120f30'), (1000,'#161637','#100e29'))
    y = 0
    c = mix(colors[0][1], colors[0][2], 1-day)
    for end, light, dark in colors[1:]:
        to = mix(dark, light, day)
        for i in range(y, end, 4):
            b(p, 0, h-i-4, W, 4, mix(c, to, (i-y)/(end-y)))
        c, y = to, end
    b(p, 0, 0, W, h-y, c)
    for _ in range(600):
        x, y = rng.randrange(W), rng.randrange(h)
        if y > 420 + (1-day)*605 + rng.randrange(-120, 70):
            continue
        b(p, x, y, 1, 1, rng.choice(('#75a7db', '#b5e6ff', '#ffffff', '#5e76aa')))
    for j, (base, light, dark) in enumerate(((125,'#67c3c9','#282e56'), (85,'#3997a4','#192646'),
                                             (55,'#20727e','#141b33'))):
        c = mix(dark, light, day)
        for x in range(W):
            y = h-base+int(12*sin(x/13+j*3)+4*cos(x/7)+rng.random()*4)
            b(p, x, y, 1, h-y, c)
            if j and x%4 == 0:
                tall = rng.randrange(4, 17)
                poly(p, [(x-3,y+4),(x,y-tall),(x+3,y+4)], c)
    p.end()
    return im


@lru_cache(96)
def cloud(seed, day):
    im, p = layer(55, 21)
    rng = Random(seed)
    hi, lo = mix('#73649a','#fffeed',day), mix('#494a7f','#b3edff',day)
    for i in range(7):
        r = rng.randrange(3, 6) + (3 if i in (2,3) else 0)
        disc(p, 6+i*6, 16-r, r, hi)
    b(p, 1, 14, 48, 3, lo)
    b(p, 6, 12, 10, 2, lo)
    b(p, 12, 10, 8, 2, lo)
    b(p, 19, 13, 8, 1, lo)
    b(p, 36, 13, 12, 1, lo)
    b(p, 40, 17, 15, 1, lo)
    b(p, 5, 19, 25, 1, lo)
    p.end()
    return im


def sky(p, ground, height, t, day):
    day = round(day*10)/10
    sky_img = horizon(day)
    # Tile only the topmost star field above the stratosphere.
    start = ground-sky_img.height()
    if start > 0:
        for y in range((start-1) % 140, min(start,height)+139, 140):
            p.drawImage(0, y-139, sky_img, 0, 0, W, 140)
    if start < height:
        p.drawImage(0, start, sky_img)
    if ground < 700:
        y = max(14, min(ground-310, 40))
        glow(p, 18, y, 22, '#ffe995' if day > .4 else '#b1ddff')
        disc(p, 18, y, 8, '#fffabf' if day > .4 else '#def9ff')
        if day <= .4:
            disc(p, 21, y-2, 6, '#262e5d')
    for i in range(10):
        y = ground-95-i*55
        if -22 <= y < height:
            x = int((t*(.9+(i%3)*.45)+67*i+14)%160)-55
            p.drawImage(x, y, cloud(i%6, day))
    if ground > 650:
        y = ground-970 + round(6*sin(.32*t))
        if -15 <= y < height+15:
            satellite(p, round((t*2+71)%150)-30, y, t)
        y = ground-794
        if -30 < y < height+30:
            disc(p, 24, y, 17, '#e98d8c')
            for dy, w, color in ((-13,11,'#ffd195'),(-10,14,'#ffbc88'),(6,15,'#cd617f'),(10,13,'#b75982')):
                b(p, 24-w, y+dy, w*2, 3, color)
            line(p, -1, y+13, 48, y-4, '#ffd8c3')
            line(p, 3, y+13, 49, y-3, '#ffcdac')
    if ground-340 < height:
        for i in range(3):
            x = int(t*3+i*8)%180-10
            y = ground-325+4*(i%2)+int(sin(t+i)*3)
            dy = round(sin(t*6+i)*1.5)
            for dx in (-2, 2):
                line(p, x, y, x+dx, y+dy, DARK)


def satellite(p,x,y,t):
    b(p,x-16,y,33,2,LIGHT)
    for dx in (-22,8):
        b(p,x+dx,y-5,14,11,SILVER)
        for i in range(3):
            for j in range(2):
                b(p,x+dx+1+4*i,y-4+j*5,4,4,'#3563cf')
                b(p,x+dx+1+4*i,y-4+j*5,1,4,'#5ba0ff')
    b(p,x-5,y-4,11,12,AMBER)
    b(p,x-3,y-4,4,12,GOLD)
    b(p,x-6,y-5,13,3,LIGHT)
    b(p,x-6,y+6,13,2,LIGHT)
    line(p,x-4,y-9,x+4,y-9,SILVER)
    b(p,x-2,y-8,5,3,SILVER)
    b(p,x,y-12,1,4,LIGHT)
    if int(t*2)%2:
        b(p,x-1,y-13,3,2,RED)


def rail(p, x, y, w, color=AMBER):
    b(p, x, y-7, w, 1, color)
    b(p, x, y-4, w, 1, color)
    for xx in range(x, x+w, 6):
        b(p, xx, y-7, 1, 7, color)


def girder(p, x, y, w):
    b(p, x, y, w, 6, INK)
    b(p, x+1, y+1, w-2, 1, SILVER)
    b(p, x+1, y+2, w-2, 1, STEEL)
    b(p, x+2, y+4, w-4, 1, DARK)
    for i in range(x+3,x+w-2,8):
        b(p, i, y+3, 1, 1, LIGHT)


def hazard(p, x, y, w):
    b(p, x, y, w, 3, INK)
    for i in range(x,x+w-3,5):
        for j in range(3):
            b(p, i+2-j, y+j, 2, 1, GOLD)


def pipe(p, x, y, h, colors=(STEEL,SILVER,LIGHT), step=21):
    b(p,x,y,5,h,INK)
    for j, c in enumerate(colors):
        b(p,x+1+j,y,1,h,c)
    for i in range(y+2,y+h-2,step):
        b(p,x-1,i,7,3,INK)
        b(p,x,i,5,1,LIGHT)
        b(p,x,i+1,5,1,DARK)


def lamp(p, x, y):
    b(p,x-4,y-1,9,4,INK)
    b(p,x-3,y,7,2,GOLD)
    b(p,x-2,y,5,1,CREAM)
    glow(p,x,y+2,15,'#8effb82b')


def crate(p, x, y, cool=False):
    base, mid, rim = ('#2b5573','#408db6','#92e0de') if cool else ('#854034','#c57332','#ffbd5e')
    b(p,x,y,11,10,INK)
    b(p,x+1,y+1,9,8,mid)
    b(p,x+2,y+2,7,6,base)
    for xx in (2, 7):
        b(p,x+xx,y+3,2,4,mid)
    b(p,x+1,y+1,9,1,rim)
    b(p,x+1,y+2,1,6,rim)
    b(p,x+4,y+3,3,2,CREAM)


def panel(p, x, y):
    b(p,x,y,11,17,INK)
    b(p,x+1,y+1,9,15,STEEL)
    b(p,x+1,y+1,9,1,LIGHT)
    b(p,x+2,y+3,7,5,NIGHT)
    b(p,x+3,y+4,5,2,TEAL)
    b(p,x+3,y+4,2,1,ICE)
    for i,c in enumerate((RED, GOLD, ICE)):
        b(p,x+2+i*3,y+9,1,2,c)
    b(p,x+3,y+13,5,2,DARK)


def warehouse(p):
    # Roll-up loading bay and striped dispatch office.
    b(p,12,6,39,33,STEEL)
    b(p,14,8,35,31,INK)
    for i in range(9, 20, 3):
        b(p,14,i,35,2,DARK)
        b(p,14,i,35,1,LIGHT)
    hazard(p,14,20,35)
    crate(p,15,29)
    crate(p,26,29,True)
    crate(p,18,19)
    b(p,52,11,26,28,'#9b4030')
    b(p,54,14,22,18,INK)
    for i in range(3):
        b(p,55+7*i,15,6,16,'#ffac4e')
        b(p,55+7*i,18,6,9,'#ffe681')
        b(p,56+7*i,24,4,6,'#cf5c33')
    b(p,51,31,28,2,AMBER)
    glow(p,65,22,16,'#74ff9425')
    for j in range(7):
        x = 51+j*4
        b(p,x,7,4,10,RED if j%2==0 else CREAM)
        b(p,x,15,4,3,RUST if j%2==0 else '#efaa68')
        b(p,x,7,4,2,'#ff9876' if j%2==0 else '#fff9e0')
    lamp(p,32,4)


def shelves(p):
    b(p,10,0,68,39,'#482e3d')
    for x in (13, 51):
        b(p,x,5,26,34,'#352137')
        for y in (5, 16, 27):
            if x == 51 and y == 27:
                break
            for j in range(2):
                if not (j and y == 5 and x == 13):
                    crate(p,x+2+j*11,y+1,(x+y+j)%3==0)
            b(p,x,y+11,26,1,AMBER)
        for xx in (x, x+25):
            b(p,xx,4,1,35,GOLD)
    b(p,41,0,7,39,INK)
    b(p,42,0,1,39,STEEL)
    b(p,46,0,1,39,STEEL)
    crate(p,65,29,True)
    lamp(p,24,2)
    lamp(p,66,2)


def furnace(p):
    b(p,9,0,72,39,'#472338')
    for y in range(0,38,4):
        for x in range(10-(y%8),76,8):
            b(p,x,y,7,3,'#552a35')
    for x in (12, 18, 64, 70):
        pipe(p,x,0,39,(RUST,'#f69a55','#c5683f'),15)
    pipe(p,35,0,13)
    b(p,22,6,33,27,INK)
    b(p,24,7,29,25,STEEL)
    b(p,26,9,25,24,DARK)
    b(p,28,11,21,20,INK)
    b(p,23,7,31,1,LIGHT)
    hazard(p,27,5,23)
    b(p,24,31,29,3,RUST)
    for x in (25,50):
        for y in (11,17,23,29):
            b(p,x,y,1,1,SILVER)
    panel(p,64,22)


def gantry(p):
    b(p,16,0,55,5,INK)
    b(p,17,2,53,1,LIGHT)
    for x in (19, 63):
        b(p,x,3,6,28,STEEL)
        b(p,x+1,4,2,26,LIGHT)
        b(p,x+4,4,1,26,DARK)
    b(p,26,4,35,9,INK)
    b(p,28,5,31,7,AMBER)
    b(p,29,6,29,3,GOLD)
    for x in (31, 54):
        b(p,x,7,3,3,RUST)
        b(p,x,7,2,2,SILVER)
    lamp(p,13,5)
    lamp(p,76,5)


def cables(p,x,y,w,height):
    for dx in range(w):
        dy = round(4*height*dx*(w-dx)/(w*w))
        b(p,x+dx,y+dy,1,2,INK)
        if dx%8 == 0:
            b(p,x+dx,y+dy,1,2,STEEL)


def lab(p):
    for x in (16, 54):
        pipe(p,x+7,0,39)
        b(p,x,5,20,32,INK)
        b(p,x+1,6,18,30,LIGHT)
        b(p,x+1,8,18,27,STEEL)
        b(p,x+2,10,16,22,'#164051')
        b(p,x+3,12,14,19,'#147679')
        b(p,x+3,21,14,10,'#1fb79a')
        b(p,x+3,21,14,1,ICE)
        b(p,x+4,12,2,18,TEAL)
        b(p,x+5,13,1,11,ICE)
        b(p,x+4,7,12,1,NIGHT)
    panel(p,39,22)


def garden(p):
    rng = Random(7)
    for x in (13,47):
        b(p,x,3,29,36,'#103443')
        b(p,x+2,3,25,33,'#21504c')
        b(p,x+2,3,25,1,'#8fef8e')
        for y in (19,35):
            b(p,x,y,29,4,INK)
            b(p,x,y,29,1,TEAL)
            b(p,x+2,y+2,25,1,STEEL)
            for i in range(4):
                xx = x+4+i*7
                h = rng.randrange(7,12)
                b(p,xx,y-h,1,h,'#63bc4d')
                for dy,dx in ((4,1),(6,-1),(8,1)):
                    b(p,xx+dx*2-1,y-dy,3,3,'#47a150')
                    b(p,xx+dx*2-1,y-dy,3,1,'#9eeb63')
                b(p,xx-1,y-h-1,3,3,RED if i%2 else GOLD)
                b(p,xx-1,y-h-1,2,1,CREAM)
        lamp(p,x+14,2)


def observatory(p):
    # A window overlooking the planet.
    rng = Random(2)
    b(p,11,0,68,37,'#14122f')
    for i in range(55):
        b(p,rng.randrange(11,78),rng.randrange(33),1,1,LIGHT)
    for x in range(11,79):
        y = 17+round((x-43)**2/112)
        b(p,x,y,1,38-y,'#315fcc')
        b(p,x,y,1,3,'#53c4f6')
        b(p,x,y,1,1,ICE)
    for i in range(17):
        b(p,rng.randrange(24,57),rng.randrange(23,34),rng.randrange(5,12),1,'#a8ecff')
    for x in (27,60):
        b(p,x,0,4,38,INK)
        b(p,x,0,2,38,STEEL)
    b(p,10,31,68,8,DARK)
    b(p,11,30,67,1,SILVER)
    for i in range(7):
        b(p,12+9*i,33,7,3,NIGHT)
        b(p,13+9*i,34,2,1,GOLD if i%2 else TEAL)
    panel(p,54,22)


def crystal(p,x,y):
    glow(p,x,y,16,'#fb61ff')
    poly(p,[(x,y-7),(x+6,y-2),(x+4,y+3),(x,y+7),(x-5,y+2),(x-5,y-2)],'#9a41ee')
    poly(p,[(x,y-7),(x+3,y-2),(x,y+7),(x-3,y-2)],'#ff81fa')
    poly(p,[(x,y-7),(x-2,y-2),(x-5,y-2)],'#fff3ff')
    b(p,x-4,y-2,9,1,'#ffdbff')


def vault(p):
    b(p,11,0,68,39,'#311a47')
    pipe(p,12,0,39)
    pipe(p,73,0,39)
    for x in (27,45,63):
        b(p,x-7,0,15,39,INK)
        b(p,x-6,7,13,24,'#4a2965')
        for y in (3,31):
            b(p,x-6,y,13,4,STEEL)
            b(p,x-5,y+1,11,2,'#ec68ff')
    panel(p,66,22)


@lru_cache(16)
def story(kind):
    im,p = layer(W, STORY)
    b(p,7,0,76,40,INK)
    b(p,9,0,72,39,NIGHT)
    for x in range(11,80,12):
        b(p,x,2,10,35,DARK)
        b(p,x+1,3,8,33,'#243854')
        if kind in (3,4,5):
            for y in (6,14):
                b(p,x+1,y,8,7,'#376780')
                b(p,x+1,y,8,1,'#4592a0')
                b(p,x+2,y+1,2,6,'#40839a')
    if kind == 0:
        warehouse(p)
    elif kind == 1:
        shelves(p)
    elif kind == 2:
        furnace(p)
    elif kind == 3:
        cables(p,36,0,42,16)
        gantry(p)
    elif kind == 4:
        cables(p,10,0,23,7)
        cables(p,46,0,32,9)
        cables(p,50,0,26,6)
        lamp(p,43,3)
        panel(p,71,22)
    elif kind == 5:
        lab(p)
    elif kind == 6:
        cables(p,41,0,31,14)
        pipe(p,40,0,38)
        panel(p,63,22)
        lamp(p,53,5)
    elif kind == 7:
        garden(p)
    elif kind == 8:
        observatory(p)
    elif kind == 9:
        vault(p)
    for x in (6,79):
        b(p,x,0,5,39,INK)
        b(p,x+1,0,3,39,STEEL)
        b(p,x+1,0,1,39,LIGHT)
        for y in (1,35):
            b(p,x-1,y,7,3,DARK)
            b(p,x,y,4,1,SILVER)
    if kind:
        x = 0 if kind%2 == 0 else 85
        colors = (RUST, '#ffbc78', '#d46946') if kind%2 else (STEEL,SILVER,LIGHT)
        pipe(p,x,4,35,colors)
        # Return both ends of the pipe into the building.
        for y in (2,35):
            elbow = 2 if x == 0 else 81
            b(p,elbow,y,7,5,INK)
            for j,c in enumerate(colors):
                b(p,elbow,y+j+1,7,1,c)
    # Side lighting spills onto the edge of the steelwork.
    if kind in (1,2,3,4,5):
        light = ('', '#72e97134','#9eff6325','#438dcaff','#4889ffff','#46a2ff9a')[kind]
        for x in (20,68):
            glow(p,x,21,24,light)
    girder(p,4,39,82)
    hazard(p,5 if kind%2 else 72,41,14)
    p.end()
    return im


def belt(p, x, y, w, t):
    b(p,x,y,w,6,INK)
    b(p,x+1,y+1,w-2,4,STEEL)
    for dx in range(3,w-2,5):
        b(p,x+dx-1,y+1,3,3,NIGHT)
        b(p,x+dx,y+2,1,1,LIGHT)
    for dx in range(int(t*9)%5,w-1,5):
        b(p,x+dx,y,3,1,SILVER)
    for dx in range(x+5,x+w,18):
        b(p,dx,y+6,3,39-y-6,DARK)


def press(p,t):
    belt(p,14,29,61,t)
    for i in range(3):
        x = 15+(int(t*8)+i*18)%54
        if x < 44:
            b(p,x,24,7,5,RUST)
            b(p,x+1,23,5,5,RED)
            b(p,x+2,23,3,2,YELLOW)
            glow(p,x+3,25,10,'#79ff8b12')
        else:
            b(p,x,26,7,3,LIGHT)
            b(p,x+1,25,5,2,CREAM)
    dy = int(max(0,cos(t*2*pi/2.25))*7)
    b(p,37,13,13,2+dy,STEEL)
    b(p,39,13,4,2+dy,SILVER)
    b(p,34,15+dy,19,5,INK)
    hazard(p,35,16+dy,18)
    if dy>=6:
        glow(p,43,26,11,'#ffac2a')
        for i in range(5):
            b(p,30+i*6,22-int(t*16+i)%4,1,1,YELLOW)


def arm(p,x,y,ex,ey):
    # Elbow-out inverse kinematics keeps the two links the same length.
    dx, dy = ex-x, ey-y
    k = max(0, 13**2/(dx*dx+dy*dy)-.25)**.5
    if dx < 0:
        k = -k
    elbow_x = round((x+ex)/2 + dy*k)
    elbow_y = round((y+ey)/2 - dx*k)
    for x0,y0,x1,y1 in ((x,y,elbow_x,elbow_y),(elbow_x,elbow_y,ex,ey)):
        for radius,color in ((3,INK),(2,AMBER),(1,GOLD)):
            for i in range(-radius,radius+1):
                line(p,x0+i,y0,x1+i,y1,color)
                line(p,x0,y0+i,x1,y1+i,color)
        disc(p,x0,y0,4,INK)
        disc(p,x0,y0,3,STEEL)
        disc(p,x0,y0,2,SILVER)
        disc(p,x0,y0,1,NIGHT)
    b(p,ex-2,ey-1,5,5,INK)
    b(p,ex-1,ey,3,2,LIGHT)
    b(p,ex,ey+4,1,2,SILVER)


def assembly(p,t):
    belt(p,15,31,52,t)
    for i in range(3):
        x = 16+(int(t*8)+i*16)%48
        b(p,x,27,6,4,INK)
        b(p,x+1,27,4,3,TEAL)
        b(p,x+1,26,4,1,ICE)
    for i,x in enumerate((18,63)):
        b(p,x-4,23,9,8,INK)
        b(p,x-3,24,7,5,AMBER)
        f = t*pi+i*1.7
        ex, ey = x+(1-2*i)*(17+round(3*sin(f))), 18+round(2*cos(f))
        arm(p,x,22,ex,ey)
        if ey >= 19:
            glow(p,ex,ey+6,15,'#b387ffff')
            for j in range(5):
                b(p,ex-5+(int(t*16)+j*7)%11,ey+5-(j*3+int(t*32))%6,1,1,ICE)


def smelt(p,t):
    b(p,29,13,19,18,'#ba2a23')
    for i in range(9):
        x = 30+i*2
        h = int(11+sin(i*17+t*8)*3+cos(i*5+t*13)*2)
        b(p,x,31-h,2,h,'#ff7217')
        b(p,x,34-h,2,h-3,'#ffcb23')
        b(p,x,39-h,2,max(h-8,1),CREAM)
    for x in range(30,48,4):
        b(p,x,12,2,11,'#76222a')
    glow(p,38,25,24,'#ff7a12')
    b(p,24,30,29,2,AMBER)
    b(p,27,30,23,1,YELLOW)
    b(p,37,30,5,7,'#ff7921')
    b(p,38,30,3,7,CREAM)
    b(p,13,34,51,5,INK)
    b(p,15,35,47,3,'#ff8521')
    for i in range(8):
        b(p,16+int(i*5+t*10)%41,35+i%2,5,1,YELLOW)
        b(p,25+i*4+round(sin(i+t*2)*2),33-(i+int(t*12))%14,1,1,CREAM)
    rail(p,11,39,14)
    rail(p,48,39,15)


def machinery(p,kind,t):
    if kind == 1:
        y = round(15 + 12*sin(t*.9))
        crate(p,39,y)
        b(p,38,y+10,13,1,GOLD)
    elif kind == 2:
        smelt(p,t)
    elif kind == 3:
        press(p,t)
    elif kind == 4:
        assembly(p,t)
    elif kind == 5:
        for x in (16,54):
            for i in range(7):
                b(p,x+7+(i*7)%8,30-int(t*5+i*5+x)%17,1,1,ICE)
            glow(p,x+10,23,13,TEAL)
    elif kind == 6:
        for x in (24,48):
            disc(p,x,21,12,INK)
            disc(p,x,21,10,LIGHT)
            disc(p,x,21,9,NIGHT)
            for i in range(6):
                angle = t*4+i*pi/3
                poly(p,[(x,21),
                        (x+9*cos(angle),21+9*sin(angle)),
                        (x+8*cos(angle+.6),21+8*sin(angle+.6))],TEAL)
            disc(p,x,21,3,SILVER)
            disc(p,x,21,1,INK)
    elif kind == 7:
        for i in range(4):
            b(p,20+i*15,5+int(t*7+i*9)%12,1,2,ICE)
    elif kind == 8:
        for i in range(3):
            b(p,16+i*22,32,3,1,TEAL if int(t*2+i)%3 else GOLD)
    elif kind == 9:
        for x in (27,45,63):
            crystal(p,x,19+round(sin(t*3+x)*2))


@lru_cache(1)
def road():
    im,p = layer(W, STREET)
    b(p,0,0,W,STREET,DARK)
    b(p,0,0,W,2,LIGHT)
    b(p,0,2,W,1,INK)
    for i in range(0,W,13):
        b(p,i,9,7,1,YELLOW)
    b(p,0,16,W,2,STEEL)
    b(p,0,18,W,6,INK)
    for x in range(0,W,8):
        b(p,x,19,7,4,DARK)
        b(p,x,19,7,1,LIGHT)
        b(p,x+1,21,1,1,STEEL)
    for x in (2,78):
        b(p,x,2,10,4,INK)
        hazard(p,x,2,10)
    p.end()
    return im


def traffic(p,t):
    p.drawImage(0,0,road())
    cycle = t%20
    if 5 <= cycle <= 14:
        x = max(40, 40+16*(cycle-10)) if cycle >= 9 else -15+55*(cycle-5)/4
        truck(p,x,14,cycle<10)
        if 9 < cycle < 10:
            glow(p, x-6, 4, 11, '#ffce46')


@lru_cache(1)
def crane():
    im,p = layer(W, ROOF+1)
    # Chimneys
    for x,top in ((10,35),(20,44)):
        b(p,x,top,8,35,INK)
        for y in range(top+1,68,6):
            c = (RED,'#ff9570',RUST) if (y-top-1)%12 else (LIGHT,SILVER,STEEL)
            b(p,x+1,y,6,6,c[0])
            b(p,x+2,y,2,6,c[1])
            b(p,x+5,y,2,6,c[2])
        b(p,x-1,top-2,10,4,INK)
        b(p,x,top-1,8,2,STEEL)
        b(p,x+1,top-1,4,1,SILVER)
    # Crane tower, truss, cab and counterweight
    for x in (59,68):
        b(p,x,17,3,51,RUST)
        b(p,x,17,2,51,GOLD)
    for i in range(5):
        y = 20+i*10
        line(p,61,y,68,y+9,AMBER)
        line(p,61,y+1,68,y+10,GOLD)
        line(p,68,y,61,y+9,RUST)
        b(p,61,y,7,1,GOLD)
    line(p,6,17,63,4,DARK)
    line(p,28,17,63,4,DARK)
    line(p,84,17,63,4,DARK)
    line(p,59,17,63,4,RUST)
    line(p,68,17,63,4,RUST)
    b(p,62,5,2,12,AMBER)
    b(p,61,5,1,12,GOLD)
    b(p,3,16,84,2,AMBER)
    b(p,3,16,84,1,YELLOW)
    for x in range(4,84,8):
        line(p,x,22,x+4,17,RUST)
        line(p,x+4,17,x+8,22,AMBER)
        line(p,x+3,17,x+7,22,GOLD)
    b(p,2,22,86,3,RUST)
    b(p,2,22,86,2,GOLD)
    b(p,74,24,12,9,INK)
    b(p,75,25,10,7,STEEL)
    hazard(p,74,29,12)
    b(p,51,24,16,12,INK)
    b(p,52,25,14,10,GOLD)
    b(p,53,26,8,6,NIGHT)
    b(p,54,27,6,4,'#378ca3')
    b(p,54,27,3,2,ICE)
    b(p,63,26,2,6,AMBER)
    b(p,50,35,21,2,INK)
    b(p,51,35,19,1,STEEL)
    p.end()
    return im


def lift(p,t,build):
    p.drawImage(0,0,crane())
    if int(t*2)%2:
        glow(p,62,4,6,RED)
        b(p,61,3,3,2,RED)
    for x,y in ((13,34),(23,43)):
        for j in range(5):
            f = (t*.25+j/5)%1
            disc(p,x+round(f*f*14),y-round(f*31),1+round(f*5),
                 ('#cae7f6ff','#9af5f8ff','#76ffffff','#40ffffff','#22ffffff')[int(f*5)])
    # Trolley lifts the crate clear of the frame before traversing.
    f = t*pi/7
    x = 40 + round(8*sin(f))
    y = 34+round((15-13*build)*max(0,cos(f))**3)
    b(p,x-4,23,9,4,INK)
    hazard(p,x-4,23,9)
    for xx in (x-1,x+1):
        line(p,xx,27,xx,y,DARK)
        line(p,x,y,xx+(xx-x)*3,y+4,DARK)
    if 60 <= t%300 < 75:
        crystal(p,x,y+9)
        for i in range(6):
            b(p,x-8+(i*7)%17,y+15-int(t*5+i*3)%15,1,1,ICE)
    else:
        crate(p,x-5,y+4)
    for x in (30,52,76):
        h = 4+round(build*9)
        b(p,x,68-h,3,h,DARK)
        b(p,x,68-h,1,h,LIGHT)
    if build > .68:
        girder(p,28,68-h,51)
    rail(p,5,68,24)
    rail(p,55,68,29)
    girder(p,3,68,84)
    hazard(p,57,70,17)


@lru_cache(1)
def rocket():
    im,p = layer(30,54)
    for x in (2,21):
        poly(p,[(x,35),(x+3,27),(x+7,33),(x+7,52),(x,52)],'#92233e')
        b(p,x+1,36,5,14,RED)
        b(p,x+2,34,2,13,'#ff9c70')
        b(p,x,49,7,3,STEEL)
    b(p,9,13,12,34,LIGHT)
    b(p,10,13,9,34,SILVER)
    b(p,12,13,5,34,'#fcfff1')
    b(p,9,37,12,5,RED)
    b(p,11,37,4,5,'#ff9568')
    poly(p,[(9,14),(9,10),(14,0),(16,0),(21,10),(21,14)],RED)
    line(p,14,3,11,11,'#ffcea3')
    disc(p,15,20,5,DARK)
    disc(p,15,20,4,TEAL)
    disc(p,15,20,3,'#2885b2')
    b(p,13,18,3,2,ICE)
    b(p,9,46,12,3,DARK)
    b(p,11,49,8,2,STEEL)
    b(p,10,51,10,2,AMBER)
    return im


def launchpad(p,t):
    for x in (9,70):
        pipe(p,x,17,51)
        pipe(p,x+6,24,44,(RUST,'#ff9965',RED))
        for y in (29,44,59):
            girder(p,x-2,y,15)
        b(p,x+1,15,3,2,RED)
        if int(t*2)%2:
            glow(p,x+2,16,7,RED)
    girder(p,3,68,84)
    hazard(p,31,69,27)
    phase = t%300-60
    y = 14
    if 0 <= phase < 15:
        y -= round(max(0,phase-2)**2*1.8)
        for x in (35,45,54):
            h = round(6 + sin(t*22+x)*3 + min(phase*3,8))
            glow(p,x,62+y,17,'#ff9215')
            poly(p,[(x-4,50+y),(x,50+y+h),(x+4,50+y)],RED)
            poly(p,[(x-2,50+y),(x,48+y+h),(x+3,50+y)],YELLOW)
        for i in range(18):
            f = (phase*.6+i*.17)%1
            x = 45 + int(f*45)*(1-2*(i%2))
            disc(p,x,65-round(9*f),2+round(f*5),'#a3dfedff')
    p.drawImage(30,y,rocket())


KINDS = ('Dispatch', 'Storage', 'Smelter', 'Press', 'Assembly', 'Refinery',
         'Turbines', 'Greenhouse', 'Observatory', 'Crystal vault')


def _kind(floor):
    return 0 if floor == 1 else 1+(floor-2)%(len(KINDS)-1)


def floor_name(floor):
    return KINDS[_kind(floor)]


def stations(game):
    # Assign the first specialists to their signature floors. Further hires
    # service new levels from the top down so the skyline always has a crew.
    occupied = {}
    for i in range(1,len(game.workers),2):
        focus = game.workers[i].focus
        floor = {'Smelt':3, 'Trade':1, 'Build':game.floors}[focus]
        if floor in occupied:
            floor = game.floors
            while floor in occupied:
                floor -= 1
        occupied[floor] = i
    return occupied


def operator(p, kind, t, index, resting):
    x = (45,59,58,70,66,32,56,44,46,60)[kind]
    moving = kind in (0,1) and not resting
    phase = t*.55 + index
    if moving:
        x += round(9*sin(phase))
    pose = 'sit' if resting else ('walk' if moving else 'work')
    worker(p,x,39,index,t,pose,cos(phase)<0 if moving else kind in (3,4))
    return x


def draw(p,height,offset,game,t,daylight):
    """Paint visible floors and return worker targets in viewport coordinates."""
    height = round(height)
    ground = height + round(offset)
    p.save()
    p.setClipRect(0,0,W,height,Qt.ClipOperation.IntersectClip)
    sky(p,ground,height,t,daylight)
    roof = ground-length(game)
    if roof+ROOF > 0:
        p.save()
        p.translate(0,roof)
        if game.floors < 20:
            lift(p,t,game.build)
        else:
            launchpad(p,t)
        p.restore()
    hits = []
    crew = stations(game)
    low = max(1,(ground-height-STREET)//STORY+1)
    high = min(game.floors,(ground-STREET+STORY-1)//STORY)
    for n in range(low, high+1):
        y = ground - STREET - STORY*n
        p.save()
        p.translate(0,y)
        kind = _kind(n)
        p.drawImage(0,0,story(kind))
        machinery(p,kind,t+n*2)
        if n in crew:
            i = crew[n]
            x = operator(p,kind,t,i,game.resting(i))
            hits.append((i,x,y+31))
        p.restore()
    if ground-STREET < height:
        p.save()
        p.translate(0,ground-STREET)
        traffic(p,t)
        p.restore()
    p.restore()
    return hits
