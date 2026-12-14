"""Under the pier. All coordinates are in logical pixels from the top of the water."""
from functools import lru_cache
from math import cos, sin
from random import Random

from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QColor, QImage, QPainter, QLinearGradient, QPolygon


from game import ROUTES
from sprites import box as _r, line as _line, oval, bubble, poly, swimmer, pearl, WHITE


def _rock(p, x, y, w, h, palette):
    dark, base, mid, top = palette
    _r(p, dark, x, y+4, w, h-4)
    _r(p, base, x+1, y+2, w-4, h-6)
    _r(p, mid, x+3, y+1, w-9, h//2)
    _r(p, mid, x+1, y+4, w//3, h//2)
    _r(p, top, x+5, y, w-11, 2)
    _r(p, top, x+1, y+3, 5, 2)
    _r(p, dark, x+w-8, y+h-6, 3, 2)


def _coral(p, x, y, size, palette):
    shade, body, lit = palette
    for shift, c in ((1, shade), (0, body)):
        _r(p, c, x+shift, y-size+shift, 3, size)
        for i, d in enumerate([1, -1, 1, -1]):
            u, v = x+d*(size//3-i), y-4-i*(size//6)
            _line(p, c, x+shift, v+shift, u+shift, v-3+shift, 2)
            _r(p, c, u+shift, v-7+shift, 2, 6)
            if shift == 0:
                _r(p, lit, u, v-7, 2, 2)
    _r(p, lit, x, y-size-1, 3, 2)


def _pier(p, rand):
    for x in (18, 71, 124):
        for d in (1, -1):
            for dx, c in enumerate(('#1c4357', '#496263', '#415760', '#254459')):
                _line(p, c, x+5+dx, 32+24*d, x+56+dx, 32-24*d)
        _r(p, '#193449', x, 0, 13, 105)
        _r(p, '#465761', x+1, 0, 9, 106)
        _r(p, '#62847a', x+2, 0, 3, 104)
        _r(p, '#294357', x+7, 0, 4, 105)
        for _ in range(26):
            _r(p, '#355361', x+rand.randrange(1, 10), rand.randrange(14, 90), 1, rand.randrange(3, 16))
        for y in (12, 51, 84):
            _r(p, '#1c3447', x-1, y, 15, 6)
            _r(p, '#466472', x, y+1, 13, 3)
            _r(p, '#a1b79b', x+3, y+1, 2, 2)
        for _ in range(19):
            _r(p, rand.choice(('#59a579', '#39796f', '#32665d')), x+rand.randrange(-2, 13), rand.randrange(88, 105), 3, rand.randrange(3, 11))


def _wreck(p):
    # Partly buried sloop, with a split mast and torn rigging.
    wood, edge, glint, ink = '#724354', '#482f46', '#bc7562', '#17243b'
    for x, y, dx in ((87, 440, -7), (45, 464, -4)):
        _line(p, ink, x, y, x+dx, 551, 6)
        _line(p, wood, x+1, y+1, x+dx+1, 549, 4)
        _line(p, glint, x+1, y+3, x+dx+1, 549)
        _line(p, ink, x-24, y+16, x+22, y+22, 4)
        _line(p, glint, x-23, y+16, x+22, y+22)
        _line(p, ink, x-22, y+17, x+2, y+3)
        _line(p, ink, x+2, y+3, x+22, y+22)
        for i in range(-17, 19):
            if i%11 != 0:
                _r(p, '#45607c' if i%5 else '#405776', x+i, y+22+i//8, 1, 8+(i*i%17)//2)
    _line(p, ink, 15, 515, 47, 466)
    _line(p, ink, 47, 466, 89, 440)
    _line(p, ink, 89, 440, 137, 537)
    _line(p, ink, 16, 520, 5, 500, 3)
    for x in range(14, 146):
        y = 516 + (x-14)//6
        if x < 34 or x > 119:
            y -= 7
        if 91 < x < 108:
            y += 11+(x*3%8)
        bottom = min(582, y + (x-13)*2, y + (146-x)*2)
        if bottom > y+2:
            _r(p, ink, x, y, 1, bottom-y)
            _r(p, glint, x, y+1, 1, 2)
            _r(p, wood, x, y+3, 1, bottom-y-3)
            for line in range(y+7, bottom, 5):
                _r(p, edge, x, line)
            if x%11<3:
                _r(p, edge, x, y+3, 2, bottom-y-3)
    for x in (37, 54, 71, 118):
        y=528+(x-14)//6
        _r(p, glint, x, y, 8, 8)
        _r(p, edge, x+1, y+1, 7, 7)
        _r(p, ink, x+1, y+1, 5, 5)
    _coral(p, 32, 519, 18, ('#782f66', '#d95b7c', '#ff9595'))
    _coral(p, 125, 533, 19, ('#3c557b', '#509393', '#6ddfbb'))


def _treasure(p, rand, stage, ready):
    # Flat ledge in the sloping trench supports the chest and its scattered gold.
    _r(p, '#130e30', 29, 800, 98, 40)
    _r(p, '#2d1a45', 33, 799, 90, 24)
    _r(p, '#4f3059', 38, 797, 81, 15)
    for x in range(29, 114, 12):
        _rock(p, x, 801+rand.randrange(5), 20, 18, ('#120d2b', '#251d42', '#392858', '#563272'))
    for _ in range(28+stage*13):
        x=rand.randrange(37, 122)
        y=rand.randrange(793, 809) + abs(77-x)//8
        _r(p, '#ad5531', x, y, 4, 3)
        _r(p, '#ffbc32', x, y, 4, 2)
        _r(p, '#fff497', x, y, 2)
    for x, y, c in ((54, 791, '#20cdc8'), (103, 798, '#ee4794'), (69, 800, '#c872ff')):
        _r(p, c, x, y, 6, 6)
        _r(p, c, x-1, y+2, 8, 2)
        _r(p, '#fffdcd', x+1, y+1, 2, 2)
    for y, h in ((769 if ready else 762, 13), (782, 18)):
        _r(p, '#160f2a', 61, y, 39, h)
        _r(p, '#743339', 62, y+1, 37, h-2)
        _r(p, '#b34b31', 62, y+2, 35, h//2)
        for x in (64, 91):
            _r(p, '#d87526', x, y+1, 5, h-2)
            _r(p, '#ffc331', x, y+1, 3, h-4)
        _r(p, '#ffe978', 62, y+1, 36)
    if not ready:
        for _ in range(46):
            _r(p, rand.choice(('#ff8426', '#fdd048', '#ffefa3')), rand.randrange(62, 96), rand.randrange(774, 782), 4, 2)
    _r(p, '#803425', 75, 782, 11, 11)
    _r(p, '#ffcf42', 76, 782, 9, 9)
    _r(p, '#fff9b4', 76, 782, 9)
    _r(p, '#672738', 79, 784, 3, 4)


def _kelp(p, x, y, t):
    for i in range(11):
        u=x+round(i*.36*sin(t+i*.52+x))
        v=y-i*3
        d=1 if i%2 else -1
        _r(p, '#1e675b', u, v, 2, 4)
        _r(p, '#2a9574', u+d*2, v-2, 3, 5)
        _r(p, '#80c664', u+d*3, v-3, 2, 2)



DEPTH = 840
CORALS = (('#932756','#ff4e65','#ffb686'),('#722b68','#ea51b4','#ffd1ec'),
          ('#b34e26','#ff9535','#ffed6e'),('#50449c','#9870f1','#8bffec'))
ROCKS = (('#10364e','#135568','#268887','#94de67'),
         ('#10294c','#1c436a','#2c6787','#42ceb4'),
         ('#100f31','#231b4b','#353065','#6b66cf'))


def garden(p, rand, y, length, depth):
    pal = ROCKS[depth]
    for x in range(-10,length,10):
        v = y+x//4+rand.randint(-5,3)
        _rock(p,x-6,v+14,rand.randrange(20,28),rand.randrange(16,30),pal)
        if x%30==0:
            _coral(p,x+7,v,rand.randint(20,33),CORALS[3 if depth==2 else rand.randrange(3)])
        elif x%30==10:
            for i in range(3):
                h = rand.randint(7,15)
                u = x+4*i
                _r(p,'#853568',u,v-h,5,h)
                _r(p,'#ed57a3',u+1,v-h,3,h)
                _r(p,'#ffb8c8',u,v-h,5,3)
                _r(p,'#9f3263',u+1,v-h,3)
        else:
            for i in range(5):
                d = i-2
                c = ('#15a683','#72ce51') if depth<2 else ('#4551bc','#579dea')
                _line(p,c[i%2],x+4,v,x+4+5*d,v-rand.randint(7,21),3)
        _rock(p,x-3,v,rand.randrange(17,26),rand.randrange(14,23),pal)
        for _ in range(7):
            _r(p,pal[rand.randrange(4)],x+rand.randrange(14),v+rand.randrange(3,18),2,2)
        if x%40==10:
            for i in range(4):
                _r(p,pal[3],x+2*i,v,2,rand.randrange(2,8))


def ruins(p):
    # A flooded arch and its fallen columns.
    ink,stone,lit = '#17254e','#394876','#64799f'
    for x,top in ((19,470),(55,454),(103,454),(136,513)):
        _r(p,ink,x,top,17,570-top)
        _r(p,stone,x+2,top,12,570-top)
        for i in (3,8):
            _r(p,lit,x+i,top,2,570-top)
        for y in (top,top+9,548,558):
            _r(p,ink,x-4,y,25,10)
            _r(p,stone,x-3,y+1,21,7)
            _r(p,lit,x-3,y+1,20)
        _coral(p,x+12,top,18,CORALS[3])
    poly(p,ink,(43,456),(87,427),(132,456))
    poly(p,stone,(50,454),(87,430),(125,454))
    _line(p,lit,48,453,87,429,2)
    for size,c in ((8,ink),(6,'#47869e'),(3,'#68fff0')):
        oval(p,c,87,444,size)
    for i in range(3):
        _r(p,ink,45-5*i,550+i*6,82+10*i,7)
        _r(p,stone,45-5*i,550+i*6,82+10*i,4)


@lru_cache(12)
def backdrop(west, stage, ready):
    img = QImage(160,DEPTH,QImage.Format.Format_RGB32)
    p = QPainter(img)
    if not west:
        p.translate(160,0)
        p.scale(-1,1)
    rand = Random(84 if west else 204)
    stops = [(0,(58,225,213)),(135,(13,160,183)),(285,(13,100,158)),
             (425,(22,67,131)),(580,(30,47,100)),(740,(32,25,75)),(840,(18,17,44))]
    for (a,c),(b,d) in zip(stops,stops[1:]):
        for y in range(a,b,3):
            col = QColor(*(round(l+(r-l)*(y-a)/(b-a)) for l,r in zip(c,d)))
            p.fillRect(0,y,160,3,col)
    # Distant basalt spires, veils of sun and drifting specks.
    for base in (210,376,620,855):
        fade = QLinearGradient(0,base-100,0,base)
        fade.setColorAt(0,QColor('#17102456'))
        fade.setColorAt(1,QColor('#00102456'))
        p.setBrush(fade)
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(22):
            x = rand.randrange(162)
            y = base-rand.randrange(36,138)
            w = rand.randrange(5,24)
            p.drawPolygon(QPolygon([QPoint(x,y),QPoint(x+w,y+4),QPoint(x+w+10,base),QPoint(x-15,base)]))
            for j in range(3):
                _line(p,'#18122151',x+j*3,y+6,x+j*4,y-rand.randrange(4,24),2)
    for y in range(380):
        p.setOpacity((1-y/380)*.17)
        for x,w in ((22,8),(58,17),(80,4),(116,7),(132,22),(181,12),(203,3)):
            _r(p,'#dafff6',x-y//3,y,w+y//28)
    p.setOpacity(1)
    for _ in range(640):
        _r(p,'#598bfffa',rand.randrange(160),rand.randrange(815))
    p.save()
    p.scale(.78,.53)
    p.setOpacity(.68)
    _pier(p,rand)
    p.restore()
    # The outer rock wall is discontinuous to leave several clear crossing lanes.
    for i,(y,length) in enumerate(((129,54),(187,21),(294,52),(351,16),(583,47),(703,35))):
        if not west:
            y += (39,-42,48,-40,21,-60)[i]
        garden(p,rand,y,length,0 if y<200 else 1 if y<570 else 2)
    if west:
        _wreck(p)
    else:
        ruins(p)
    # Fractured rock underneath the ledge, tapering into the trench.
    for x in range(-12,160,9):
        y = 552+(160-x)//5
        length = rand.randrange(26,41)
        _r(p,'#151940',x,y,12,length)
        _r(p,'#252a56',x+2,y,6,length-6)
        _r(p,'#303c73',x+1,y+8,2,length-15)
    for y in (562,801):
        for i in range(0,160,10):
            x = 149-i
            v = y+i//5+rand.randint(-6,3)
            _rock(p,x,v,rand.randrange(17,30),rand.randrange(17,30),ROCKS[1 if y==562 else 2])
            if i%40==0:
                _coral(p,x+7,v,rand.randrange(15,25),CORALS[rand.randrange(4)])
            if y==801:
                _r(p,ROCKS[2][0],x,v+18,21,44)
    _treasure(p,rand,stage,ready)
    blooms = ((43,145,39),(24,303,48),(9,593,0),(29,715,-60),(13,829,0))
    for x,y,offset in blooms[:stage]:
        _coral(p,x,y if west else y+offset,26,CORALS[3 if y>350 else 1])
    p.end()
    return img


# Species, depth, signed speed, starting x in the joined ocean, school size.
SCHOOLS = ((0,33,13,97,3),(1,119,-15,198,3),(2,181,12,121,2),
           (4,49,-7,266,1),(0,273,-11,290,3),(1,212,14,68,2),
           (3,328,4,90,2),(3,356,-5,254,2),(4,386,-9,98,1),
           (2,484,-10,174,3),(1,632,17,38,3),(3,721,3,258,2),
           (5,155,-12,173,3),(7,307,12,123,2),(8,520,5,83,1),
           (10,207,-10,155,1),(11,369,16,48,1),(12,669,6,149,3),
           (13,453,-13,212,1),(14,97,19,43,1),(15,750,-7,199,1))


def paint_swimmer(p, kind, x, y, reverse, t, scale, cargo=False):
    if -44 <= x <= 204:
        p.save()
        p.translate(x,y)
        p.scale(-scale if reverse else scale,scale)
        if kind == -1:
            poly(p,'#45fff995',(26,-2),(75,-16),(75,18),(26,2))
        p.drawImage(-42,-29,swimmer(kind,int(t*5)%4,cargo))
        p.restore()


def pearl_position(game, west):
    tide = game.pearl
    if tide is not None and west == bool(tide%2):
        return (71+tide*29%32,156+tide*13%18)


def draw(p, west, game, t, reduced, width):
    p.save()
    p.setClipRect(0,0,160,DEPTH,Qt.ClipOperation.IntersectClip)
    ready = game.elapsed >= game.chests[int(not west)]
    p.drawImage(0,0,backdrop(west,game.stage,ready))
    # A tall or compact window crops scenery from the sides. Keep both inner
    # edges adjacent in world space for the swimmers, regardless of the crop.
    size = min(1, width/116)

    def local_x(x):
        return round(80+(x-80)*width/160)

    for x in range(-6,166,6):
        y = 3+round(sin(x*.25+t*2))
        _r(p,'#267e91',x,0,6,y)
        _r(p,'#d4ffe6',x,y,6,2)
        _r(p,'#65eee0',x+2,y+2,5)
        _r(p,'#b8fce7',x+2,y+5+x%5,3)
    p.save()
    if not west:
        p.translate(160,0)
        p.scale(-1,1)
    for x,y in ((5,131),(23,136),(45,145),(9,284),(41,304),(14,570),(141,569)):
        _kelp(p,x,y+(39 if y<200 else 48 if y<400 else 0) * int(not west),t)
    p.restore()
    for i in range(53):
        y = int((i*113-t*(5+i%11))%795)+16
        x = (i*71+int(west)*32)%160+round(3*cos(t+i+y*.11))
        if i%3:
            _r(p,'#97eced' if y<450 else '#6688be',x,y,2)
        else:
            bubble(p,x,y,2 if i%2 else 3)
    start = 0 if west else 160
    found = game.found
    for kind,depth,speed,origin,count in SCHOOLS:
        if kind >= found:
            continue
        for n in range(count):
            x = round((origin+t*speed+n*(30 if speed<0 else -30)+45)%410)-45-start
            y = depth+round(8*sin(t*.9+n+kind))+12*(n%2)
            paint_swimmer(p,kind,local_x(x),y,speed<0,t+n*.33,size)
    for i,route in enumerate(game.routes):
        x = local_x(route.position(i,reduced)-start)
        y = ROUTES[i][4]+round(3*sin(t*2+i))
        reverse = not route.eastbound(i)
        if -80<x<240:
            for n in range(6):
                a = (t*.75+n/6)%1
                u = x+(1 if reverse else -1)*round((30+36*a)*size)
                bubble(p,u,y-round(a*a*20+sin(12*a)*3),2+n%2)
        paint_swimmer(p,(-1,6,9)[i],x,y,reverse,t,size,i>0)
    location = pearl_position(game,west)
    if location:
        pearl(p,*location,t)
    if not ready:
        p.restore()
        return
    for i in range(5):
        x,y = 46+(i*23)%73,750+(i*17)%48
        r = round(1+sin(t*4+i))
        _r(p,WHITE,x-r,y,2*r+1)
        _r(p,WHITE,x,y-r,1,2*r+1)
    p.restore()
