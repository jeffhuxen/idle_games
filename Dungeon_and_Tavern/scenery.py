"""80 × 72 cutaway dioramas. Coordinates and strokes are in source pixels.

The expensive masonry, joinery and scenery are cached separately from the
animation cels. Return cheap implicit copies so painting actors is safe.
"""
from functools import lru_cache
from random import Random

from PyQt6.QtGui import QColor, QImage, QPainter, QRadialGradient
from balance import BOSS_EVERY, SCENES

INK = '#141827'
WALNUT = '#382126'
OAK = '#845039'
GOLD = '#ffc36b'
CREAM = '#fff2d2'
POOL = '#62d6c0'


@lru_cache(512)
def _color(code):
    return QColor(code)


class _Canvas:
    def __init__(self, base=None):
        if base is None:
            self.img = QImage(80, 72, QImage.Format.Format_ARGB32_Premultiplied)
            self.img.fill(_color(INK))
        else:
            self.img = QImage(base)
        self.painter = QPainter(self.img)

    def r(self, x, y, w, h, color):
        self.painter.fillRect(x, y, w, h, _color(color))

    def p(self, x, y, color):
        self.r(x, y, 1, 1, color)

    def l(self, x, y, u, v, color):
        self.painter.setPen(_color(color))
        self.painter.drawLine(x, y, u, v)

    def stamp(self, x, y, pattern, colors):
        for j, row in enumerate(pattern.split()):
            for i, token in enumerate(row):
                if token != '.':
                    self.p(x + i, y + j, colors[token])

    def glow(self, x, y, radius, color, alpha):
        gradient = QRadialGradient(x + .5, y + .5, radius)
        tint = QColor(color)
        for stop, strength in ((0, alpha), (.4, alpha // 2), (1, 0)):
            tint.setAlpha(strength)
            gradient.setColorAt(stop, tint)
        self.painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        self.painter.fillRect(0, 0, 80, 72, gradient)
        self.painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)

    def finish(self):
        self.painter.end()
        return self.img


def _arch(d, x, y, half, bottom, c):
    # Rounded shoulders of the arch grow in 1px steps.
    for i in range(half):
        span = int((half**2 - (half - i - .5)**2)**.5)
        d.r(x - span, y + i, span * 2 + 1, 1, c)
    d.r(x - half, y + half, half * 2 + 1, bottom - y - half + 1, c)


def _chain(d, x, y, stop):
    d.r(x, y, 1, stop - y, '#161326')
    for j in range(y, stop - 1, 4):
        d.r(x - 1, j, 3, 3, '#201d2a')
        d.r(x - 1, j, 1, 2, '#72625c')


def _lantern(d, x, y, lit=True, teal=False):
    d.stamp(x - 4, y - 6, """
        ...sss...
        ..shhhs..
        .shtttts.
        sbbbbbbbs
        .saahkbs.
        .saahkbs.
        .saahkbs.
        .saahkbs.
        .skkkbbs.
        .shhttts.
        ..sbbbs..
        ....s....
    """, dict(s='#1c1522', h='#e09258' if not teal else '#a4b6bc', t='#99533d' if not teal else '#667a87',
              b='#49303a', a=(CREAM if not teal else '#defff0') if lit else '#63504c',
              k=(GOLD if not teal else POOL) if lit else WALNUT))
    if lit:
        d.glow(x, y, 17, '#ff7d1e' if not teal else '#1cdcc5', 128)


def _barrel(d, x, y, cracked=False):
    d.stamp(x, y - 13, """
        ..sssssssss..
        .shhhhhhhhhs.
        .sgfggfggfsb.
        sggbggbffbbs.
        sthhhhtttmms.
        sbggfffffbbs.
        sghfggbffbbs.
        sghfggbffbbs.
        sghfggbffbbs.
        sbggfffffbbs.
        sthhhttttmms.
        .sgfggbffbs..
        .sffbbbbbbs..
        ..ssssssss...
    """, dict(s='#1c1522', h='#bd8553', g='#8d503a', f='#653737', b='#482639',
              t='#707078', m='#4e4658'))
    if cracked:
        d.l(x + 5, y - 12, x + 3, y - 7, INK)
        d.l(x + 3, y - 7, x + 5, y - 6, INK)
        d.l(x + 5, y - 6, x + 4, y - 4, INK)


def _stairs(d, right, oak=False):
    # A dark stringer with a gilded nosing along each tread.
    dark, side, top, rim = ((WALNUT, '#623433', '#9d5434', '#dc894c') if oak
                            else ('#101326', '#20273b', '#38465c', '#637586'))
    step = -1 if right else 1
    x = 76 if right else 3
    for i in range(11):
        xx = x + step * i * 2
        y = 13 + i * 4
        d.r(xx - 3, y, 7, 7, dark)
        d.r(xx - 2, y + 1, 5, 3, side)
        d.r(xx - 3, y, 7, 2, top)
        d.r(xx - 3, y, 6, 1, rim)
        if i % 5 == 0:
            d.r(xx - 1, y - 10, 2, 11, dark)
            d.r(xx - 1, y - 10, 1, 10, top)
    d.l(x, 4, x + step * 20, 44, dark)
    d.l(x, 3, x + step * 20, 43, top)


def _sky(d, hour, bottom):
    sun = 7 <= hour < 18
    sunset = hour in (6, 18, 19)
    colors = (('#629bc7', '#7dbbda', '#9edbe4', '#def6dd', '#93beca', '#46748a') if sun else
              ('#66558d', '#af6790', '#e48673', '#ffce85', '#985378', '#513f68') if sunset else
              ('#1a2245', '#243260', '#344d7c', '#456598', '#353b62', '#212a4a'))
    for i, c in enumerate(colors[:4]):
        d.r(0, i * bottom // 4, 80, bottom // 4 + 1, c)
    if not sun and not sunset:
        for x, y in ((6, 7), (18, 3), (33, 5), (53, 8), (74, 2), (64, 10)):
            d.p(x, y, CREAM)
        _arch(d, 67, 4, 3, 8, CREAM)
        d.r(65, 9, 5, 1, CREAM)
        d.r(66, 10, 3, 1, CREAM)
        d.r(68, 4, 3, 4, colors[0])
    else:
        for x, y in ((4, 9), (51, 4), (21, 19), (67, 12)):
            d.r(x, y, 15, 1, colors[3])
            d.r(x + 4, y - 1, 8, 2, colors[3])
            d.r(x + 6, y - 2, 4, 1, colors[3])
    for layer in range(2):
        rng = Random(layer)
        for x in range(0, 80, 5):
            y = bottom - rng.randrange(6, 16) + layer * 6
            for j in range(min(10, bottom - y)):
                w = j // 2
                d.r(x - w, y + j, 1 + w * 2, bottom - y - j, colors[4 + layer])


def _entrance(d, cleared):
    _sky(d, 10, 42)
    # Crumbling gatehouse and a distant keep.
    for x, y in ((24, 18), (32, 11), (37, 21), (44, 16)):
        d.r(x, y, 6, 21, '#617d9a')
        d.r(x, y, 2, 18, '#aababa')
        d.r(x + 3, y + 3, 1, 3, '#2e456a')
        for i in range(8):
            d.r(x + 3 - i // 2, y + i - 8, 1 + i // 2 * 2, 1, '#47537b')
    d.r(35, 2, 1, 4, '#47537b')
    d.r(36, 2, 4, 2, '#ab4149')
    rng = Random(0)
    for x in range(0, 80, 2):
        height = int((abs(40 - x) / 40)**3 * 25) + rng.randrange(1, 8)
        for i, c in enumerate(('#509082', '#2b645c', '#133a43')):
            d.r(x, 39 - height + i * rng.randrange(3, 5), 3, height + 8, c)
    d.r(0, 42, 80, 30, '#243247')
    for j in range(4):
        for x in range(-5 * (j % 2), 80, 10):
            d.r(x, 43 + j * 5, 9, 4, rng.choice(('#304458', '#37475c', '#364d59')))
    for x, y in ((7, 17), (62, 12)):
        for i in range(y, 48, 5):
            d.r(x, i, 10, 5, '#364057')
            d.r(x, i, 8, 4, '#646e7b')
            d.r(x, i, 3, 4, '#96a388')
        d.r(x - 1, y - 1, 12, 4, '#68767e')
        d.r(x - 2, y - 2, 14, 2, '#9aa875')
        d.r(x - 2, y - 4, 14, 2, '#739c4c')
        _ivy(d, x, y - 3, 10, 10, rng)
    _arch(d, 40, 28, 15, 58, INK)
    _arch(d, 40, 29, 14, 56, '#788481')
    _arch(d, 40, 30, 14, 56, '#4c5b68')
    _arch(d, 40, 33, 11, 56, '#16182b')
    d.r(38, 27, 5, 7, '#adb28d')
    d.r(39, 28, 3, 4, '#738979')
    d.r(0, 54, 80, 9, '#4d6f4a')
    for x in range(0, 80, 2):
        if x < 30 or x > 50:
            d.r(x, rng.randrange(48, 55), 2, 5, rng.choice(('#417750', '#6f9646', '#abd05a')))
            if rng.randrange(3) == 1:
                d.p(x, 51, GOLD)
    d.r(30, 56, 21, 16, '#111624')
    for x in (35, 44):
        d.r(x, 54, 2, 18, '#966648')
        d.r(x, 54, 1, 18, '#e0ac6d')
    for y in range(56, 72, 4):
        d.r(34, y, 13, 2, '#734036')
        d.r(34, y, 13, 1, '#c08b54')
    d.r(54, 31, 2, 23, WALNUT)
    d.r(49, 32, 9, 2, OAK)
    _chain(d, 50, 33, 40)
    _lantern(d, 50, 44, not cleared, True)


def _ivy(d, x, y, width, length, rng):
    for i in range(x, x + width, 2):
        h = rng.randrange(2, length)
        d.r(i, y, 2, h, '#1f4940')
        d.r(i, y, 1, h - 1, '#39865c')
        for j in range(y + 1, y + h, 3):
            d.r(i + rng.randrange(-1, 2), j, 2, 1, rng.choice(('#6fa54e', '#9fba56', '#419260')))


def _chest(d, x, y):
    d.stamp(x, y, """
        ..sssssssssss..
        .syyyyyyyyyyys.
        .stbbbgcbbbgts.
        .sgbbgggcbbgts.
        .sgbbbbbbbbgts.
        .sgbwybyybbgts.
        .syywywyyyyyys.
        syyyyyyyyyyyyys
        sgttttsygttttgs
        sgccbbygybbccgs
        sgtbbbsysbbbtgs
        sgcccccccccccgs
        sgggggggggggggs
        sssssssssssssss
    """, dict(s='#1f1528', y='#ffd163', g='#c88842', w=CREAM,
              b='#522537', t='#af5334', c='#733337'))
    d.glow(x + 7, y + 5, 12, '#ff8822', 92)


def _shelf(d, x, y, rng):
    for j in range(3):
        u = y + 11 * j
        d.r(x, u, 15, 11, INK)
        for i in range(x + 1, x + 13, 2):
            h = rng.randrange(4, 9)
            d.r(i, u + 9 - h, 2, h, rng.choice(('#884560', '#426a7e', '#605084', '#9c714e')))
            d.p(i, u + 7, '#bd9459')
        d.r(x, u + 9, 15, 2, '#673e3d')
        d.r(x, u + 9, 15, 1, '#a06752')


def _oven(d, x, y):
    _arch(d, x, y, 12, y + 25, '#201824')
    _arch(d, x, y + 1, 11, y + 24, '#88514b')
    _arch(d, x, y + 3, 9, y + 23, '#b96d4b')
    _arch(d, x, y + 4, 8, y + 22, '#391723')
    for i in (-1, 1):
        d.l(x + 6 * i, y + 1, x + 4 * i, y + 4, WALNUT)
        d.l(x + 10 * i, y + 7, x + 8 * i, y + 8, WALNUT)
        for j in (13, 18, 22):
            d.l(x + 11 * i, y + j, x + 9 * i, y + j, WALNUT)
    d.r(x - 2, y, 5, 5, '#e49855')
    d.r(x - 13, y + 23, 27, 3, OAK)
    d.r(x - 13, y + 23, 27, 1, GOLD)
    d.glow(x, y + 17, 27, '#ff4212', 135)


def _fire(d, x, y, t):
    for i in range(-7, 8):
        h = (1, 3, 5, 6, 9, 4, 2, 3)[(t + i * 3) % 8] + 5 - abs(i) // 2
        d.r(x + i, y - h, 1, h, '#f44920')
        d.r(x + i, y - h // 2 - 1, 1, h // 2 + 1, '#ffad32')
        d.r(x + i, y - h // 3, 1, h // 3, '#fff28a')
    d.glow(x, y - 5, 13, '#fe861d', 114 + 5 * t)
    for i in range(4):
        d.p(x + ((i * 5 + t // 3) % 13) - 6, y - 11 - (i * 2 + t) % 8, GOLD)


def _standard(d, x, theme):
    # Gold embroidery and a split swallowtail.
    d.stamp(x - 5, 6, """
        ggggggggggg
        .gsrrrrrsg.
        .grrrrrrrg.
        .grrrrrrrg.
        .gryyyyyrg.
        .gryryryrg.
        .gryyyyyrg.
        .grryyyrrg.
        .grrrrrrrg.
        .gryyyyyrg.
        .grrrrrrrg.
        .grrrsrrrg.
        .grrs.srrg.
        .grs...srg.
        .gs.....sg.
    """, dict(g='#d79944', y=CREAM, s='#542133', r=('#b5283e', '#7039aa', '#a4252d')[theme]))


def _region(floor):
    return (floor - 1) // BOSS_EVERY % len(SCENES)


@lru_cache(12)
def _dungeon(floor, seed, cleared):
    d = _Canvas()
    if floor == 0:
        _entrance(d, cleared)
        return d.finish()
    rng = Random(f'{seed}.{floor}')
    theme = _region(floor)
    cycle = ((floor - 1) // (BOSS_EVERY * len(SCENES))) % 4
    brick, shade, edge, cap = (
        ('#2b364e', '#222940', '#35435c', '#51627a'),
        ('#1c354f', '#182949', '#254365', '#476d86'),
        ('#492d3b', '#352336', '#653342', '#8c4848'),
    )[theme]
    d.r(0, 0, 80, 61, '#171d30')
    for y in range(0, 56, 6):
        for x in range(-rng.randrange(0, 11), 80, 11):
            d.r(x, y, 10, 5, rng.choice((brick, brick, shade)))
            d.r(x, y, rng.randrange(3, 11), 1, edge)
            if rng.randrange(3) == 0:
                d.r(x + 4, y + 2, 2, 1, shade)
    right = floor % 2 == 0
    center = rng.randrange(32, 39) if right else rng.randrange(41, 48)
    # Carved recess with a portcullis, or a stove.
    if theme == 2:
        d.r(center - 9, 0, 19, 36, shade)
        _oven(d, center, 25)
        for x in (center - 17, center + 13):
            _chain(d, x, 0, 14)
            d.r(x - 4, 14, 9, 6, OAK)
            d.r(x - 3, 20, 7, 1, '#a65131')
            d.r(x - 5, 14, 11, 1, '#ffa455')
            d.r(x - 3, 15, 2, 4, '#df682a')
    else:
        for y, radius, color in ((9, 16, INK), (10, 15, cap), (11, 15, edge),
                                 (13, 12, shade), (14, 11, '#101426')):
            _arch(d, center, y, radius, 54, color)
        for j in range(25, 55, 6):
            for x in (center - 15, center + 12):
                d.r(x, j, 4, 1, shade)
                d.r(x, j + 1, 4, 1, cap)
        d.r(center - 2, 9, 5, 6, cap)
        d.r(center - 1, 11, 3, 4, edge)
        light = ('#1ab59a', '#3275f1', '#962edd', '#cf5837')[(cycle + theme) % 4]
        d.glow(center, 47, 30, light, 165)
        for i in range(-8, 10, 4):
            y = 15 + abs(i) // 3
            length = rng.choice((12, 15, 16, 18)) - abs(i) // 3
            d.r(center + i, y, 2, length, INK)
            d.r(center + i, y + length, 1, 2, INK)
        d.r(center - 11, 23, 23, 2, '#14172b')
    for x in (0, 73):
        for y in range(0, 54, 9):
            d.r(x, y, 7, 9, '#111325')
            d.r(x + 1, y, 5, 8, brick)
            d.r(x + 1, y, 5, 1, cap)
    if theme == 1:
        for x in (7, 58):
            _shelf(d, x, 17, rng)
    _stairs(d, right)
    if theme == 0:
        for x in range(0, 80, 4):
            if abs(center - x) > 9 or rng.randrange(3) == 0:
                _ivy(d, x, 0, 4, rng.randrange(4, 20), rng)
    if floor % BOSS_EVERY == 0:
        _standard(d, 18, theme)
        _standard(d, 61, theme)
    else:
        _chain(d, 19 if right else 60, 0, 19)
    if theme == 0:
        barrel = 7 if right else 61
        _barrel(d, barrel, 54, True)
        for i in range(2):
            x, y = barrel + 4 + i * 3, 37 + i
            d.r(x, y, 2, 4 - i, '#d3ad76')
            d.r(x, y - 2, 1, 2, CREAM)
            d.glow(x, y, 9, '#ff851d', 126)
    d.r(0, 54, 80, 8, shade)
    for i in range(26):
        d.r(rng.randrange(80), rng.randrange(54, 61), rng.randrange(2, 7), 1, edge)
    for i in range(-1, 81, 10):
        d.r(i, 61, 9, 7, brick)
        d.r(i, 61, 9, 1, cap)
        d.r(i, 63, 8, 1, edge)
        d.r(i + 1, 68, 7, rng.randrange(0, 4), shade)
    if theme == 1:
        d.r(0, 53, 80, 8, '#214b6d')
    if cycle:
        d.r(0, 0, 80, 72, ('', '#2a6436db', '#2ac7294b', '#2a10a959')[cycle])
    if cleared:
        _chest(d, center - 7, 44)
        for i in range(5):
            d.r(center + (1 if right else -1) * (11 + i * 5), 58 - (i % 2) * 2, 3, 1, '#b8a373')
    return d.finish()


@lru_cache(96)
def _dungeon_frame(floor, seed, cleared, frame):
    d = _Canvas(_dungeon(floor, seed, cleared))
    if floor == 0:
        if not cleared:
            d.glow(50, 44, 12, POOL, 28 + 6 * frame)
    else:
        right = floor % 2 == 0
        center = Random(f'{seed}.{floor}').randrange(32, 39) + (0 if right else 9)
        theme = _region(floor)
        lamp = (19 if right else 60) + (0, 1, 1, 1, 0, -1, -1, -1)[frame]
        height = 27 if floor % BOSS_EVERY == 0 else 24
        _lantern(d, lamp, height, True, theme != 2)
        d.glow(lamp, height, 10, POOL if theme != 2 else GOLD, 18 + 3 * frame)
        if theme == 2:
            _fire(d, center, 47 if not cleared else 44, frame)
        elif theme == 1:
            for i in range(10):
                x, y = (i * 9 + frame // 2) % 80, 53 + i * 3 % 8
                d.r(x, y, 5, 1, '#4389ad' if i % 2 else '#68d2d9')
            for x, y in ((center - 8, 32), (center + 3, 23)):
                y += (0, 0, 1, 1, 2, 2, 1, 1)[frame]
                d.stamp(x, y, """
                    .pp...pp.
                    rwwpppwwr
                    rwgpgggwr
                    rwwgpwwpr
                    rrrrgrrrr
                    ....r....
                """, dict(r='#993755', w='#fbe2bb', p=CREAM, g='#ba8b61'))
        else:
            x = 49 if right else 28
            y = 14 + frame * 6
            d.r(x, y, 1, 2, POOL)
            if frame == 7:
                d.r(x - 2, 58, 5, 1, POOL)
        if cleared and frame < 4:
            x = center - 4 + frame * 2
            d.l(x, 44 - frame, x, 46 - frame, CREAM)
            d.r(x - 1, 45 - frame, 3, 1, GOLD)
    return d.finish()


def dungeon(floor, seed, cleared, frame):
    """Floor zero is the hillside gate. Its lantern dims when cleared."""
    return QImage(_dungeon_frame(floor, seed, cleared, frame % 8))


def _sunlight(hour):
    if 7 <= hour < 18:
        return '#65a7bf', '#bdecdc'
    if hour in (6, 18, 19):
        return '#e77848', '#ffcf6c'
    return '#33487a', '#678cbd'


def _window(d, x, y, hour, width=7):
    sky, light = _sunlight(hour)
    _arch(d, x, y, width + 2, y + 21, WALNUT)
    _arch(d, x, y + 1, width + 1, y + 20, '#ba6740')
    _arch(d, x, y + 2, width, y + 20, sky)
    d.r(x - width, y + 12, 2 * width + 1, 9, light)
    for i in (-1, 1):
        d.l(x + i * width, y + 9, x, y + 13, OAK)
        d.l(x + i * width, y + 13, x, y + 18, OAK)
    d.r(x - 1, y + 2, 2, 19, OAK)
    d.r(x - width, y + 8, width * 2 + 1, 2, OAK)
    d.r(x - width - 3, y + 21, width * 2 + 7, 2, '#cc7844')
    d.glow(x, y + 12, 18, light, 65)


def _post(d, x, y, w, h):
    d.r(x, y, w, h, '#271a25')
    d.r(x + 1, y, w - 2, h, '#673334')
    d.r(x + 1, y, 1, h, '#ab5c3a')
    d.r(x, y + h - 5, w, 3, '#392534')
    d.p(x + 1, y + h - 4, '#d29459')


def _beam(d, x, y, w):
    d.r(x, y, w, 5, '#291b25')
    d.r(x, y + 1, w, 2, '#693635')
    d.r(x, y, w, 1, '#a25a38')
    for i in range(x + 1, x + w - 1, 14):
        d.p(i, y + 2, '#e49e52')


def _roof(d, hour):
    _sky(d, hour, 31)
    d.r(53, 7, 9, 19, '#813d37')
    d.r(60, 7, 2, 19, WALNUT)
    d.r(52, 6, 11, 3, '#c96845')
    for i in range(6):
        d.r(54 + i % 2 * 2, 10 + i * 2, 3, 1, '#b25b3b')
    for j in range(8):
        y = 4 + j * 3
        x = max(0, 32 - j * 5)
        d.r(x, y, 80 - 2 * x, 5, '#331729')
        for i in range(x, 80 - x, 7):
            w = min(6, 80 - x - i)
            d.r(i, y, w, 3, ('#a9383a', '#79273b', '#bb3c39')[(i * j + j) % 3])
            d.r(i, y, w, 1, '#de5a35')
            d.r(i + 1, y + 3, max(0, w - 2), 1, '#652036')
    _beam(d, 0, 29, 80)
    # Dormer, framed by two rising rafters.
    for j in range(19):
        y = 15 + j
        d.r(40 - j, y, j * 2 + 1, 1, OAK if j % 4 else '#5b3032')
        for k in (-1, 1):
            d.r(37 + k * j, y - 1, 6, 2, WALNUT)
            d.r(38 + k * j, y - 2, 4, 1, '#dc7745')
    _window(d, 40, 23, hour)
    for x in (7, 54):
        for y in (41, 53):
            d.r(x, y - 4, 19, 4, '#b55a34')
            d.r(x, y - 4, 19, 1, '#f49b46')
            d.r(x + (2 if x == 7 else 11), y - 5, 6, 5, '#ffde98')
            d.r(x, y - 1, 19, 1, '#833542')
            _beam(d, x, y, 19)
        for i in (x - 1, x + 17):
            _post(d, i, 35, 3, 23)
    _lantern(d, 31, 43)


def _workshop(d, hour, upgraded):
    _window(d, 28, 10, hour, 6)
    d.r(48, 0, 17, 35, '#492331')
    for j in range(6):
        for i in (0, 8):
            d.r(48 + i, 1 + j * 4, 7, 3, '#793b34')
    _oven(d, 56, 21)
    _chain(d, 44, 0, 14)
    _chain(d, 69, 0, 25)
    _lantern(d, 44, 17)
    # A peg holds the workshop's current pattern.
    d.r(26, 31, 13, 2, WALNUT)
    d.p(32, 31, GOLD)
    if upgraded:
        d.stamp(27, 33, """
            ...yyyy...
            .dddyyddd.
            dggddddggd
            sgddggddgs
            .sgdggdgs.
            ..gddddg..
            ..gwwwwg..
            ..gddddg..
            .ggddddgg.
        """, dict(d='#7f8eab', g='#434560', y=GOLD, w=CREAM, s=INK))
        d.r(28, 43, upgraded * 2, 1, GOLD)
    # Anvil on a log round.
    _post(d, 33, 52, 12, 7)
    d.stamp(29, 44, """
        ssssssssssssssssssss
        .hpppppppppppppppph.
        ..bhhhhhhhhhhhhhhb..
        ...bbbbbhhhhhbbbb...
        ....ssssbhhhbs......
        ........bhhhbs......
        .......bbhhhbb......
        ......bbbhhhhbb.....
        .....sssssssssss....
    """, dict(s='#291c2b', p='#bfbbaf', h='#737389', b='#48415c'))
    _barrel(d, 62, 58)


def _mug(d, x, y):
    d.stamp(x, y, """
        .www..
        wwww..
        ycgggg
        ycgb.g
        ycgbgg
        gggg..
    """, dict(w=CREAM, y=GOLD, c='#b26531', b=OAK, g='#e79836'))


def _common(d, trophies):
    _barrel(d, 21, 40)
    _barrel(d, 8, 40)
    for x in (32, 49):
        d.r(x, 23, 16, 14, WALNUT)
        d.r(x, 36, 16, 2, '#cd7041')
        for i in range(4):
            u = x + i * 4
            y = 27 + (i + x) % 3
            c = ('#c44631', '#429573', '#ce913c', '#487595')[(i + x) % 4]
            d.r(u + 1, y, 1, 3, c)
            d.r(u, y + 3, 3, 33 - y, c)
            d.r(u, y + 5, 2, 1, '#f2be76')
    d.r(15, 41, 52, 15, '#5c292c')
    for x in range(16, 65, 5):
        d.r(x, 43, 4, 11, OAK)
        d.r(x, 43, 1, 10, '#ae5d39')
    _beam(d, 12, 39, 57)
    d.r(12, 39, 57, 1, '#ec9845')
    d.r(13, 53, 54, 1, '#ce7635')
    for x in (28, 40, 58):
        _mug(d, x, 33)
    for x in (13, 68):
        _chain(d, x, 0, 16)
        _lantern(d, x, 20)
    for i, count in enumerate(trophies):
        x = 29 + 14 * i
        d.r(x - 6, 8, 13, 14, '#522332')
        d.r(x - 5, 9, 11, 12, '#6a3434')
        d.r(x - 1, 14, 3, 2, WALNUT)
        d.p(x, 14, GOLD)
        if count:
            icon = ("""
              ..........w
              .....w...gy
              w...yg..yg.
              gy.ygygygg.
              .gyygygggy.
              .ygggrgygy.
              .ggrgggyyg.
              ..ygyyyg...
              ..ggg......
            """, """
              ..ggggg..
              ..ypppy..
              ...php...
              ..hppph..
              .hpppvph.
              hppvvpvph
              hpvvppvph
              .hvvvvvh.
              ..hhhhh..
            """, """
              .......yw
              ......yg.
              .....yg..
              ....yg...
              ...yg....
              ..yg.....
              .ygg.....
              wyygg....
              yyygg....
              .ggg.....
            """)[i]
            d.stamp(x - 5, 10, icon, dict(y=GOLD, g='#df8422', w=CREAM, r='#dc3047',
                                         h='#ab8cff', p='#6650ba', v='#2e2149'))
            d.glow(x, 15, 10, GOLD, 54)


def _door(d, hour, opened):
    _window(d, 26, 12, hour, 7)
    _arch(d, 60, 13, 15, 59, '#291520')
    _arch(d, 60, 14, 14, 58, '#9f5435')
    _arch(d, 60, 16, 12, 59, '#291520')
    if opened:
        sky, light = _sunlight(hour)
        _arch(d, 60, 17, 11, 58, sky)
        d.r(49, 36, 23, 22, light)
        for i in range(8):
            for x in (51, 70, 65):
                d.r(x - i // 2, 36 + i + x % 5, i + 1, 14 - i, '#224345')
        d.r(49, 48, 23, 10, '#315251')
        for j in range(10):
            d.r(59 - j, 48 + j, 2 * j + 3, 1, '#978367')
        d.glow(60, 35, 23, light, 65)
    else:
        _arch(d, 60, 17, 11, 57, OAK)
        for i in range(50, 72, 4):
            y = 18 + abs(60 - i) // 2
            d.r(i, y, 1, 58 - y, '#572d2e')
            d.r(i + 1, y + 1, 1, 57 - y, '#aa5735')
        _arch(d, 60, 21, 6, 34, WALNUT)
        _arch(d, 60, 22, 5, 33, '#ce672e')
        d.r(55, 28, 11, 5, '#ffb449')
        d.r(59, 22, 2, 13, WALNUT)
        d.r(54, 27, 13, 2, WALNUT)
        d.glow(60, 28, 14, '#f87028', 90)
        d.r(52, 39, 4, 6, WALNUT)
        d.r(53, 40, 3, 3, GOLD)
        for y in (36, 51):
            d.r(61, y, 11, 3, '#403243')
            for x in (62, 69):
                d.p(x, y + 1, '#c38851')
    _chain(d, 42, 0, 21)
    _lantern(d, 42, 25)
    _barrel(d, 14, 55)
    _barrel(d, 23, 58)
    _mug(d, 27, 39)


@lru_cache(16)
def _building(room, trophies, upgraded, hour, opened):
    rng = Random(room)
    d = _Canvas()
    d.r(0, 0, 80, 72, '#3d212a')
    for x in range(2, 80, 5):
        d.r(x, 0, 4, 56, rng.choice(('#613134', '#683333', '#793a32')))
        for _ in range(4):
            d.r(x + 1, rng.randrange(50), 1, 4, '#592c32')
    for x in (0, 75):
        _post(d, x, 0, 5, 59)
    if room:
        _beam(d, 0, 0, 80)
        _stairs(d, room == 2, True)
    d.r(0, 55, 80, 7, OAK)
    for i in range(34):
        d.r(rng.randrange(80), rng.randrange(55, 61), rng.randrange(1, 7), 1,
            rng.choice(('#613334', '#b56639')))
    if room == 0:
        _roof(d, hour)
    elif room == 1:
        _workshop(d, hour, upgraded)
    elif room == 2:
        _common(d, trophies)
    else:
        _door(d, hour, opened)
    d.r(0, 61, 80, 11, '#241825')
    _beam(d, 0, 61, 80)
    for x in (0, 25, 49, 74):
        _post(d, x, 65, 6, 7)
    return d.finish()


@lru_cache(64)
def _tavern(room, trophies, upgraded, hour, frame):
    d = _Canvas(_building(room, trophies, upgraded, hour, room == 3 and frame >= 4))
    if room == 1:
        _fire(d, 56, 44, frame)
    elif room == 0:
        d.glow(31, 43, 11, GOLD, 25 + frame * 4)
        for i in range(3):
            k = (frame + i * 3) % 8
            d.r(56 + k // 2, 6 - k, 3 + k // 3, 2, '#40e1e3e6')
    else:
        x, y = (42, 33) if room == 2 else (29, 39)
        for i in range(4):
            dy = (frame + i * 2) % 8
            d.p(x + (0, 1, 1, 0, -1, -1, 0, 1)[dy], y - dy - 1, '#98fff2ce')
        d.glow(13 if room == 2 else 42, 22, 12, GOLD, 12 + 4 * frame)
    return d.finish()


def tavern(room, trophies, upgraded, hour, frame):
    """Attic, workshop, bar and entrance from 0 to 3. Frames 4–7 open the door."""
    return QImage(_tavern(room, tuple(trophies) if room == 2 else (),
                          upgraded if room == 1 else 0, hour, frame % 8))


@lru_cache(4)
def _garden(hour):
    d = _Canvas()
    rng = Random(11)
    grass, grass_high, leaf, path, stone = '#346348', '#639440', '#1d403c', '#a56742', '#c98a54'
    d.r(0, 0, 80, 72, grass)
    for j in range(120):
        x, y = rng.randrange(80), rng.randrange(72)
        d.r(x, y, rng.randrange(1, 6), rng.randrange(1, 4), rng.choice((leaf, grass_high, grass)))
    for j in range(72):
        x = 60 - min(j, 72 - j) // 2
        w = 9 + rng.randrange(3)
        d.r(x - w - 1, j, 2 * w + 3, 1, OAK)
        d.r(x - w, j, 2 * w + 1, 1, path)
        d.r(x + rng.randrange(-w, w - 2), j, rng.randrange(1, 5), 1, stone)
    for x, y in ((0, 7), (57, 36), (2, 55)):
        for j in (y + 3, y + 7):
            d.r(x, j, 37, 3, WALNUT)
            d.r(x, j, 37, 1, '#c47a44')
        for i in range(x + 2, x + 38, 8):
            _post(d, i, y, 4, 12)
            d.r(i, y, 4, 1, '#cc8246')
    # Well, winch and tiled roof.
    d.r(9, 32, 20, 13, INK)
    for j in range(3):
        for i in range(4):
            x, y = 9 + 5 * i, 36 + j * 3
            d.r(x, y, 4, 2, rng.choice(('#655562', '#817579', '#a49486')))
    d.r(8, 34, 22, 2, '#bfa994')
    for x in (9, 26):
        _post(d, x, 20, 3, 16)
    d.r(11, 26, 17, 2, OAK)
    d.r(19, 26, 1, 8, '#dbaa6e')
    for i in range(4):
        x, y = 12 - 2 * i, 12 + i * 3
        d.r(x - 1, y + 1, 16 + 4 * i, 4, WALNUT)
        d.r(x, y, 14 + 4 * i, 3, '#923938')
        d.r(x, y, 14 + 4 * i, 1, '#dc583d')
        for j in range(3):
            d.r(12 + 5 * j, y + 1, 1, 2, '#6a3036')
    for x, y in ((7, 44), (26, 45), (36, 12), (67, 32), (7, 63), (39, 65)):
        for _ in range(10):
            u, v = x + rng.randrange(-6, 6), y + rng.randrange(-4, 5)
            d.r(u, v, 2, 4, leaf)
            d.r(u - 1, v, 2, 1, '#8aad4c')
            if rng.randrange(3):
                d.r(u, v - 1, 2, 2, rng.choice((GOLD, CREAM, '#ef5d4b')))
    _post(d, 61, 19, 3, 17)
    d.r(56, 19, 10, 2, OAK)
    if not 7 <= hour < 18:
        d.r(0, 0, 80, 72, '#3a982b61' if hour in (6, 18, 19) else '#92151c4d')
    _lantern(d, 56, 26)
    return d.finish()


@lru_cache(24)
def _garden_frame(hour, frame):
    d = _Canvas(_garden(hour))
    d.glow(56, 26, 15, GOLD, 37 + 5 * frame)
    for i, x in enumerate((16, 36, 29, 67)):
        j = (frame + i * 3) % 8
        x, y = x + int(j < 4), 27 + 9 * i + (0, 1, 2, 2, 2, 1, 0, 0)[j]
        if 1 <= j <= 6:
            d.p(x, y, '#fff992')
            d.glow(x, y, 5, '#fbfd36', 90)
    return d.finish()


def garden(hour, frame):
    """Continuation of the tavern cutaway below the front door."""
    return QImage(_garden_frame(hour, frame % 8))


@lru_cache(8)
def _shaft(frame):
    # Tile with no horizontal ledges. Chain links repeat on the seam.
    d = _Canvas()
    d.r(0, 0, 80, 72, '#0e1120')
    rng = Random(71)
    for j in range(0, 72, 6):
        for x in (0, 70):
            w = rng.randrange(2, 10)
            u = x if not x else 80 - w
            d.r(u, j, w, 5, '#1a2135')
            d.r(u, j, w, 1, '#242f44')
    for x in (13, 67):
        _chain(d, x, 0, 72)
    d.r(0, 0, 80, 72, '#7710182b')
    for x in (22, 49, 60):
        y = (frame * 9 + x) % 72
        d.r(x, y, 1, 2, '#316e72')
        d.glow(x, y, 6, '#2d9fb7', 23)
    return d.finish()


def shaft(frame):
    """Repeat this tile below the current floor."""
    return QImage(_shaft(frame % 8))
