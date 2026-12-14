"""Pixel scenery and the continuous pair of track segments across the desktop."""
from functools import lru_cache
import math
from pathlib import Path
from random import Random
import time

from PyQt6.QtCore import QRect, QPoint, Qt
from PyQt6.QtGui import QPainter, QColor, QImage, QLinearGradient, QPolygon

import ocean
import underground


@lru_cache(None)
def sheet(name):
    path = Path(__file__).with_name('assets') / (name + '.png')
    img = QImage(str(path))
    if img.isNull():
        raise RuntimeError(f'Missing sprite sheet {path}')
    return img.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)


def box(p, color, x, y, w, h):
    p.fillRect(x, y, w, h, QColor(color))


def disk(p, color, x, y, r):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(x-r, y-r, 2*r+1, 2*r+1)


def poly(p, color, *points):
    p.setBrush(QColor(color))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawPolygon(QPolygon([QPoint(*v) for v in points]))


def season(hour):
    if 7 <= hour < 17:
        return 0
    if 5 <= hour < 7 or 17 <= hour < 20:
        return 1
    return 2


def mountain(p, rng, x, y, span, night):
    light, dark, snow, blue = (
        ('#709abe', '#4c729e', '#fffbde', '#b8dcf0'),
        ('#a07a97', '#645385', '#ffd58d', '#ea9485'),
        ('#484d85', '#283565', '#abc2ea', '#688cc5')
    )[night]
    # Split the snow face and the bare rock along a broken vertical ridge.
    for i in range(-span, span):
        f = i / span
        top = y+round(abs(f)*span*1.23 + 3*math.sin(i*.23) + rng.random()*2)
        edge = top+max(0, int((.67-abs(f))*span*.62 + math.sin(i*.45)*5 + rng.randrange(6)))
        lit = i < 1
        box(p, light if lit else dark, x+i, top, 1, 290-top)
        box(p, snow if lit else blue, x+i, top, 1, edge-top)
    for i in range(14):
        a = rng.randint(0, span//2)
        h = y+round(a*1.4)+rng.randint(1, 8)
        poly(p, blue, (x+a,h), (x+a//2,h+20), (x+a+4,h+8))
        poly(p, dark, (x-a,h+35), (x-a-17,h+78), (x-a-3,h+50))


@lru_cache(6)
def background(mine, night):
    rng = Random(int(mine)+13)
    img = QImage(160, 324, QImage.Format.Format_RGB32)
    p = QPainter(img)
    gradient = QLinearGradient(0, 0, 0, 218)
    for i, color in enumerate([('#479cde', '#90dcf4', '#fff1be'),
                               ('#454583', '#f38e7e', '#ffe193'),
                               ('#111435', '#324484', '#a7799b')][night]):
        gradient.setColorAt(i/2, QColor(color))
    p.fillRect(img.rect(), gradient)
    if night == 2:
        for i in range(74):
            x, y = rng.randrange(160), rng.randrange(165)
            box(p, rng.choice(('#89a4df','#ffe8b4','#fffbea')), x,y, 1,1)
            if i%13 == 0:
                box(p, '#cee1ff', x-1, y,3,1)
                box(p, '#cee1ff', x,y-1,1,3)
    x, y = (122,55) if mine else (47,83)
    if not mine:
        for r in (38, 31, 26, 22):
            disk(p, '#19fff7bf', x, y, r)
        disk(p, '#fffddb', x, y, 18)
        if night == 2:
            for a,b,r in ((8,5,3), (-8,-9,4), (-5,4,2), (6,-6,2)):
                disk(p, '#fbe5bd', x+a,y+b,r)
    # Banks of lit, stepped cumulus.
    for x, y in ((-8,60), (130,42), (96,116), (3,144), (141,159), (55,191)):
        if mine:
            x += 6
        for i in range(6):
            r = rng.randint(5,16)
            cx = x+i*9-15
            disk(p, ['#fffbee','#ffce8d','#56619d'][night], cx,y-r//2,r)
            disk(p, ['#d0e9f3','#ffab77','#434e89'][night], cx+3,y-r//2+4,r-2)
        box(p, ['#fffbee','#ffce8d','#6572aa'][night], x-34,y+7,93,2)
    if mine:
        mountain(p,rng,18,87,94,night)
        mountain(p,rng,123,111,91,night)
        mountain(p,rng,67,66,93,night)
        for depth in range(3):
            for i in range(0,168,3):
                top = 149 + depth*19 + round(10*math.sin(i/32+depth)) + rng.randrange(8)
                c = [('#487e95','#356579','#20485b'), ('#655984','#4a456c','#363554'),
                     ('#353e73','#2a325b','#1c2547')][night][depth]
                box(p,c,i,top,4,275-top)
                poly(p,c,(i-5,top+2),(i+1,top-rng.randint(4,14)),(i+7,top+2))
    else:
        for x,y in ((-7,140),(26,162),(162,135),(132,171)):
            poly(p,['#7296b2','#ac7384','#494c85'][night],(x-50,195),(x-13,y+9),
                 (x-9,y+10),(x,y),(x+35,190))
        sea = QLinearGradient(0,186,0,275)
        sea.setColorAt(0,QColor(['#89e8ea','#ffc586','#727ab8'][night]))
        sea.setColorAt(1,QColor(['#298cb7','#745a88','#284c76'][night]))
        p.fillRect(0,186,160,90,sea)
        for i in range(190):
            x,y = rng.randrange(160), rng.randrange(186,270)
            box(p,'#70fffadb' if abs(x-47)<18 else '#42b6f9ff',x,y,rng.randrange(2,14),1)
    # A plank platform and steel rails.
    box(p,'#442732',0,267,160,57)
    for i in range(268,316,5):
        box(p,'#9b5541',0,i,160,4)
        box(p,'#d68a52',0,i,160,1)
        for _ in range(10):
            box(p,'#693943',rng.randrange(160),i+2,rng.randrange(3,12),1)
    box(p,'#171628',0,311,160,13)
    for i in range(0,160,10):
        box(p,'#7d4440',i,315,7,6)
        box(p,'#c87948',i,315,7,2)
        box(p,'#f1c383',i+2,317,2,1)
    box(p,'#dbdbcd',0,312,160,1)
    box(p,'#5a627a',0,313,160,2)
    p.end()
    return img


def train_pose(game):
    """Return shared train center, orientation and the visual load in twelfths."""
    f = game.progress
    if game.phase == 0:
        return 80, False, round(f*12*min(game.max_load,game.stock)/game.max_load)
    if game.phase == 1:
        return 80+round(160*f), False, round(12*game.cargo/game.capacity)
    if game.phase == 2:
        return 240, False, round(12*(1-f)*game.cargo/game.capacity)
    return 240-round(160*f), True, 0


def surface(p, mine, game, t, night, reduced):
    p.drawImage(0,0,background(mine,night))
    for i in range(4):
        x = round((t*4 + 23*i + 9) % 180)-10
        y = (28 if mine else 116) + abs(i-2)*8
        flap = round(2*math.sin(t*4+i))
        p.setPen(QColor('#2d355b' if night != 2 else '#b7c7f1'))
        p.drawLine(x-4,y+flap,x,y+1)
        p.drawLine(x,y+1,x+4,y+flap)
    if not mine:
        for i in range(10):
            x = (i*31 + 43) % 160
            box(p, '#96ffefc2', x, 189+i*3, 2+round(2*math.sin(t*2+i)), 1)
    key = 'mine' if mine else ('port-gold' if game.special else 'port')
    frame = int(t*8)%64
    p.drawImage(QRect(0,150,160,118),sheet(key),QRect(0,frame*160,217 if mine else 240,160))
    if night:
        tint = QLinearGradient(0,125,0,186)
        tint.setColorAt(0,QColor('#00232559'))
        tint.setColorAt(1,QColor('#322c1759' if night==1 else '#55232559'))
        p.fillRect(0,125,160,186,tint)
    # Platform signals and freight stacked behind the train.
    for sx in (6,149):
        box(p,'#201e34',sx,258,3,27)
        box(p,'#90a2b4',sx,259,1,24)
        box(p,'#24253a',sx-3,250,9,14)
        clear = (game.phase==1 if mine else game.phase==3)
        disk(p,'#77383d' if clear else '#ff5830',sx+1,254,2)
        disk(p,'#66ffae' if clear else '#20544d',sx+1,260,2)
        box(p,'#2a2433',sx-2,283,7,2)
    count = min(9, math.ceil(game.stock/3)) if mine else (game.trips%5)+1
    for i in range(count):
        bx, by = (18 if mine else 94)+i%4*11, 276-i//4*10
        box(p,'#492837',bx,by,11,11)
        box(p,'#bd6937',bx+1,by+1,9,9)
        box(p,'#ffbf69',bx+1,by+1,8,1)
        p.setPen(QColor('#874136'))
        p.drawLine(bx+2,by+2,bx+8,by+8)
        p.drawLine(bx+2,by+8,bx+8,by+2)

    if not mine:
        # Light at the tip of the striped tower.
        if night and math.sin(t*2) > 0:
            disk(p,'#38ffff9f',139,199,10)
            disk(p,'#fff5aa',139,199,3)
    x, reverse, load = train_pose(game)
    if reduced:
        x = 80 if game.phase in (0,1) else 240
    center = x - (0 if mine else 160)
    if -80 < center < 240:
        p.save()
        p.translate(center,312)
        if reverse:
            p.scale(-1,1)
        for i in range(5):
            f = ((t*.7+i/5)%1)
            r = round(f*6)+2
            disk(p, QColor(255,250,232,round(210*(1-f))),60-round(29*f),-34-round(f*27),r)
        wheel = round(x*16/(math.pi*12*.82))%16
        p.drawImage(QRect(-71,-32,142,32),sheet('train'),QRect(wheel*173,39*load,173,39))
        p.restore()


def draw(p, mine, game, width, height, scroll, reduced, hour=None):
    t = 0 if reduced else game.elapsed/1000
    night = season(time.localtime().tm_hour if hour is None else hour)
    scale = width/160
    full_height = round(324*scale)
    surface_height = min(full_height, height)
    depth = max(height-surface_height+100,round(840*scale))
    limit = surface_height+depth-height
    scroll = min(scroll,limit)
    p.save()
    p.translate(0,-scroll)
    if scroll < surface_height:
        p.save()
        # On short screens crop sky first so the crossing stays in view.
        p.translate(0, surface_height-full_height)
        p.scale(scale,full_height/324)
        surface(p,mine,game,t,night,reduced)
        p.restore()
    if scroll+height > surface_height:
        p.translate(0,surface_height)
        p.scale(scale,depth/840)
        if mine:
            underground.draw(p,t,game.levels[0])
        else:
            ocean.draw(p,t,game.levels[2])
    p.restore()
    return limit
