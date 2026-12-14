"""Pixel primitives, the crew, and the truck shared by the two worlds."""
from functools import lru_cache

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPolygon, QRadialGradient

INK = '#131525'


@lru_cache(1024)
def _color(value):
    return QColor(value)


def color(value):
    return _color(value) if isinstance(value, str) else value


def box(p, x, y, w, h, color):
    p.fillRect(round(x), round(y), round(w), round(h), _color(color) if isinstance(color, str) else color)


def line(p, x1, y1, x2, y2, color):
    p.setPen(_color(color) if isinstance(color, str) else color)
    p.drawLine(round(x1), round(y1), round(x2), round(y2))


def poly(p, points, color):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_color(color) if isinstance(color, str) else color)
    p.drawPolygon(QPolygon([QPoint(round(x), round(y)) for x, y in points]))


def glow(p, x, y, radius, color):
    g = QRadialGradient(x, y, radius)
    c = QColor(color)
    if c.alpha() == 255:
        c.setAlpha(110)
    g.setColorAt(0, c)
    c.setAlpha(0)
    g.setColorAt(1, c)
    p.fillRect(round(x-radius), round(y-radius), round(radius*2), round(radius*2), g)


def sprite(w, h):
    im = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    im.fill(0)
    return im


# Each worker has a fixed complexion, helmet stripe and overalls.
HATS = [('#ffc339','#db6123'), ('#47e9db','#138ca6'), ('#fc7554','#bc3455'),
        ('#d99aff','#805ac7'), ('#b2ef5c','#4aa275'), ('#f4faff','#7496bd')]
FACES = [('#ffcc89','#de7c4d'), ('#da8c57','#9c4c3c'), ('#ffe0a9','#ee9e6c'),
         ('#b06b49','#71353c'), ('#ffb18b','#d45e49')]


@lru_cache(512)
def _person(index, pose, frame):
    im = sprite(25, 21)
    p = QPainter(im)
    a, b = HATS[index % len(HATS)]
    skin, shade = FACES[index % len(FACES)]
    hair = ('#753c32', '#462535', '#a84129', '#32233e', '#efbd5a')[index//2 % 5]
    blue = ('#3a85be', '#4e729a', '#7370bf')[index//3 % 3]
    walking = pose == 'walk'
    bent = pose == 'dig' and frame == 2
    sit = pose == 'sit'
    bob = 2 if sit else int((walking and frame % 2) or bent or (pose == 'work' and frame == 2))
    p.translate(12, 5+bob)
    def r(x, y, w, h, c):
        box(p, x, y, w, h, c)
    # Boots, reflective work jacket and bib.
    for x in [-3-int(walking and frame == 0), 1+int(walking and frame == 0)]:
        r(x+2*sit, 11, 3, 4-bob, INK)
        r(x+2*sit, 12, 2, 1, '#46567d')
    r(-4, 7, 8, 5, INK)
    r(-3, 8, 6, 3, b)
    r(-2, 9, 5, 3, blue)
    r(-1, 9, 3, 1, a)
    r(-4, 8, 2, 3, a)
    r(-4, 10, 2, 1, skin)
    if sit:
        r(3, 10, 3, 3, INK)
        r(3, 10, 2, 1, blue)
    # Face and features.
    r(-4, 2, 9, 6, INK)
    r(-3, 4, 7, 4, shade)
    r(-1, 4, 5, 3, skin)
    r(-4, 4, 2, 3, hair)
    r(-3, 5, 2, 1, skin)
    r(2, 5, 1, 2, INK)
    if index % 4 == 0:
        r(-2, 7, 6, 1, hair)
        r(0, 8, 3, 1, hair)
    if index % 4 == 1:
        r(-5, 5, 2, 4, hair)
    if index % 4 == 3:
        r(-1, 5, 6, 2, '#252c48')
        r(0, 5, 2, 1, '#68e3fe')
    # Helmet, rim and headlamp.
    r(-3, -1, 6, 1, INK)
    r(-4, 0, 8, 4, INK)
    r(-5, 2, 11, 2, INK)
    r(-3, 0, 6, 3, b)
    r(-2, 0, 5, 2, a)
    r(-1, 0, 1, 1, '#fffec2')
    r(-4, 2, 9, 1, a)
    r(1, 0, 3, 3, '#54424c')
    r(2, 0, 2, 2, '#fffbd6')
    if pose == 'dig':
        hx, hy = [(4, 2), (7, 5), (9, 11), (7, 6)][frame]
        line(p, 2, 11, hx, hy, '#f2a455')
        line(p, hx-2, hy+1, hx+2, hy-1, '#ddf7fb')
        r(hx+2, hy-1, 1, 2, '#87b5c4')
        r(3, 8+int(bent), 2, 2, skin)
        if bent:
            r(10, 9, 1, 1, '#ffbd41')
            r(8, 7, 1, 1, '#fff889')
    elif pose == 'work':
        r(3, 9-frame%2, 3, 2, a)
        r(5, 9-frame%2, 2, 1, skin)
    p.end()
    return im


def worker(p, x, y, index, t, pose='idle', flip=False):
    frame = int(5*t + index*0.7) % 4
    im = _person(index, pose, frame if pose in ('walk','dig','work') else 0)
    p.save()
    p.translate(round(x), round(y))
    if flip:
        p.scale(-1, 1)
    p.drawImage(-12, -20, im)
    p.restore()


@lru_cache(2)
def _truck(loaded):
    im = sprite(27, 15)
    p = QPainter(im)
    def r(x, y, w, h, c):
        box(p, x, y, w, h, c)
    r(1, 6, 25, 6, INK)
    r(15, 1, 7, 8, INK)
    r(16, 2, 6, 8, '#ed7928')
    r(17, 3, 5, 4, '#30445f')
    r(18, 3, 4, 2, '#79d5ef')
    r(20, 3, 2, 1, '#dcfaff')
    r(15, 1, 8, 1, '#fff491')
    r(16, 7, 9, 2, '#ffbe30')
    r(18, 8, 2, 1, '#743331')
    r(24, 7, 2, 1, '#fffbc3')
    r(24, 10, 3, 1, '#afc6d4')
    r(13, 0, 1, 5, INK)
    if loaded:
        for x,y in [(2,3),(5,1),(9,2),(7,3)]:
            r(x,y,4,4,'#3e5374')
            r(x+1,y,2,2,'#9cc5d8')
            r(x+1,y,1,1,'#e0faff')
    r(0, 4, 15, 2, INK)
    r(0, 4, 15, 1, '#fff16a')
    r(1, 5, 13, 4, '#ee7721')
    for x in (2,6,10):
        r(x, 5, 2, 4, '#ffbc29')
    r(1, 9, 2, 1, '#ff5047')
    for x in (3,9,20):
        r(x, 10, 5, 4, INK)
        r(x+1, 9, 3, 6, INK)
        r(x+1, 11, 3, 2, '#5a738b')
        r(x+2, 11, 1, 1, '#f2ddac')
    p.end()
    return im


def truck(p, x, y, loaded=True):
    p.drawImage(round(x)-13, round(y)-15, _truck(loaded))


def app_icon():
    im = sprite(32, 32)
    p = QPainter(im)
    box(p, 2, 0, 28, 32, INK)
    box(p, 0, 2, 32, 28, INK)
    p.scale(2, 2)
    worker(p, 8, 16, 0, 0)
    p.end()
    return im.scaled(128, 128)
