"""The alpine headframe and the descending workings. Coordinates are native pixels."""
from functools import lru_cache
from math import cos, sin, pi
from random import Random

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPainter

from art import box, line, poly, glow, worker, truck

ROAD = 88
STEP = 46
INK = '#111326'
STEEL = '#43516a'
SILVER = '#8598b0'
SUN = '#fff9b9'
# Rock shadow, body, rim and the three facets of the local ore.
SEAMS = (
    ('Copper',   '#422634', '#703c36', '#975139', '#b64926', '#f77f30', '#ffe391'),
    ('Iron',     '#282235', '#443848', '#645462', '#66738f', '#94aec9', '#ecffff'),
    ('Amethyst', '#231c40', '#392957', '#553371', '#7628c5', '#cb61f9', '#ffd3ff'),
    ('Gold',     '#1c2133', '#343344', '#554457', '#c26922', '#ffc02f', '#fff89c'),
    ('Magma',    '#381831', '#602035', '#922d32', '#ca261e', '#ff6b1d', '#fff382'),
    ('Cobalt',   '#121d36', '#233451', '#354c72', '#3358cf', '#4b9bfc', '#c1ffff'),
    ('Emerald',  '#122432', '#1a3948', '#24545e', '#0f9889', '#3beab4', '#dbffcb'),
    ('Obsidian', '#16142d', '#262339', '#47375e', '#5729a6', '#8763ef', '#b0ccff'),
    ('Diamond',  '#192036', '#2b304e', '#394669', '#1c9ac7', '#5adfee', '#ffffff'),
)


def stratum(layer):
    return SEAMS[(layer - 1) % len(SEAMS)][0]


def length(game):
    return ROAD + round(game.depth * STEP / 10) + 66


