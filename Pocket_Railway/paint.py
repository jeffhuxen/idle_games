"""Small shared paint primitives. All hit areas live inside their own strip."""
from functools import lru_cache
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QColor, QFont, QFontMetrics

INK = '#101726'
PANEL = '#1d2a40'
SLATE = '#30405b'
BORDER = '#475d7a'
PAPER = '#fff0cb'
MUTED = '#afc5dc'
GOLD = '#ffcc62'
GREEN = '#6be3ba'
CENTER = Qt.AlignmentFlag.AlignCenter
LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
RIGHT = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter

LETTERS = {
 'A': (14,17,17,31,17,17,17), 'E': (31,16,16,30,16,16,31),
 'I': (31,4,4,4,4,4,31), 'K': (17,18,20,24,20,18,17),
 'N': (17,25,25,21,19,19,17), 'O': (14,17,17,17,17,17,14),
 'P': (30,17,17,30,16,16,16), 'R': (30,17,17,30,20,18,17),
 'T': (31,4,4,4,4,4,4), 'U': (17,17,17,17,17,17,14),
 'Z': (31,1,2,4,8,16,31), ' ': (0,)*7
}
ICONS = {
    'coin': (['   oooo   ','  oyyyyh  ',' oythhyyh ','oytgyyhyyo','oytgyyhygo',
              'oytgyyhogo','ogygyyhooo',' oggyygoo ','  ogggoo  ','   oooo   '],
             dict(o='#944328',y='#ffce42',t='#fffab2',g='#e38022',h='#fff4a6')),
    'ore': (['      bb    ','     bwww   ','  bbbwgssb  ',' bwwgggsnbb ','bwgggssnnwwb',
             'bggsssnwwggb','bsssnnbggssb','bnnnbbbssnnb',' bbb  bnnnb ','       bbb  '],
            dict(b='#0e1421',w='#fcfcf4',g='#a5bfd5',s='#7791af',n='#424e71')),
    'box': (['dddddddddd','dyyyyyyyyg','dyrrddrryg','dygrddrgyg','dyrgddgryg',
             'dyrrggrryg','dyrgddgryg','dygrddrgyg','dyyyyyyyyg','dggggggggg'],
            dict(d='#6f3831',y='#ffca64',r='#cf7638',g='#a65432'))
}


@lru_cache(64)
def font(px, bold):
    f = QFont('Ubuntu')
    f.setPixelSize(px)
    f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Medium)
    return f


class Paint:
    def __init__(self, p, w, h, hover, pressed):
        self.p, self.w, self.h = p, w, h
        self.hover, self.pressed = hover, pressed
        self.hits = {}
        self.offset = 0

    def box(self,x,y,w,h,color):
        self.p.fillRect(x,y,w,h,QColor(color))

    def text(self,x,y,w,h,text,color=PAPER,size=14,bold=False,align=CENTER):
        while size > 10 and QFontMetrics(font(size,bold)).horizontalAdvance(text) > w:
            size -= 1
        self.p.setFont(font(size,bold))
        self.p.setPen(QColor(color))
        self.p.drawText(QRect(x,y,w,h),align,text)

    def wrap(self,y,text,color=MUTED,size=13):
        line = ''
        fm = QFontMetrics(font(size,False))
        dy = fm.height()+2
        for word in text.split():
            test = (line+' '+word).strip()
            if line and fm.horizontalAdvance(test) > self.w-20:
                self.text(10,y,self.w-20,dy,line,color,size,False,LEFT)
                y += dy
                line = word
            else:
                line = test
        self.text(10,y,self.w-20,dy,line,color,size,False,LEFT)
        return y+dy+4

    def sign(self,y,text,color):
        x = (self.w-12*len(text)+2+6*text.count(" "))//2
        for letter in text:
            for j,row in enumerate(LETTERS[letter]):
                for i in range(5):
                    if row & (16 >> i):
                        self.box(x+2*i,y+2*j+2,2,2,INK)
                        self.box(x+2*i,y+2*j,2,2,color)
            x += 6 if letter == " " else 12

    def icon(self,name,x,y,s=2):
        rows, colors = ICONS[name]
        for j,row in enumerate(rows):
            for i,k in enumerate(row):
                if k!=' ':
                    self.box(x+i*s,y+j*s,s,s,colors[k])

    def meter(self,x,y,w,f,color):
        self.box(x,y,w,7,INK)
        fill = round((w-2)*min(1,f))
        self.box(x+1,y+1,fill,5,color)
        self.box(x+1,y+1,fill,1,'#68ffffff')
        for i in range(1,10):
            self.box(x+round(w*i/10),y+1,1,5,'#65101726')

    def button(self,action,x,y,w,title,accent=False,enabled=True,h=32):
        r = QRect(x,y+self.offset,w,h)
        over = enabled and self.hover is not None and r.contains(self.hover)
        if enabled:
            self.hits[action] = r
        bg = ('#ffe89c' if over else GOLD) if accent else (BORDER if over else SLATE)
        edge = '#bf692b' if accent else '#121d2e'
        if not enabled:
            bg,edge = '#222f44', INK
        if self.pressed and over:
            y += 2
        self.box(x+2,y+2,w-4,h-1,edge)
        self.box(x,y+2,w,h-5,bg)
        self.box(x+2,y,w-4,h-2,bg)
        self.box(x+2,y,w-4,2,'#fff0a9' if accent else BORDER)
        self.text(x+3,y,w-6,h-2,title,(INK if accent else PAPER) if enabled else MUTED,14,True)
