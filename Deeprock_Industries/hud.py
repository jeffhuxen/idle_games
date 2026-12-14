"""Pixel lettering, status icons and controls for the two narrow windows."""
from functools import lru_cache
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QFont, QFontMetrics, QPainter
from art import box, sprite, color

INK, BASE, PANEL = '#0b101e', '#141d30', '#1c2a40'
SLATE, EDGE = '#2c415d', '#506784'
WHITE, DIM = '#f6f7ef', '#b6cadf'
GOLD, MINT = '#ffca4b', '#5ee4ce'
MID = Qt.AlignmentFlag.AlignCenter
LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter

GLYPHS = {
    'C':(15,24,24,24,24,24,15), 'D':(30,27,27,27,27,27,30),
    'E':(31,24,24,30,24,24,31), 'I':(15,6,6,6,6,6,15),
    'K':(27,27,30,28,30,27,27), 'N':(27,27,31,31,31,27,27),
    'O':(14,27,27,27,27,27,14), 'P':(30,27,27,30,24,24,24),
    'R':(30,27,27,30,28,30,27), 'S':(15,24,24,14,3,3,30),
    'T':(31,12,12,12,12,12,12), 'U':(27,27,27,27,27,27,14),
}
PALETTE = dict(x=INK, y=GOLD, l='#fff3a2', o='#e1842b', r='#9f492b', b='#557195',
               s='#9bbcd5', w='#e3faff', c=MINT, t='#23899e', a='#37627e')
ICONS = {
    'pick':[
        '     www    ', '   wwsssb  o', '  wsbbbswbo ', ' ws    bwb  ',
        ' w    yo sw ', '     yo  sw ', '    yo   bs ', '   yo     b ',
        '  yo      b ', ' yo         ', ' o          '],
    'plant':[
        '         cc ', '         tt ', '         cc ', '    s   stt ',
        '   ss  sscc ', '  sws swsss ', ' wwwwswwwww ', ' sbbbbbbbbs ',
        ' scctbbyybs ', ' saaabbooas ', ' tttttttttt '],
    'ore':[
        '     bbb    ', '    bwwsb   ', '  bbwsssb   ', ' bwssaaabbb ',
        'bwssaaabbwsb', 'bssaaabwssab', 'bbaabbsssabb', ' abbbaaaabb ',
        '  a  abba   '],
    'coin':[
        '   ooooo   ', '  oylyyyo  ', ' olyooooyo ', 'olloyylryyo', 'oyoyyllyoyo',
        'oyoyylyyoyo', 'oyoylyyyoro', ' oyyoooyrr ', '  oyyyorr  ', '   orrrr   '],
    'log':[
        ' bbbbbbbb ', ' bwwwwwsb ', ' bsoooosb ', ' bswwwwsb ', ' bsaasasb ',
        ' bswwwwsb ', ' bsaaaasb ', ' bswwwwsb ', ' bbbbbbbb '],
    'menu':[
        '   sss   ', ' s bbb s ', ' sssssss ', 'bsb   bsb', 'wsb   bsw',
        'bsb   bsb', ' bsssssb ', ' b bbb b ', '   bbb   '],
}


@lru_cache(8)
def icon(name):
    rows = ICONS[name]
    im = sprite(max(map(len, rows)), len(rows))
    p = QPainter(im)
    for y,row in enumerate(rows):
        for x,key in enumerate(row):
            if key != ' ':
                box(p,x,y,1,1,PALETTE[key])
    p.end()
    return im.scaled(im.width()*2, im.height()*2)


@lru_cache(8)
def sign(title, accent):
    im = sprite(len(title)*12-2,16)
    p = QPainter(im)
    for i,c in enumerate(title):
        for y,row in enumerate(GLYPHS[c]):
            for x in range(5):
                if row & (16 >> x):
                    box(p,i*12+x*2,y*2+2,2,2,INK)
                    box(p,i*12+x*2,y*2,2,2,WHITE if y == 0 else accent)
    p.end()
    return im


