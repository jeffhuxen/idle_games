"""Small pixel type for signs, measured desktop type for everything else."""
from functools import lru_cache

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetrics
import sprites

IVORY = '#fff2d2'
MINT = '#78ead0'
GOLD = '#ffca78'
PEACH = '#ff9d83'
# Rows of each five-pixel letter, most significant bit on the left.
LETTERS = dict(
    A=[14,17,17,31,17,17,17], B=[30,17,17,30,17,17,30],
    C=[15,16,16,16,16,16,15], D=[30,17,17,17,17,17,30],
    E=[31,16,16,30,16,16,31], F=[31,16,16,30,16,16,16],
    G=[15,16,16,23,17,17,15], H=[17,17,17,31,17,17,17],
    I=[31,4,4,4,4,4,31], J=[7,2,2,2,2,18,12], K=[17,18,20,24,20,18,17],
    L=[16,16,16,16,16,16,31], M=[17,27,21,21,17,17,17],
    N=[17,25,25,21,19,19,17], O=[14,17,17,17,17,17,14],
    P=[30,17,17,30,16,16,16], Q=[14,17,17,17,21,18,13],
    R=[30,17,17,30,20,18,17], S=[15,16,16,14,1,1,30],
    T=[31,4,4,4,4,4,4], U=[17,17,17,17,17,17,14],
    V=[17,17,17,17,17,10,4], W=[17,17,17,21,21,27,17],
    X=[17,17,10,4,10,17,17], Y=[17,17,10,4,4,4,4], Z=[31,1,2,4,8,16,31],
)


@lru_cache(48)
def font(size, bold):
    f = QFont()
    f.setFamilies(['Ubuntu Sans', 'Noto Sans', 'DejaVu Sans'])
    f.setPixelSize(size)
    f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Medium)
    return f


@lru_cache(48)
def metrics(size, bold=False):
    return QFontMetrics(font(size, bold))


@lru_cache(256)
def color(code):
    return QColor(code)


def short(n):
    if n < 10000:
        return str(n)
    for unit in 'kMBT':
        n //= 1000
        if n < 1000:
            break
    return str(n) + unit


class Paint:
    """One frame. Hit rectangles share the painter's translation and clipping."""
    def __init__(self, painter, w, h, left, hover=None, pressed=False):
        self.p = painter
        self.w, self.h = w, h
        self.left = left
        self.bg, self.panel, self.edge, self.muted, self.accent, self.raised = (
            ('#101421', '#1b2436', '#41546a', '#afc4d4', MINT, '#28394e') if left else
            ('#23161d', '#382126', '#825039', '#e6bd98', GOLD, '#563129'))
        self.hits = []
        self.hover = hover
        self.pressed = pressed
        self.offset = 0
        self.clip = QRect(0, 0, w, h)
        self.fill(0, 0, w, h, self.bg)

    def fill(self, x, y, w, h, c):
        self.p.fillRect(x, y, w, h, color(c))

    def begin(self, top, bottom, scroll):
        self.p.save()
        self.clip = QRect(0, top, self.w, bottom-top)
        self.p.setClipRect(self.clip)
        self.offset = top - scroll
        self.p.translate(0, self.offset)

    def end(self):
        self.p.restore()
        self.clip = QRect(0, 0, self.w, self.h)
        self.offset = 0

    def hit(self, x, y, w, h, action):
        rect = QRect(x, y+self.offset, w, h).intersected(self.clip)
        if not action or rect.isEmpty():
            return False
        self.hits.append((rect, action))
        return self.hover is not None and rect.contains(self.hover)

    def image(self, x, y, w, h, img):
        self.p.drawImage(QRect(x, y, w, h), img)

    def icon(self, name, x, y, size=18):
        self.image(x, y, size, size, sprites.icon(name))

    def text(self, x, y, w, h, label, c=IVORY, size=14, bold=False, align='center'):
        label = str(label)
        while size > 11 and metrics(size, bold).horizontalAdvance(label) > w:
            size -= 1
        f = metrics(size, bold)
        self.p.setFont(font(size, bold))
        self.p.setPen(color(c))
        if f.horizontalAdvance(label) > w:
            label = f.elidedText(label, Qt.TextElideMode.ElideRight, w)
        dx = max(0, w - f.horizontalAdvance(label))
        self.p.drawText(x + (0 if align == 'left' else dx if align == 'right' else dx//2),
                        y + (h - f.height())//2 + f.ascent(), label)

    def paragraph(self, y, text, c=IVORY, size=14, bold=False, pad=10, center=False, bottom=None):
        w = self.w - 2*pad
        m = metrics(size, bold)
        line = ''
        for word in text.split() + [None]:
            t = (line + ' ' + (word or '')).strip()
            if line and (word is None or m.horizontalAdvance(t) > w):
                if bottom and y+size+4 > bottom:
                    return bottom
                if -22 <= y+self.offset < self.h:
                    self.text(pad, y, w, size+4, line, c, size, bold, 'center' if center else 'left')
                y += size+4
                line = word
            else:
                line = t
        return y

    def diamond(self, x, y, c):
        for i in range(-3, 4):
            n = 3-abs(i)
            self.fill(x-n, y+i, 1+2*n, 1, c)

    def sign(self, y, label):
        w = self.w
        x = (w - len(label)*12 + 2)//2
        for i in (x//2, w-1-x//2):
            self.diamond(i, y+7, self.edge)
            self.fill(i-1, y+6, 3, 3, self.accent)
        for ch in label:
            for j, row in enumerate(LETTERS[ch]):
                for k in range(5):
                    if row & (16 >> k):
                        self.fill(x+2*k, y+2*j, 2, 4, self.bg)
                        self.fill(x+2*k, y+2*j, 2, 2, IVORY if j < 3 else self.accent)
            x += 12

    def frame(self, x, y, w, h, fill, rim):
        self.fill(x+2, y, w-4, h, rim)
        self.fill(x, y+2, w, h-4, rim)
        self.fill(x+2, y+1, w-4, h-2, fill)
        self.fill(x+1, y+2, w-2, h-4, fill)

    def button(self, x, y, w, label, action, icon=None, hot=False, h=32):
        hover = self.hit(x, y, w, h, action)
        down = hover and self.pressed
        rim, bg, fg = self.edge, self.raised, IVORY
        if not action:
            bg, fg = self.panel, self.muted
        if hot:
            rim, bg, fg = (('#a9ffe9', '#287564', IVORY) if self.left else
                           ('#ffda83', '#b65320', '#fff8db'))
        if hover:
            bg, rim = color(bg).lighter(125).name(), self.accent
        self.frame(x, y+2, w, h-2, '#100e19', '#100e19')
        y += 2 if down else 0
        self.frame(x, y, w, h-2, bg, rim)
        self.fill(x+3, y+1, w-6, 1, '#32fff2d2')
        space = 21 if icon and metrics(12, True).horizontalAdvance(label)+28 <= w else 0
        if space:
            self.icon(icon, x+7, y+(h-20)//2)
        self.text(x+space+3, y, w-space-6, h-2, label, fg, 14, True)

    def wallet(self, y, amounts, pack=False):
        w = self.w
        x = 0
        if pack:
            self.icon('pack', 7, y+3, 20)
            x = 27
        half = (w-x)//2
        for i, (name, c) in enumerate((('gold', GOLD), ('ore', '#c7d5ef'))):
            n = short(amounts[name])
            a = x + i*half + max(1, (half-21-metrics(15, True).horizontalAdvance(n))//2)
            self.icon(name, a, y+4, 18)
            self.text(a+20, y, x+(i+1)*half-a-20, 26, n, c, 15, True, 'left')
