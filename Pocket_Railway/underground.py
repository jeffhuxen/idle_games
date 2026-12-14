"""Pixel-art cutaway of the mountain, drawn in a 160 by 840 logical grid."""

from functools import lru_cache
from math import cos, sin, pi
from random import Random

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QImage, QPainter


# Layered sediment gives way to slate, volcanic rock, then the hot lower seams.
STONE = (
    ('#292235', '#3c3043', '#504155', '#644f5a', '#836464'),
    ('#202036', '#32304a', '#433e58', '#555068', '#71667c'),
    ('#161c33', '#252947', '#383859', '#444569', '#5f6086'),
    ('#211a32', '#37243b', '#4b2b3f', '#603443', '#874841'),
)
ORE = (
    ('#cb5936', '#ff9c50', '#ffde91'),
    ('#7187af', '#a5c1dc', '#eafff2'),
    ('#188395', '#48d8c3', '#acffd8'),
    ('#cb7826', '#ffc72c', '#fff5ac'),
    ('#8346cc', '#bc75ff', '#f2cfff'),
    ('#246ce4', '#42c8ff', '#bcfaff'),
    ('#b42f58', '#ff4d65', '#ffb599'),
    ('#dd4925', '#ff8929', '#fff178'),
)
INK = '#151326'
OAK, WOOD, LIGHT = '#643438', '#a45335', '#e08a4c'
IRON, STEEL, SILVER = '#30334c', '#62647b', '#b3ab9f'
FIRE, HOT = '#ff962c', '#fff6a4'


@lru_cache(None)
def _color(value):
    return QColor(value)


def _box(p, x, y, w, h, color):
    p.fillRect(x, y, w, h, _color(color))


def _line(p, x, y, u, v, color, size=1):
    n = max(abs(u-x), abs(v-y), 1)
    for i in range(n+1):
        _box(p, round(x+(u-x)*i/n), round(y+(v-y)*i/n), size, size, color)


def _halo(p, x, y, radius):
    for i, color in enumerate(('#0aff651b', '#14ff822b', '#20ff9023', '#38ffae30')):
        r = round(radius*(4-i)/4)
        for j in range(-r, r+1):
            w = round((r*r-j*j)**.5)
            _box(p, x-w, y+j, w*2+1, 1, color)