@lru_cache(64)
def font(size, bold):
    f = QFont('Ubuntu')
    f.setPixelSize(size)
    f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Medium)
    return f


def short(value):
    if value < 100000:
        return f'{int(value):,}'
    for n,suffix in ((12,'T'), (9,'B'), (6,'M'), (3,'k')):
        if value >= 10**n:
            return f'{value/10**n:.2f}{suffix}'


class Hud:
    def __init__(self,p,view):
        self.p, self.view = p,view
        self.w,self.h = round(view.width()), round(view.height())
        self.accent = GOLD if view.left else MINT
        self.offset = 0
        self.hits = {}

    def text(self,x,y,w,h,text,c=WHITE,size=14,bold=False,align=MID):
        while size > 10 and QFontMetrics(font(size,bold)).horizontalAdvance(text) > w:
            size -= 1
        self.p.setFont(font(size,bold))
        self.p.setPen(color(c))
        self.p.drawText(QRect(x,y,w,h),align,text)

    def title(self, title):
        p,w = self.p,self.w
        box(p,0,0,w,35,PANEL)
        box(p,0,0,w,3,self.accent)
        box(p,0,34,w,2,INK)
        logo = sign(title,self.accent)
        space = (w-logo.width())//2
        p.drawImage(max(0,space),11,logo)
        if space>=12:
            for x in (space//2-2,w-space//2-2):
                box(p,x,16,5,6,INK)
                box(p,x,16,4,4,EDGE)
                box(p,x,16,4,1,DIM)

    def meter(self,x,y,w,progress,c):
        box(self.p,x,y,w,9,INK)
        amount = round((w-4)*min(1,max(0,progress)))
        box(self.p,x+2,y+2,amount,5,c)
        box(self.p,x+2,y+2,amount,1,'#96ffffff')
        for i in range(1,10):
            box(self.p,x+round(i*w/10),y+2,2,5,'#700b101e')

    def wrap(self,y,text,c=DIM,size=13):
        fm = QFontMetrics(font(size,False))
        dy = fm.height()+2
        line = ''
        for word in text.split():
            test = (line+' '+word).strip()
            if line and fm.horizontalAdvance(test) > self.w-20:
                self.text(10,y,self.w-20,dy,line,c,size,False,LEFT)
                y += dy
                line = word
            else:
                line = test
        self.text(10,y,self.w-20,dy,line,c,size,False,LEFT)
        return y+dy+4

    def hotspot(self,key,x,y,w,h):
        r = QRect(x,y+self.offset,w,h)
        self.hits[key] = r
        return self.view.hover is not None and r.contains(self.view.hover)

    def button(self,key,x,y,w,title,accent=None,enabled=True,h=34):
        p = self.p
        over = enabled and self.hotspot(key,x,y,w,h)
        if not enabled:
            accent = None
        bg = accent or (SLATE if enabled else PANEL)
        shade = {MINT:'#178384',GOLD:'#c16b28'}.get(accent, '#152036')
        if over:
            bg = {MINT:'#a2ffea',GOLD:'#ffe996'}.get(accent,EDGE)
        if over and self.view.start is not None:
            y += 2
        box(p,x+2,y+2,w-4,h-1,INK)
        box(p,x,y+2,w,h-4,shade)
        box(p,x+2,y,w-4,h,bg)
        box(p,x,y+2,w,h-6,bg)
        box(p,x+2,y,w-4,2,'#70ffffff' if accent else EDGE)
        box(p,x+2,y+h-4,w-4,4,shade)
        if title in ('@menu','@log'):
            im = icon(title[1:])
            p.drawImage(x+(w-im.width())//2,y+(h-im.height())//2-1,im)
        else:
            self.text(x+2,y,w-4,h-3,title,(INK if accent else WHITE) if enabled else DIM,14,True)
