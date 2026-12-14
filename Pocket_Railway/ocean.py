"""Under the pier. All coordinates are in logical pixels from the top of the water."""
from functools import lru_cache
from math import cos, sin
from random import Random

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QImage, QPainter


@lru_cache(maxsize=512)
def _color(rgb):
    return QColor(rgb)


def _r(p, c, x, y, w=1, h=1):
    p.fillRect(x, y, w, h, _color(c))


def _line(p, c, x, y, u, v, width=1):
    steps = max(1, abs(u-x), abs(v-y))
    for i in range(steps + 1):
        _r(p, c, x + round((u-x)*i/steps), y + round((v-y)*i/steps), width, width)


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
    _r(p, '#402e3e', 0, 0, 160, 6)
    _r(p, '#784740', 0, 1, 160, 3)
    for x in range(2, 160, 12):
        _r(p, '#be784c', x, 1, 9, 1)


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


def _treasure(p, rand, stage):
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
    for y, h in ((769 if stage<3 else 762, 13), (782, 18)):
        _r(p, '#160f2a', 61, y, 39, h)
        _r(p, '#743339', 62, y+1, 37, h-2)
        _r(p, '#b34b31', 62, y+2, 35, h//2)
        for x in (64, 91):
            _r(p, '#d87526', x, y+1, 5, h-2)
            _r(p, '#ffc331', x, y+1, 3, h-4)
        _r(p, '#ffe978', 62, y+1, 36)
    if stage>=3:
        for _ in range(46):
            _r(p, rand.choice(('#ff8426', '#fdd048', '#ffefa3')), rand.randrange(62, 96), rand.randrange(774, 782), 4, 2)
    _r(p, '#803425', 75, 782, 11, 11)
    _r(p, '#ffcf42', 76, 782, 9, 9)
    _r(p, '#fff9b4', 76, 782, 9)
    _r(p, '#672738', 79, 784, 3, 4)


@lru_cache(maxsize=2)
def _backdrop(stage):
    img=QImage(160, 840, QImage.Format.Format_RGB32)
    p=QPainter(img)
    rand=Random(84)
    stops=[(0, (66, 211, 209)), (170, (20, 144, 165)), (370, (26, 89, 133)),
           (580, (29, 56, 103)), (740, (29, 25, 72)), (840, (18, 17, 44))]
    for (a, c), (b, d) in zip(stops, stops[1:]):
        for y in range(a, b, 5):
            col=QColor(*(round(l+(r-l)*(y-a)/(b-a)) for l, r in zip(c, d)))
            p.fillRect(0, y, 160, 5, col)
    for y in range(280):
        p.setOpacity((1-y/280)*.14)
        for x, w in ((30, 13), (48, 3), (96, 6), (115, 24), (170, 13)):
            _r(p, '#e2ffff', x-y//3, y, w+y//24)
    p.setOpacity(1)
    _pier(p, rand)
    # Side shelves alternate from one wall to the other, leaving open water.
    shallows=('#164957', '#265b65', '#388278', '#7dc174')
    reef=('#162d50', '#234460', '#316079', '#47a796')
    abyss=('#100e2c', '#21173f', '#35265c', '#525099')
    for base, side, length, pal in [
            (136, 0, 85, shallows), (186, 1, 65, shallows), (265, 0, 48, reef), (357, 1, 41, reef),
            (557, 1, 160, reef), (598, 0, 60, abyss), (687, 1, 47, abyss), (741, 0, 35, abyss), (801, 1, 160, abyss)]:
        if base==557:
            _wreck(p)
        for i in range(0, length, 10):
            x=(147-i if side else i-4)
            y=base+i//4+rand.randint(-8, 3)
            _rock(p, x, y, rand.randrange(17, 30), rand.randrange(16, 32), pal)
            if i%30==0:
                c=('#7d2e64', '#e26073', '#ffaf87') if base<600 else ('#384e99', '#5c6ad2', '#55ffe0')
                _coral(p, x+7, y, rand.randrange(15, 25), c)
            if base==801:
                _r(p, pal[0], x, y+17, 21, 45)
    _treasure(p, rand, stage)
    if stage:
        colors=[('#7b3262', '#f47383', '#ffc592'), ('#284480', '#596dd3', '#82ffff')]
        for x, y in [(39, 141), (129, 184), (20, 263), (148, 352), (49, 570), (119, 692), (22, 740), (139, 800)][:stage*2]:
            _coral(p, x, y, 21, colors[int(y>500)])
    p.end()
    return img


@lru_cache(maxsize=64)
def _fish(kind, flip, tail):
    img=QImage(20, 12, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    p=QPainter(img)
    dark, body, light=[
        ('#a13831', '#ff7039', '#ffeb94'), ('#53519d', '#9ca4f1', '#fffbcc'),
        ('#986123', '#ffb82d', '#ffeb82'), ('#724390', '#f077ae', '#ffcfbb'),
        ('#245b85', '#54d5d5', '#a7fff7')][kind]
    if flip:
        p.translate(20, 0)
        p.scale(-1, 1)
    _r(p, dark, 7, 0, 4, 11)
    _r(p, body, 1, 3+tail, 4, 6-2*tail)
    _r(p, dark, 4, 4, 15, 5)
    _r(p, dark, 7, 2, 9, 8)
    _r(p, body, 5, 4, 13, 4)
    _r(p, body, 7, 3, 9, 6)
    _r(p, light, 7, 3, 7)
    _r(p, light, 9, 8, 7)
    if kind in (0, 2):
        _r(p, '#fff4cd', 7, 3, 2, 6)
        _r(p, '#fff4cd', 12, 3, 2, 6)
    _r(p, '#251d38', 15, 4, 2, 2)
    _r(p, '#ffffff', 15, 4)
    p.end()
    return img


def _jelly(p, x, y, t):
    pulse=round(sin(t*2))
    for d in range(-8, 9, 4):
        for i in range(7):
            _r(p, '#b6a7ff' if d else '#ecabdf', x+d+round(2*sin(t*2+i)), y+4+i*3, 2, 4)
    _r(p, '#9868cb', x-11-pulse, y-4, 23+pulse*2, 9)
    _r(p, '#e083dc', x-8, y-8, 17, 12)
    _r(p, '#ffacdb', x-5, y-10, 11, 8)
    _r(p, '#ffecde', x-8, y-6, 8, 2)
    _r(p, '#ffdcf6', x-10-pulse, y+3, 21+pulse*2, 2)


def _kelp(p, x, y, t):
    for i in range(11):
        u=x+round(i*.36*sin(t+i*.52+x))
        v=y-i*3
        d=1 if i%2 else -1
        _r(p, '#1e675b', u, v, 2, 4)
        _r(p, '#2a9574', u+d*2, v-2, 3, 5)
        _r(p, '#80c664', u+d*3, v-3, 2, 2)


def draw(p, t, level):
    """Render a 160 x 840 harbor cross section at the painter's origin."""
    p.save()
    p.setClipRect(0, 0, 160, 840, Qt.ClipOperation.IntersectClip)
    stage=min(4, level//5)
    p.drawImage(0, 0, _backdrop(stage))
    for x in range(-6, 166, 6):
        y=8+round(sin(x*.25+t*2))
        _r(p, '#277b8d', x, 6, 6, y-5)
        _r(p, '#bcffde', x, y, 6, 2)
        _r(p, '#64eee0', x+2, y+2, 5)
        _r(p, '#b8fce7', x+2, y+5+x%5, 3)
    for x, y in ((4, 134), (16, 133), (65, 149), (140, 180), (154, 186), (26, 268), (141, 358)):
        _kelp(p, x, y, t)
    for i in range(65):
        v=int((i*113-t*(4+i%9))%820)+16
        x=(i*71)%160 + round(3*cos(t+i+v*.11))
        if i%3:
            _r(p, '#a2efde' if v<450 else '#608aaa', x, v)
        else:
            _r(p, '#68c4da', x, v, 3)
            _r(p, '#68c4da', x-1, v+1, 1, 2)
            _r(p, '#68c4da', x+3, v+1, 1, 2)
            _r(p, '#68c4da', x, v+3, 3)
            _r(p, '#efffff', x, v)
    for i, y in enumerate((48, 88, 161, 214, 290, 419, 491, 634, 704)):
        for n in range(2+i%2+stage):
            u=int(t*(9+i%4*3)+i*61-n*24)%200-20
            v=y+round(6*sin(t+n+i))+n%3*10
            p.drawImage(140-u if i%2 else u, v, _fish((i+n//3)%5, i%2, int(t*5+n)%2))
    for i in range(3+stage):
        _jelly(p, 22+(i*41)%119+round(sin(t*.5+i)*8), 310+(i*47)%106+round(cos(t+i)*8), t+i)
    if level>=3:
        for i in range(4+stage):
            x=46+(i*23)%73
            y=750+(i*17)%48
            r=round(1+sin(t*4+i))
            _r(p, '#fff6a9', x-r, y, 2*r+1)
            _r(p, '#fff6a9', x, y-r, 1, 2*r+1)
    p.restore()