def _rock(p, x, y, w, h, palette, shade=0):
    """An angular block with a chipped upper edge."""
    a, b, c, d, e = palette
    _box(p, x+2, y, w-3, h, a)
    _box(p, x, y+2, w, h-4, a)
    _box(p, x+2, y+1, w-4, h-3, c if shade else b)
    _box(p, x+1, y+3, w//2, h-5, d if shade else c)
    _box(p, x+3, y+1, w-6, 2, d if shade else c)
    _box(p, x+3, y+1, w//3, 1, e if shade else d)


def _gem(p, x, y, colors, size):
    a, b, c = colors
    _box(p, x+1, y, size-1, size+1, INK)
    _box(p, x, y+1, size+2, size-1, INK)
    _box(p, x+1, y+1, size, size-1, a)
    _box(p, x+2, y, size-2, size-2, b)
    _box(p, x+2, y, size-3, 1, c)
    _box(p, x+1, y+1, 1, 2, c)


def _beam(p, x, y, w, h):
    _box(p, x, y, w, h, INK)
    _box(p, x+1, y+1, w-2, h-2, OAK)
    if w > h:
        _box(p, x+1, y+1, w-2, 2, WOOD)
        _box(p, x+2, y+1, w-4, 1, LIGHT)
        for a in range(x+4, x+w-4, 13):
            _box(p, a, y+3, 2, 1, INK)
    else:
        _box(p, x+1, y+1, 2, h-2, WOOD)
        _box(p, x+1, y+1, 1, h-2, LIGHT)
        for b in range(y+4, y+h-3, 10):
            _box(p, x, b, w, 3, INK)
            _box(p, x+1, b, w-2, 2, STEEL)
            _box(p, x+2, b, 1, 1, SILVER)


def _cart(p, x, y, ore, loaded):
    for a in (x+4, x+17):
        _box(p, a-2, y-5, 5, 5, INK)
        _box(p, a-1, y-4, 3, 3, STEEL)
        _box(p, a, y-3, 1, 1, INK)
    if loaded:
        for dx, dy in ((4,-16), (11,-17), (14,-15), (8,-15)):
            _gem(p, x+dx, y+dy, ore, 5)
    _box(p, x+2, y-12, 18, 8, INK)
    _box(p, x+3, y-12, 16, 7, STEEL)
    _box(p, x+4, y-10, 15, 5, IRON)
    _box(p, x, y-13, 22, 3, INK)
    _box(p, x+1, y-12, 20, 1, SILVER)
    for a in (x+5, x+15):
        _box(p, a, y-10, 2, 5, STEEL)
        _box(p, a, y-9, 1, 1, SILVER)


def _smelter(p, floor):
    _box(p, 8, floor-45, 12, 32, INK)
    _box(p, 9, floor-44, 10, 32, IRON)
    for y in range(floor-42, floor-26, 5):
        _box(p, 8, y, 12, 2, STEEL)
    _box(p, 3, floor-27, 30, 27, INK)
    for y in range(floor-26, floor-1, 5):
        for x in (4, 11, 18, 25):
            _box(p, x, y, 6, 4, OAK)
            _box(p, x, y, 6, 1, WOOD)
    _box(p, 8, floor-16, 20, 15, INK)
    _box(p, 11, floor-19, 14, 5, INK)
    for x, height in enumerate((7, 11, 8, 14, 10, 7, 11, 8)):
        _box(p, 10+x*2, floor-height-2, 2, height, FIRE)
        _box(p, 10+x*2, floor-height//2-2, 2, height//2, HOT)
    _halo(p, 18, floor-8, 27)


def _chamber(p, rng, i, tier):
    floor = 79+i*100
    roof = floor-52
    stone = STONE[i//2]
    ore = ORE[i]
    _box(p, 5, roof, 145, 52, INK)
    for y in range(roof-1, floor, 10):
        for x in range(-rng.randrange(15), 158, 17):
            _rock(p, x, y+rng.randrange(3), rng.randrange(15, 23), 13, stone)
    _box(p, 0, roof, 160, 52, '#9212081d')
    # Timbered tunnel and a distant opening behind the trolley.
    for x in ((4, 80+i%3*5) if i%2 == 0 else (4,)):
        _box(p, x, roof+21, 31, 31, '#0e1021')
        _box(p, x+5, roof+17, 21, 34, '#0e1021')
        for d in range(3):
            _box(p, x+2+d*4, roof+21+4*d, 27-d*8, 2, stone[1])
            for a in (x+2+d*4, x+27-d*4):
                _box(p, a, roof+21+4*d, 2, 30-4*d, stone[1])
        _beam(p, x, roof+17, 4, 36)
        _beam(p, x+27, roof+17, 4, 36)
        _beam(p, x-2, roof+14, 35, 6)
    if i%2:
        for y in range(roof+10, floor, 5):
            _box(p, 85, y, 15, 2, WOOD)
            _box(p, 85, y, 15, 1, LIGHT)
        for x in (84, 98):
            _box(p, x, roof+10, 3, 42, OAK)
            _box(p, x, roof+10, 1, 42, LIGHT)

    # Broken ceiling, stalactites, glints of shallow roots.
    for x in range(-6, 160, 10):
        y = roof+rng.randrange(-4, 3)
        _rock(p, x, y-6, rng.randrange(14, 24), rng.randrange(9, 16), stone, 1)
        if i < 2:
            for a in range(rng.randrange(2, 8)):
                _box(p, x+a, y+3, 1, rng.randrange(2, 11), rng.choice(('#7c8d45', '#455039')))
        elif i < 6:
            for a in range(4):
                _box(p, x+a, y+4, 1, 9-a*2, stone[2])

    # Exposed mineral face.
    for y in range(roof+5, floor, 9):
        for x in range(129+rng.randrange(8), 160, 12):
            _rock(p, x, y, rng.randrange(16, 24), rng.randrange(12, 19), stone, 1)
    for k in range(16):
        x, y, size = rng.randrange(132, 157), rng.randrange(roof+8, floor-4), rng.randint(4, 7)
        if k < 10+tier*2:
            _gem(p, x, y, ore, size)
    _gem(p, 139, floor-25, ore, 7)

    _beam(p, 0, floor, 160, 7)
    _box(p, 0, floor, 160, 1, SILVER)
    for a in range(0, 160, 8):
        _box(p, a, floor+2, 4, 2, OAK)
    for a in range(2, 160, 11):
        _rock(p, a, floor+5, 14, 11+rng.randrange(8), stone)
    if i in (3, 7):
        _smelter(p, floor)
    else:
        _cart(p, 10, floor, ore, i%3 != 1 or tier >= 1)
    _beam(p, 71, roof+9, 57, 5)
    for lamp in (20, 92):
        _box(p, lamp, roof+10, 1, 11, INK)
        _box(p, lamp-3, roof+19, 7, 9, INK)
        _box(p, lamp-2, roof+21, 5, 5, FIRE)
        _halo(p, lamp, roof+23, 20)


@lru_cache(2)
def _backdrop(tier):
    image = QImage(160, 840, QImage.Format.Format_RGB32)
    image.fill(_color(INK))
    p = QPainter(image)
    rng = Random(4031)
    for y in range(-4, 840, 10):
        stone = STONE[max(0, min(3, y//200))]
        for x in range(-rng.randrange(20), 160, 16):
            _rock(p, x, y+rng.randrange(-2, 2), rng.randint(16, 25), rng.randint(11, 16),
                  stone, rng.randrange(2))
    for i in range(8):
        _chamber(p, rng, i, tier)
    # A continuous shaft and safety ladder through all eight seams.
    _box(p, 38, 0, 36, 804, INK)
    _box(p, 45, 0, 22, 804, '#0d0d20')
    for x in (45, 53, 56, 59, 67):
        _box(p, x, 0, 1, 799, STEEL if x==56 else IRON)
    for x in (38, 69):
        _beam(p, x, -2, 6, 809)
    for y in range(0, 800, 20):
        _box(p, 39, y, 34, 3, '#554252')
        _box(p, 39, y, 34, 1, '#8a6470')
        for x in (40, 70):
            _box(p, x, y+1, 2, 1, SILVER)
    _beam(p, 32, 800, 48, 7)
    for y in (814, 820, 825, 833):
        for x in range(0, 160, 3):
            _box(p, x, y+rng.randrange(4), 3, 2, rng.choice(ORE[7]))
    _box(p, 0, 815, 160, 25, '#64e9310f')
    p.end()
    return image


def _miner(p, x, y, phase, hat):
    # The cap bobs as the miner leans into the rock face.
    swing = max(0, sin(phase*pi)) ** 8
    for a in (x-4, x+2):
        _box(p, a, y-6, 3, 6, '#43678a')
        _box(p, a, y-2, 5, 2, IRON)
    x += round(swing*2)
    y += round(swing*2)
    _box(p, x-4, y-12, 9, 7, '#337296')
    _box(p, x-3, y-12, 6, 6, '#61acd1')
    _box(p, x-5, y-7, 10, 2, OAK)
    _box(p, x, y-7, 2, 2, FIRE)
    _box(p, x-4, y-18, 10, 7, OAK)
    _box(p, x-1, y-18, 7, 5, '#ffc080')
    _box(p, x+4, y-17, 1, 2, INK)
    _box(p, x-5, y-21, 10, 4, hat)
    _box(p, x-3, y-22, 6, 1, HOT)
    _box(p, x-6, y-19, 14, 2, hat)
    _box(p, x+4, y-21, 3, 3, HOT)
    angle = -1.2+swing*.85
    a, b = x+6, y-10
    u, v = a+round(12*cos(angle)), b+round(12*sin(angle))
    _line(p, a, b, u, v, LIGHT, 2)
    dx, dy = round(sin(angle)*5), round(cos(angle)*5)
    _line(p, u-dx, v+dy, u+dx, v-dy, SILVER, 2)
    _box(p, x-2, y-11, 6, 3, hat)
    _box(p, x+3, y-10, 4, 3, '#ffc080')
    if .52 <= phase <= .72:
        offset = round((phase-.52)*40)
        for j in range(3):
            _box(p, x+18-offset, y-16+(j-1)*offset, 2, 2, HOT)


def draw(p, t, level):
    """Draw all eight mine galleries in local coordinates at elapsed time t."""
    tier = min(3, max(0, (level-1)//5))
    p.save()
    p.setClipRect(0, 0, 160, 840, Qt.ClipOperation.IntersectClip)
    p.drawImage(0, 0, _backdrop(tier))
    for i in range(8):
        floor = 79+i*100
        phase = (t*(.8+tier*.08)+i*.31)%1
        _miner(p, 113, floor, phase, '#ffbf30' if i%2 else '#ff6335')
        for x in (20, 92):
            _box(p, x-1, floor-31, 3, 5, HOT if (t*3+x+i)%3 > .5 else '#ffbf32')
        k = (t+i*.7)%2
        if k < .55:
            size = round(3*sin(k*pi/.55))
            _box(p, 142-size, floor-24, size*2+1, 1, '#fffde6')
            _box(p, 142, floor-24-size, 1, size*2+1, '#fffde6')

    # The lift pauses briefly at each floor and reverses at the shaft ends.
    step = (t*(.68+tier*.14))%16
    index, frac = int(step), min(1., (step%1)*1.4)
    frac = frac*frac*(3-2*frac)
    depth = 7-abs(8-index-frac)
    y = round(79+depth*100)
    _cart(p, 45, y-2, ORE[max(0, round(depth))], step >= 8)
    _beam(p, 42, y-27, 28, 5)
    _beam(p, 42, y-2, 28, 5)
    for x in (43, 67):
        _box(p, x, y-24, 2, 25, SILVER)
    for x in range(44, 68, 5):
        _line(p, x, y+1, x+2, y-1, FIRE, 2)
    p.restore()
