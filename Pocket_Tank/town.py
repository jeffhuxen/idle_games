"""Two fishing villages, drawn from the outer shore toward the open bay."""
from functools import lru_cache
from math import sin, cos, pi
from random import Random
from PyQt6.QtGui import QPainter, QLinearGradient
from sprites import box, line, oval, poly, color, image, INK, WHITE, crate

HEIGHT = 144
WOOD = '#773b32'
ROOFS = (('#8a2634','#de3d2b','#ff8140'),('#133c64','#107e98','#4fced4'),
         ('#a74624','#f39229','#ffe165'),('#703457','#b53655','#ff8261'))


def lighting(hour):
    if 7 <= hour < 17:
        return 0
    return 1 if 5 <= hour < 7 or 17 <= hour < 20 else 2


def window(p, x, y, night):
    box(p,WOOD,x-1,y-1,7,9)
    box(p,INK,x,y,5,6)
    for i in (0,3):
        box(p,'#ffaf34' if night else '#3d769b',x+i,y,2,5)
        box(p,'#fff590' if night else '#90d9ea',x+i,y,2,3)
    box(p,'#ffcd7b',x-1,y+6,7)


def house(p, x, base, w, h, roof, night):
    y = base-h
    dark, mid, lit = ROOFS[roof]
    box(p,INK,x,y,w,h)
    box(p,'#d2814b',x+1,y+1,w-2,h-2)
    box(p,'#ffe4a1',x+1,y+2,w-7,h-4)
    for j in range(y+5,base-1,4):
        box(p,'#eeb772',x+1,j,w-7)
    box(p,WOOD,x+w-7,y-14,5,11)
    box(p,'#ed8a54',x+w-6,y-14,2,8)
    box(p,INK,x+w-8,y-15,7,2)
    for i in range(11):
        a = x+6-i
        b = w-9+i*2
        box(p,INK,a,y-9+i,b)
        box(p,dark if i%3==0 else mid,a+2,y-9+i,b-4)
        box(p,lit,a+2,y-9+i,2)
        if i%3:
            for j in range(6,b-3,6):
                box(p,lit,a+j,y-9+i,1)
    box(p,lit,x+6,y-10,w-9)
    box(p,INK,x-3,y+2,w+6,2)
    box(p,WOOD,x+2,base-12,7,12)
    box(p,'#a44f32',x+3,base-11,5,10)
    box(p,WHITE,x+6,base-6)
    window(p,x+11,base-11,night)
    if w>23:
        window(p,x+w-9,base-11,night)
    if h>22:
        for j in range(4,w-6,9):
            window(p,x+j,y+6,night)
        for i in range(0,w-5,3):
            box(p,WHITE if i%2 else mid,x+i,base-14,3,4-i%2)


def lighthouse(p, x, night):
    for j in range(48):
        w = 6+j//11
        stripe = j//9%2
        box(p,INK,x-w,64+j,2*w+1)
        box(p,'#a0363d' if stripe else '#8da5b3',x-w+1,64+j,2*w-1)
        box(p,'#ff4b36' if stripe else '#fff1c2',x-w+1,64+j,w+3)
    for j in (68,86,103):
        window(p,x-3,j,night)
    box(p,INK,x-8,51,17,13)
    box(p,'#ffb62d',x-6,52,13,10)
    box(p,WHITE,x-4,52,7,9)
    for i in (-6,-2,3,7):
        box(p,INK,x+i,52,1,10)
    box(p,INK,x-11,61,23,3)
    box(p,INK,x-11,57,23)
    box(p,INK,x,35,1,13)
    for i in range(9):
        box(p,INK,x-i-1,43+i,2*i+3)
        box(p,'#ef4328',x-i,43+i,2*i+1)
        box(p,'#ffae55',x-i,43+i,2)


def mill(p, x, night):
    poly(p,INK,(x-14,112),(x-8,51),(x+8,51),(x+14,112))
    poly(p,'#ca7f51',(x-12,111),(x-7,53),(x+7,53),(x+12,111))
    poly(p,WHITE,(x-12,111),(x-7,53),(x+2,53),(x+4,111))
    for j in range(14):
        box(p,INK,x-j-1,39+j,2*j+3)
        box(p,'#177f9b',x-j,39+j,2*j)
        box(p,'#63dada',x-j,39+j,3)
    for j in (71,92):
        window(p,x-2,j,night)