def _start(h):
    image = QImage(90, h, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(0)
    return image, QPainter(image)


def _tone(night, day, light):
    return '#' + ''.join(f'{round(a + light * (b - a)):02x}' for a, b in zip(night, day))


@lru_cache(12)
def _sky(light):
    image, p = _start(ROAD)
    for y in range(0, 66, 2):
        day = (49 + 3*y, 166 + y, 216 + y//2)
        dusk = (min(255, 87 + y*5), 57 + y*2, 152 - y)
        night = (14 + y, 18 + y // 2, 51 + y)
        color = _tone(night, dusk, light*2) if light < .5 else _tone(dusk, day, 2*light-1)
        box(p, 0, y, 90, 2, color)
    if light < .45:
        rng = Random(7)
        for _ in range(27):
            box(p, rng.randrange(90), rng.randrange(40), 1, 1, rng.choice(('#bde7fe', '#7badea', '#ffe2aa')))
    glow(p, 26, 17, 21, '#7affed99' if light > .45 else '#5266e3ff')
    for dy, w in enumerate((4, 8, 10, 10, 12, 12, 12, 12, 10, 10, 8, 4)):
        box(p, 26-w//2, 11+dy, w, 1, SUN if light > .45 else '#cfffff')
    if light < .45:
        box(p, 21, 14, 2, 3, '#96c7e8')
        box(p, 25, 19, 3, 2, '#96c7e8')
    p.end()
    return image


def _pine(p, x, y, h, palette):
    for j in range(3):
        top = y - h + int(j*h*.21)
        end = top + int(h*(.4+.055*j))
        for row in range(top, end):
            w = (row - top)*2//5
            box(p, x-w, row, 1+w*2, 1, palette[0 if row == end-1 else 1])
            if (row + x) % 4:
                box(p, x-w, row, max(1, w), 1, palette[2])
    box(p, x-1, y-1, 2, 3, palette[0])


@lru_cache(12)
def _hills(light):
    image, p = _start(ROAD)
    rng = Random(112)
    for x, y, w in ((-2, 22, 30), (77, 19, 38), (45, 31, 25), (11, 29, 35)):
        for i in range(-w, w):
            a = abs(i)
            top = round(y + 1.15*a + sin(i)*1.3)
            snow = y + w*.39 + 3*sin(i*.6) + rng.randrange(3)
            shade = i > (sin(i*.3) - 1) * 3
            color = _tone((33, 43, 87), (68, 128, 172) if shade else (97, 157, 188), light)
            cap = _tone((91, 110, 171), (169, 220, 232) if shade else (255, 251, 234), light)
            box(p, x+i, top, 1, 78-top, color)
            if top < snow:
                box(p, x+i, top, 1, round(snow-top), cap)
            if a < 15 and i%5 == 1:
                line(p, x+i, top+2, x+i-4, top+11, color)
    for i in range(3):
        palette = (
            _tone((19, 25, 56), (22, 68, 87), light),
            _tone((22, 34, 68), (31, 120-i*18, 127-i*17), light),
            _tone((32, 51, 85), (62, 154-i*18, 144-i*17), light),
        )
        for x in range(-2, 99, 5+i):
            y = int(56+sin(x*.065 + i)*5 + i*10)
            box(p, x-4, y, 12, 90-y, palette[1])
            _pine(p, x, y+1, rng.randrange(8, 16+4*i), palette)
    for x, h in ((5, 42), (86, 47), (77, 30), (1, 29), (88, 32)):
        _pine(p, x, 82, h, ('#0f2333', _tone((14, 39, 55), (12, 82, 73), light),
                             _tone((25, 67, 77), (29, 127, 81), light)))
    p.end()
    return image


@lru_cache(1)
def _buildings():
    image, p = _start(ROAD)
    # The raised timber hoist carries a sheave over the open shaft.
    for y in range(42, 79, 12):
        line(p, 58, y, 73, y+11, INK)
        line(p, 58, y+1, 73, y+12, '#804034')
        line(p, 58, y+11, 73, y, INK)
        line(p, 58, y+12, 73, y+1, '#c1703c')
        box(p, 56, y, 20, 3, INK)
        box(p, 56, y, 20, 1, '#ecaa59')
    for x in (56, 73):
        box(p, x, 40, 4, 41, INK)
        box(p, x+1, 40, 2, 41, '#9c4931')
        box(p, x+1, 40, 1, 41, '#ed9450')
        for y in (51, 63, 75):
            box(p, x, y, 4, 3, INK)
            box(p, x+1, y, 2, 1, SILVER)
    for x in (63, 70):
        box(p, x, 37, 1, 45, INK)
    line(p, 35, 57, 64, 32, '#332437')
    line(p, 37, 60, 64, 34, '#332437')
    box(p, 54, 40, 25, 5, INK)
    box(p, 54, 40, 25, 2, '#da8c45')
    box(p, 55, 29, 22, 2, INK)
    box(p, 56, 27, 20, 2, '#ae3427')
    box(p, 58, 26, 16, 2, '#ff6941')
    for x in (56, 75):
        box(p, x, 31, 2, 9, INK)
    box(p, 61, 15, 1, 12, INK)
    box(p, 62, 16, 8, 5, '#be3330')
    box(p, 62, 16, 8, 2, '#ff6942')
    # Office pitched roof, stacked logs, glazed panes, chimney and door.
    box(p, 12, 56, 34, 25, INK)
    for y in range(57, 80, 3):
        box(p, 13, y, 32, 2, '#a65632')
        box(p, 13, y, 30, 1, '#d98947')
    box(p, 33, 65, 9, 16, INK)
    box(p, 34, 66, 7, 14, '#713735')
    box(p, 35, 67, 5, 5, '#ff9d3e')
    box(p, 35, 74, 1, 1, SUN)
    for x in (16, 24):
        box(p, x, 65, 7, 10, INK)
        box(p, x+1, 66, 5, 6, '#ffbc42')
        box(p, x+1, 69, 5, 3, SUN)
        box(p, x+3, 66, 1, 6, '#8c3e2c')
        box(p, x, 73, 7, 1, '#f5ab52')
    box(p, 34, 41, 5, 15, INK)
    box(p, 35, 42, 3, 14, '#913831')
    box(p, 33, 40, 7, 3, INK)
    box(p, 34, 40, 5, 1, '#fc8952')
    for i in range(15):
        x, y = 23-i, 47+i
        box(p, x, y, 13+2*i, 3, INK)
        box(p, x+1, y, 11+2*i, 1, ('#ff7449', '#dd4234', '#b82c2c')[i%3])
        box(p, x+1, y, 2, 1, '#ffc465')
        box(p, 34+i, y, 1, 1, '#812837')
    box(p, 18, 54, 17, 9, INK)
    box(p, 19, 55, 15, 7, '#874532')
    for a in (-1, 1):
        line(p, 26-3*a, 61, 26+2*a, 56, '#ffd16f')
        line(p, 26+a, 56, 26+4*a, 58, '#ffecc7')
    glow(p, 23, 69, 13, '#45ffa843')
    for x in (0, 47, 78):
        box(p, x, 77, 12, 5, '#145237')
        box(p, x+2, 75, 9, 5, '#39853c')
        box(p, x+2, 75, 7, 1, '#90c943')
    box(p, 0, 80, 90, 8, '#583534')
    box(p, 0, 80, 90, 2, '#a3ce4d')
    box(p, 0, 82, 90, 1, '#53893c')
    box(p, 0, 84, 90, 4, '#a05b3b')
    for x in range(1, 90, 8):
        box(p, x, 86-x%3, 3, 1, '#df9751')
    p.end()
    return image


def _surface(p, t, daylight):
    light = round(daylight*10)/10
    p.drawImage(0, 0, _sky(light))
    cloud = _tone((47, 53, 100), (247, 253, 242), light)
    for i in range(4):
        x = int((t*(.7+i*.18) + 44*i + 4) % 124) - 27
        y = (12, 26, 7, 21)[i]
        for dx, dy, w in ((0, 0, 28), (4, -2, 20), (10, -4, 10), (12, -6, 6), (3, 2, 18)):
            box(p, x+dx, y+dy, w, 2, cloud)
    if 60 <= t%300 < 75:
        x = int((t%300-60)*9)-20
        for i in range(14):
            box(p, x-i, 15-i//3, 2, 1, '#ed8eff' if i>6 else '#fffab7')
        glow(p, x, 15, 13, '#baff56ff')
        _spark(p, x, 15)
    elif light > .45:
        for bird in range(3):
            x = round(t*4 + 36 - bird*8) % 155
            y = 10 - bird*2 + round(2*sin(.9*t+bird))
            flap = round(sin(8*t+bird))
            for side in (-1, 1):
                line(p, x, y, x+side*2, y+flap, '#294568')
    p.drawImage(0, 0, _hills(light))
    for i in range(5):
        age = (t*.55 + i*.2) % 1
        size = round(3 + age*5)
        color = '#' + f'{round(215*(1-age)):02x}' + 'eef9ff'
        box(p, round(35+age*13), round(41-age*20)-size, size, size, color)
    p.drawImage(0, 0, _buildings())
    for r, c in ((4, INK), (3, '#eba44b'), (2, STEEL)):
        box(p, 66-r, 35-r, 2*r+1, 2*r+1, c)
    for i in range(4):
        a = t*2 + i*pi/2
        line(p, 66, 35, 66+round(3*cos(a)), 35+round(3*sin(a)), '#d2dae2')
    box(p, 70, 17 + round(sin(t*4)), 3, 4, '#f14536')
    if t%20 < 4:
        truck(p, round(42+63*(t%20)/4), ROAD)


def _spark(p, x, y):
    box(p, x-2, y, 5, 1, SUN)
    box(p, x, y-2, 1, 5, SUN)
    box(p, x, y, 1, 1, '#ffffff')


def _vein(p, x, y, seam, rng, size=4):
    """A scatter of mineral shards in a shallow crescent."""
    a, b, c = seam[-3:]
    for i in range(size):
        dx = x + i*3
        dy = y + rng.randrange(-2, 2)
        h = rng.randrange(3, 7)
        box(p, dx-1, dy-1, 5, h, seam[1])
        box(p, dx, dy-1, 3, h, a)
        box(p, dx, dy, 2, h-2, b)
        box(p, dx+1, dy-1, 2, 1, c)


def _rock(p, y, h, seam, seed):
    rng = Random(seed)
    base, stone, rim = seam[1:4]
    box(p, 0, y, 90, h, base)
    row = y-1
    while row < y+h:
        x = -rng.randrange(10)
        rh = rng.randrange(5, 10)
        while x < 90:
            w = rng.randrange(6, 16)
            yy = row + rng.randrange(2)
            d = rng.randrange(1, 3)
            color = rng.choice((stone, stone, stone, base))
            box(p, x+d, yy, w-2*d, rh-1, color)
            box(p, x, yy+1, w-1, rh-3, color)
            if color == stone:
                box(p, x+d, yy, w//2, 1, rim)
                if rng.randrange(3):
                    box(p, x+1, yy+1, 1, 2, rim)
                for _ in range(2):
                    box(p, x+rng.randrange(w), yy+rng.randrange(1, rh), 2, 1, base)
            x += w
        row += rh
    for i in range(5, h-1, 14):
        # Leave the first vein clear of the shaft and its uprights.
        _vein(p, rng.randrange(4, 39 if i == 5 else 70), y+i, seam, rng, rng.randrange(3, 7))


def _crystal(p, x, y, width, h, seam, tilt):
    a, b, c = seam[-3:]
    poly(p, [(x-width, y), (x-width+tilt, y-h+4), (x+tilt, y-h),
             (x+width+tilt, y-h+3), (x+width, y)], a)
    poly(p, [(x-width, y), (x-width+tilt, y-h+4), (x+tilt, y-h), (x, y)], b)
    line(p, x-width+tilt, y-h+4, x+tilt, y-h, c)
    line(p, x+tilt, y-h, x+tilt//2, y-h//2, c)


def _shaft(p):
    box(p, 57, 0, 20, STEP, '#0b1021')
    for k in range(0, STEP, 11):
        line(p, 59, k, 74, k+10, '#222338')
        line(p, 59, k+10, 74, k, '#222338')
        box(p, 59, k+10, 16, 1, '#343247')
    box(p, 66, 0, 1, STEP, '#9a5832')
    for x in (56, 75):
        box(p, x, 0, 3, STEP, INK)
        box(p, x+1, 0, 1, STEP, STEEL)
        for y in (3, 25, 42):
            box(p, x-1, y, 5, 3, INK)
            box(p, x-1, y, 4, 1, SILVER)
            box(p, x, y+1, 3, 1, STEEL)
    for x in (79, 83):
        box(p, x, 0, 3, STEP, INK)
        box(p, x, 0, 1, STEP, '#af603a' if x==79 else '#567199')
    for y in (15, 35):
        box(p, 78, y, 9, 4, INK)
        box(p, 79, y+1, 7, 2, '#5a5c73')
        box(p, 79, y+1, 5, 1, '#848195')


def _beam(p, x):
    box(p, x, 15, 5, 28, INK)
    box(p, x+1, 15, 3, 27, '#883e2d')
    box(p, x+1, 16, 1, 25, '#d9823f')
    for y in (18, 36):
        box(p, x, y, 5, 3, '#413046')
        box(p, x, y, 4, 1, '#896466')
        box(p, x+1, y+1, 1, 1, '#e9ab6a')


def _lamp_x(index):
    return (34, 24, 30, 40)[index%4]


@lru_cache(48)
def _gallery(index):
    seam = SEAMS[index % len(SEAMS)]
    image, p = _start(STEP)
    rng = Random(index)
    _rock(p, 0, STEP, seam, index)
    # Darkness between struts, with timbers silhouetted in the distance.
    box(p, 6, 16, 51, 28, INK)
    for x in range(9, 56, 7):
        box(p, x, 22, 5, 19, rng.choice((seam[1], '#211a2a', '#221d31')))
    for y in (26, 37):
        box(p, 10, y, 44, 2, '#141322')
    for j in range(6):
        x = rng.randrange(5, 47)
        box(p, x, 18, 6, rng.randrange(3, 7), '#191625')
    for x, d in ((9, 1), (50, -1)):
        for k in range(3):
            line(p, x, 26+k, x+d*10, 16+k, ('#603033', '#a85b36', '#341e2a')[k])
    _beam(p, 7)
    _beam(p, 49)
    box(p, 5, 13, 51, 5, INK)
    box(p, 6, 14, 49, 3, '#83412c')
    box(p, 6, 14, 49, 1, '#da833e')
    for x in (7, 19, 38, 50):
        box(p, x, 15, 2, 1, '#351f2b')
    for x in range(10, 54):
        y = int(17 + abs(sin((x-10)*pi/22))*4)
        box(p, x, y, 1, 1, '#090c1d')
    lx = _lamp_x(index)
    box(p, lx, 17, 1, 5, '#777081')
    box(p, lx-2, 21, 5, 6, INK)
    box(p, lx-2, 21, 5, 1, '#fba032')
    box(p, lx-1, 22, 3, 4, '#ff9a26')
    box(p, lx, 22, 1, 3, SUN)
    # Some seams grow large crystals. Magma flows over the left wall.
    if seam[0] in ('Amethyst', 'Cobalt', 'Obsidian', 'Emerald', 'Diamond'):
        glow(p, 9, 34, 18, seam[-2])
        _crystal(p, 6, 42, 4, 20, seam, -3)
        _crystal(p, 9, 42, 3, 17, seam, 4)
        _crystal(p, 4, 42, 3, 11, seam, -3)
        _crystal(p, 12, 42, 2, 8, seam, 3)
    elif seam[0] == 'Magma':
        for x in range(11):
            box(p, x, 25+int(sin(x)*2), 1, 17, seam[4+x%2])
        box(p, 0, 40, 20, 2, seam[-2])
        glow(p, 5, 35, 24, '#dcff4521')
    else:
        _vein(p, 0, 32, seam, rng, 4)
    # Rail bed runs into the elevator.
    box(p, 4, 41, 55, 5, INK)
    box(p, 4, 42, 55, 1, '#968391')
    box(p, 4, 43, 55, 2, '#56353b')
    for x in range(4, 55, 7):
        box(p, x, 43, 4, 3, '#85442e')
        box(p, x, 43, 4, 1, '#d37a3d')
    _shaft(p)
    p.end()
    return image


def _cart(p, x, y, seam, loaded):
    if loaded:
        for dx, dy in ((-5, 3), (-2, 0), (1, 1), (3, 2)):
            box(p, x+dx, y+dy, 4, 4, seam[-3])
            box(p, x+dx, y+dy, 3, 2, seam[-2])
            box(p, x+dx, y+dy, 2, 1, seam[-1])
    box(p, x-7, y+4, 15, 7, INK)
    box(p, x-6, y+5, 13, 5, STEEL)
    box(p, x-7, y+4, 15, 1, '#c6d4dd')
    box(p, x-5, y+6, 11, 1, SILVER)
    for dx in (-4, 4):
        box(p, x+dx-2, y+10, 5, 4, INK)
        box(p, x+dx-1, y+11, 3, 2, SILVER)
        box(p, x+dx, y+11, 1, 1, STEEL)
        box(p, x+dx, y+8, 1, 1, '#ffe8bc')


def _compressor(p, t):
    box(p, 33, 28, 19, 13, INK)
    box(p, 34, 29, 17, 11, '#ad5127')
    box(p, 34, 29, 17, 2, '#fbac3d')
    for x in (36, 39, 42):
        box(p, x, 34, 2, 5, INK)
    box(p, 45, 22, 5, 13, INK)
    box(p, 46, 23, 3, 9, SILVER)
    box(p, 46, 24, 2, 8, STEEL)
    box(p, 44, 28+round(sin(t*4)*2), 7, 6, INK)
    box(p, 44, 28+round(sin(t*4)*2), 6, 3, '#b1c6d9')
    box(p, 36, 31, 4, 1, '#66f4ab' if int(t*3)%2 else '#00bdb8')
    for j in range(3):
        dy = round(((t+j*.4)%1.2)*6)
        box(p, 47+dy//2, 22-dy, 2, 2, '#80c8dddf')


def _lift(p, y):
    box(p, 59, y, 16, 23, INK)
    box(p, 60, y+1, 14, 21, '#7b462b')
    box(p, 61, y+3, 12, 17, '#352537')
    box(p, 63, y+3, 8, 1, SUN)
    glow(p, 67, y+6, 11, '#a0ffa229')
    _cart(p, 66, y+5, SEAMS[1], True)
    for x in (60, 73):
        box(p, x, y, 1, 22, '#f4862b')
    box(p, 59, y+18, 16, 4, '#f7a837')
    for i in range(59, 74, 5):
        line(p, i, y+21, i+3, y+18, INK)
        line(p, i+1, y+21, i+4, y+18, INK)
    box(p, 59, y+22, 16, 1, SILVER)


def _room(p, index, t, focus):
    seam = SEAMS[index % len(SEAMS)]
    p.drawImage(0, 0, _gallery(index % 36))
    lx = _lamp_x(index)
    glow(p, lx, 24, 17+sin(t*4+index), '#a3ff7926')
    box(p, lx, 23, 1, 2, SUN)
    if focus == 'Drill' or (not focus and index%3 == 1):
        _compressor(p, t)
    else:
        cycle = (t*.1+index*.23)%1
        _cart(p, round(44-8*cos(cycle*2*pi)), 28, seam, cycle < .5)
    if seam[0] == 'Magma':
        for i in (2, 5, 9):
            box(p, i, 26+round((t*7+i)%13), 1, 3, SUN)
    elif int(t*3 + index*6)%17==0:
        _spark(p, 7, 32)
    for j in range(3):
        x = lx + round(6*sin(t*1.2+j*4))
        y = 31 + round(5*cos(t+j*2))
        box(p, x, y, 1, 1, '#aaffda6e')


def _miner(p, index, i, t, focus, resting):
    x = 22
    if resting:
        pose = 'sit'
        # Coffee and a curl of steam.
        box(p, 26, 36, 3, 3, '#b4d9e9')
        box(p, 26, 36, 3, 1, '#fffafa')
        for j in range(2):
            box(p, 27+j, 34-int((2*t+j)%4), 1, 1, '#9fe3f8ff')
    elif focus == 'Haul':
        pose = 'walk'
        x = round(32-8*cos((t*.1+index*.23)*2*pi))
    elif focus == 'Drill':
        pose = 'work'
        x = 27
    else:
        pose = 'dig'
    worker(p, x, 42, i, t, pose, pose == 'dig')
    return x


@lru_cache(18)
def _deposit(index):
    """Undisturbed rock in the space beneath the rig on tall monitors."""
    image, p = _start(STEP)
    seam = SEAMS[index % len(SEAMS)]
    _rock(p, 0, STEP, seam, index+99)
    rng = Random(index)
    x = rng.randrange(15, 75)
    if seam[0] in ('Magma', 'Emerald'):
        # Subterranean pools, either lava or a phosphorescent lake.
        for col in range(5, 85):
            d = abs(col-45)/40
            top = 10 + int(d*d*17+3*sin(col*.3))
            bottom = 40-int(d*d*9)
            box(p, col, top, 1, bottom-top, INK)
            box(p, col, 30, 1, bottom-30, seam[-3])
            box(p, col, 29, 1, 2, seam[-2])
            if col%8 < 3:
                box(p, col, 29, 1, 1, seam[-1])
        for j in range(9):
            x = rng.randrange(7, 77)
            h = rng.randrange(1, 10)
            poly(p, [(x-3, 8), (x, 11+h), (x+3, 8)], seam[2])
            line(p, x-2, 9, x, 11+h, seam[1])
            box(p, rng.randrange(18, 67), rng.randrange(31, 35), rng.randrange(2, 7), 1, seam[-2])
        for x in (20, 38, 60, 73):
            glow(p, x, 29, 15, seam[-2])
    elif seam[0] in ('Iron', 'Copper', 'Gold'):
        # A narrow, faulted mineral band.
        for j in range(10):
            y = rng.randrange(27, 32)-j*2
            _vein(p, 3+j*8, y, seam, rng, 3)
    elif seam[0] == 'Obsidian':
        # Fossil beneath the final crystal layer.
        bone = '#afa190'
        box(p, 22, 16, 14, 10, bone)
        box(p, 18, 21, 12, 6, bone)
        box(p, 27, 18, 5, 4, INK)
        for j in range(3):
            box(p, 19+j*4, 26, 2, 3, bone)
        for j in range(17):
            x = 37+j*3
            y = 22-round(6*sin(j/2.7))
            box(p, x, y, 2, 2, bone)
            if j < 10:
                line(p, x, y+3, x+3, y+7, bone)
                line(p, x+3, y+7, x+2, y+12, bone)
    else:
        glow(p, x, 22, 23, seam[-3])
        _crystal(p, x, 32, 5, 23, seam, rng.choice((-5, 5)))
        _crystal(p, x+6, 33, 4, 18, seam, 8)
        _crystal(p, x-5, 32, 3, 11, seam, -4)
        _vein(p, x-9, 31, seam, rng, 7)
    p.end()
    return image


@lru_cache(1)
def _drill_body():
    image, p = _start(42)
    for x in (12, 70):
        box(p, x, 20, 8, 16, INK)
        box(p, x+1, 21, 6, 13, STEEL)
        for y in range(22, 34, 3):
            box(p, x+1, y, 6, 1, SILVER)
    # Power lines and grille.
    for i in (0, 1, 2):
        color = (INK, '#de542a', INK)[i]
        line(p, 64+i, 0, 54+i, 10, color)
        line(p, 54+i, 10, 54+i, 16, color)
    box(p, 18, 18, 54, 15, INK)
    box(p, 20, 19, 50, 11, '#c15828')
    box(p, 20, 19, 50, 3, '#ffbf30')
    box(p, 20, 19, 50, 1, '#fff89f')
    for x in (21, 60):
        box(p, x, 22, 9, 7, '#71403a')
        for dx in range(1, 9, 2):
            box(p, x+dx, 23, 1, 5, INK)
        box(p, x, 32, 9, 2, '#e86928')
        box(p, x+2, 32, 5, 2, SUN)
    box(p, 27, 12, 33, 10, INK)
    box(p, 28, 13, 30, 7, '#a34a22')
    box(p, 28, 13, 30, 3, '#fea734')
    for x in (31, 55):
        box(p, x, 10, 4, 3, INK)
        box(p, x+1, 10, 2, 2, '#ff4921')
    box(p, 34, 6, 20, 16, INK)
    box(p, 35, 7, 18, 14, '#dd7c26')
    box(p, 35, 7, 18, 2, '#ffdb54')
    box(p, 36, 9, 16, 10, INK)
    box(p, 37, 10, 14, 8, '#205183')
    box(p, 37, 10, 14, 3, '#70dcde')
    for x in (41, 49):
        line(p, x, 10, x-4, 16, '#50a5bb')
    box(p, 44, 10, 1, 8, INK)
    box(p, 33, 22, 24, 11, INK)
    box(p, 34, 23, 22, 7, '#e2982c')
    box(p, 34, 23, 22, 1, '#fff380')
    for x in (34, 41, 48):
        for i in range(4):
            line(p, x+i, 29, x+i+4, 24, INK)
    box(p, 34, 31, 22, 2, STEEL)
    box(p, 35, 31, 20, 1, SILVER)
    p.end()
    return image


def _front(p, xtra, t, special):
    # The chamber lengthens as the bit advances to the next gallery.
    box(p, 13, 0, 64, 37+xtra, INK)
    box(p, 17, 0, 56, 37+xtra, '#1b182e')
    for x in (28, 44, 60):
        box(p, x, 0, 2, 22+xtra, STEEL)
    for y in range(0, xtra+3, 11):
        box(p, 13, y, 64, 3, INK)
        box(p, 13, y, 64, 1, '#825037')
        for x in (13, 70):
            box(p, x, y, 7, 11, STEEL)
            box(p, x+2, y, 4, 10, INK)
            line(p, x+1, y+1, x+5, y+9, SILVER)
    p.save()
    p.translate(0, xtra)
    box(p, 25, 35, 40, 9, INK)
    glow(p, 45, 43, 28, '#ceff5012')
    for i in range(14):
        w = 13-i
        box(p, 44-w, 33+i, w*2+1, 1, INK)
        box(p, 45-w, 33+i, w, 1, '#7a90ab')
        box(p, 45, 33+i, w, 1, STEEL)
        for j in range(-w+1, w):
            if (j+2*i+int(t*16)) % 8 < 3:
                box(p, 45+j, 33+i, 1, 1, ('#e7f5ff' if j < 0 else '#8eb0c3'))
    p.drawImage(0, int(t*8)%2, _drill_body())
    for x in (31, 55):
        if int(t*3+x/8)%2:
            glow(p, x, 11, 9, '#c0ff5028')
        glow(p, x-6 if x == 31 else x+9, 34, 11, '#d5ffbb24')
    for i in range(19):
        a = ((t*1.4+i*.33)%1)
        x = 45 + (-1 if i%2 else 1)*round(5+a*(11+i%12))
        y = 45 + round(3*a - sin(a*pi)*(4+i%8))
        box(p, x, y, 2 if i%2 else 1, 1, (SUN, '#f98720', '#d65a24')[i%3])
    glow(p, 45, 46, 12, '#b2ffce32')
    if special:
        glow(p, 45, 54, 22, '#b2fc8eff')
        _crystal(p, 45, 60, 5, 12, SEAMS[2], 1)
        _spark(p, 44, 50+round(sin(t*4)))
    p.restore()


def draw(p, height, offset, game, t, daylight):
    """Paint only visible galleries, even on a shaft several kilometres deep."""
    height = round(height)
    offset = round(offset)
    p.save()
    p.setClipRect(0, 0, 90, height, Qt.ClipOperation.IntersectClip)
    hits = []
    count = int(game.depth // 10)
    top = ROAD - offset
    base = top + count*STEP
    extra = length(game) - 66 - offset - base
    if top > 0:
        p.save()
        p.translate(0, -offset)
        _surface(p, t, daylight)
        p.restore()

    workers = len(game.workers)//2
    first = max(0, -top//STEP)
    last = min(count, (height-top+STEP-1)//STEP)
    for index in range(first, last):
        y = top + index*STEP
        p.save()
        p.translate(0, y)
        slot = index - max(0, count-workers)
        i = slot*2
        focus = game.workers[i].focus if 0 <= slot < workers else None
        _room(p, index, t, focus)
        if focus:
            x = _miner(p, index, i, t, focus, game.resting(i))
            hits.append((i, x, y+34))
        p.restore()
    # Cages are spaced evenly on the cable and rise in tandem.
    period = STEP * 5
    phase = round((95 - t*14) % period)
    y = top + phase - 22
    if y < -22:
        y += ((-y-1)//period)*period
    p.save()
    p.setClipRect(0, max(0, top), 90, min(base, height)-max(0, top), Qt.ClipOperation.IntersectClip)
    while y < min(base, height):
        _lift(p, y)
        y += period
    p.restore()

    if base < height:
        for i in range((height-base+STEP-1)//STEP):
            p.drawImage(0, base+i*STEP, _deposit((count+i)%18))
        p.save()
        p.translate(0, base)
        _front(p, extra, t, 60 <= t%300 < 75)
        p.restore()
    p.restore()
    return hits