@lru_cache(36)
def backdrop(west, night, stage):
    rand = Random(44 if west else 58)
    img = image(160,HEIGHT)
    p = QPainter(img)
    grad = QLinearGradient(0,0,0,89)
    for i,c in enumerate((('#348bd9','#76d5fa','#fff2ae'),('#55539d','#ff9777','#ffe888'),
                          ('#111940','#30417d','#b77b94'))[night]):
        grad.setColorAt(i*.5,color(c))
    p.fillRect(img.rect(),grad)
    if night==2:
        for j in range(61):
            x,y = rand.randrange(160),rand.randrange(66)
            box(p,WHITE,x,y)
            if j%13==0:
                box(p,WHITE,x-1,y,3)
                box(p,WHITE,x,y-1,1,3)
    if west:
        for r in (28,23,19,16):
            oval(p,'#23ffefa1',103,33,r)
        oval(p,WHITE,103,33,13)
        if night==2:
            for x,y in ((96,30),(108,38),(103,25)):
                oval(p,'#ffe2ab',x,y,2)
    for x,y in ((-2,19),(50,40),(149,25 if west else 16),(101,56 if west else 42)):
        light,shade = (('#ffffe8','#d4ecf5'),('#ffe999','#ffa46f'),('#56669f','#3a4980'))[night]
        for j in range(6):
            r = rand.randint(4,10)
            oval(p,light,x-16+j*6,y-r+2,r)
            oval(p,shade,x-14+j*6,y-r+5,r-2)
        box(p,light,x-30,y+2,63,2)
        box(p,light,x+2,y+6,37)
    for x in range(160):
        y = round(75+7*sin(x*.073)+3*cos(x*.23)+rand.random()*2)
        box(p,('#73afba','#aa7885','#48487d')[night],x,y,1,96-y)
        y = round(77+10*sin(x*.045+3)+rand.random()*3)
        box(p,('#367d8c','#73597d','#253761')[night],x,y,1,97-y)
    box(p,('#4ebcd3','#dc827c','#485695')[night],0,89,160,55)
    for j in range(120):
        box(p,'#75e9fff7',rand.randrange(80,160),rand.randrange(90,144),rand.randrange(1,14))
    # Rising bank behind the cottages.
    poly(p,'#224962',(0,59),(44,71),(100,93),(119,125),(0,125))
    for i in range(88):
        x = rand.randrange(107)
        y = rand.randrange(57+x//3,117)
        oval(p,'#134451',x,y,7)
        oval(p,'#1d7963',x-1,y-2,6)
        oval(p,'#72b94c',x-2,y-4,4)
        box(p,'#c5dc52',x-4,y-7,3,2)
    house(p,43,86,22,19,2 if west else 0,night)
    if stage:
        house(p,71,92,19,24,1 if west else 2,night)
    if stage>=3:
        house(p,2,78,20,18,3,night)
    if west:
        lighthouse(p,20,night)
    else:
        mill(p,27,night)
    house(p,-8,122,25,19,1 if west else 3,night)
    house(p,30,122,28,28,0 if west else 2,night)
    house(p,60,122,23,20,1 if west else 0,night)
    house(p,84,122,21,17,2 if west else 1,night)
    if stage>=2:
        house(p,106,122,19,16,3,night)
    for x in range(0,106,7):
        oval(p,'#165448',x,122,5)
        oval(p,'#76b937',x,120,4)
        box(p,WHITE if x%2 else '#ff746c',x,118,2,2)
    for x in (6,39,90,124):
        box(p,INK,x,121,7,24)
        box(p,'#ac6850',x+1,122,3,22)
        box(p,'#ffe295',x+1,121,5,2)
    box(p,INK,0,125,137,10)
    for y in (126,130):
        box(p,'#a05032',0,y,136,3)
        box(p,'#ffaa55',0,y,136)
        for x in range(3,136,13):
            box(p,WOOD,x,y,1,3)
    if stage>=4:
        crate(p,12,112)
    if night:
        box(p,'#32241f4d' if night==1 else '#58202360',0,53,160,91)
        for x,y in ((4,111),(41,111),(71,111),(95,111),(54,75)):
            oval(p,'#36ffbd4a',x+2,y+2,8)
            box(p,'#ffdb51',x,y,4,5)
            box(p,WHITE,x+1,y,1,4)
    p.end()
    return img


def draw(p, west, t, night, stage):
    p.save()
    if not west:
        p.translate(160,0)
        p.scale(-1,1)
    p.drawImage(0,0,backdrop(west,night,stage))
    if west:
        if night:
            poly(p,'#36fff7a7',(21,55),(160,28+round(16*sin(t))),(160,61+round(16*sin(t))))
            oval(p,'#38ffeda1',20,55,13)
            box(p,WHITE,18,52,5,6)
        for x in range(11):
            y = 35+round(sin(t*3-x*.5))
            box(p,'#ff4830',20+x,y,1,5)
            box(p,'#ffe290',20+x,y+2)
    else:
        for j in range(4):
            a = t*.49+j*pi/2+.61
            u,v = sin(a),cos(a)
            def xy(r,d):
                return 27+round(u*r+v*d),55+round(v*r-u*d)
            poly(p,WOOD,xy(6,-1),xy(25,-1),xy(25,6),xy(6,4))
            poly(p,WHITE,xy(7,0),xy(24,0),xy(24,5),xy(7,3))
            line(p,WOOD,*xy(0,-1),*xy(25,-1),2)
            for r in (11,17,22):
                line(p,'#cf9361',*xy(r,0),*xy(r,4))
        oval(p,INK,27,55,4)
        oval(p,'#ffb743',27,55,2)
    for i in range(4):
        x = round((t*5+i*19+65+int(west)*43)%188)-14
        y = 15+abs(i-2)*7
        flap = round(2*sin(t*4+i))
        c = '#263755' if night != 2 else '#ccdcff'
        line(p,c,x-4,y+flap,x,y+1)
        line(p,c,x,y+1,x+4,y+flap)
    # A moored sailboat rides the tide.
    x,y = 142+round(2*sin(t*.6)),114+round(sin(t*2))
    box(p,INK,x,y-22,1,23)
    poly(p,WHITE,(x-1,y-20),(x-1,y-2),(x-11,y-2))
    poly(p,'#ff5342',(x+2,y-17),(x+2,y-2),(x+10,y-2))
    for i in range(5):
        box(p,INK,x-12+i,y+i,25-i*2)
    box(p,'#ff993f',x-10,y+1,21,2)
    box(p,WHITE,x-14,y+5,28)
    for i in range(14):
        box(p,'#bfffffe4',114+(i*13)%44,92+3*i,4+round(3*sin(i+t*2)))
    if stage>=5:
        for i in range(6):
            box(p,'#ffd148',50+i*10,55+i%2*3,4,5)
    p.restore()
