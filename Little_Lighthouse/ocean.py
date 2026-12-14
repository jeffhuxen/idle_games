"""The two views clip a common 200-pixel sea at the edge of the desktop."""
from functools import lru_cache
from math import sin, pi
from random import Random
import time

from PyQt6.QtCore import QRect
from PyQt6.QtGui import QPainter
from art import Canvas, INK, GOLD, CREAM, WHITE, fish, surface, season
from game import BOATS, FISH
from town import village, person, sweep, RED, WOOD

DEPTH = 600
STATIONS = ((36,.49),(71,.68),(67,.39),(25,.78))


def boat_position(g,i,s,reduced=False):
    x,f = STATIONS[i]
    y = round(s*f)
    # Departures pass on the far side of returning boats at the seam.
    phase = g.phase(i)/1000
    distance = min(phase,32-phase)
    if reduced:
        distance = 0 if distance<3 else 10
    lane = -24 if phase < 16 else 10
    if distance <= 5:
        separation = min(1,max(0,(distance-1.8)/2))
        return round(100+17*(3-max(1,distance))),round(s-22+lane*separation)
    frac = min(1,(distance-5)/5)
    # Ease into each fishing ground and turn to face the harbor.
    frac = frac*frac*(3-2*frac)
    start = s-22+lane
    return round(66+(x-66)*frac),round(start+(y-start)*frac)


def trawler(a,g,i,x,y,t):
    phase = g.phase(i)/1000
    d = -1 if phase<16 else 1
    hull = BOATS[i][5]
    # Paint bow to the right in local coordinates.
    a.p.save()
    a.p.translate(x,y)
    a.p.scale(d,1)
    if 10<=phase<=22:
        r = 9+min(5,g.levels[0])
        a.line(-12,-9,-19,3,INK)
        a.line(-19,3,-19,r,'#bfdef8ff')
        a.line(-23,r,-15,r,'#e6fff4c1')
        for k in range(4):
            a.line(-23+k*2,r,-19,r+5,'#8bfff3cd')
        a.box(-20,3,3,2,RED)
        for j in range(3):
            a.box(11+sin(t*2+j)*4,9+j*3,4,1,'#98002c54')
    elif 1<phase<31:
        for j in range(8):
            a.box(-14-((t*12+j*4)%19),j%4-1,3+j%3,1,'#adf2fff7')
    a.oval(0,2,17,2,'#630d3059')
    for j in range(3):
        a.box(-10+sin(t*3+j)*3,4+j*2,18-3*j,1,'#8461ced9')
    a.p.translate(0,round(sin(t*2+i)))
    a.box(-3,-29,1,24,INK)
    a.line(-3,-25,12,-6,INK)
    a.poly([(-3,-29),(-13,-27+sin(t*4)),(-3,-24)],hull)
    a.box(-11,-19,4,10,INK)
    a.box(-11,-17,4,3,hull)
    for j in range(3):
        q = (t*5+j*4)%12
        a.oval(-9-q*.7,-21-q,j+1,j+1,'#76ffebce')
    a.box(-9,-16,17,11,INK)
    a.box(-8,-15,15,10,CREAM)
    a.box(-10,-17,19,3,INK)
    a.box(-9,-17,17,2,hull)
    for xx in (-7,-2,3):
        a.box(xx,-13,4,5,INK)
        a.box(xx,-13,3,4,'#479ab3')
        a.line(xx,-11,xx+2,-13,WHITE)
    person(a,10,-6,GOLD,t)
    a.poly([(-17,-8),(18,-8),(12,1),(-13,1)],INK)
    a.poly([(-15,-7),(16,-7),(11,-1),(-12,-1)],hull)
    a.box(-14,-6,28,1,CREAM)
    for xx in (-9,5):
        a.oval(xx,-4,2,2,INK)
        a.dot(xx,-4,CREAM)
    a.box(-13,0,26,1,'#a6ffff')
    a.box(13,-1,4,1,WHITE)
    a.p.restore()


def whale(a,t,y):
    x = 120-14*t
    y -= round(12*sin(pi*t/10))
    a.oval(x,y,17,8,'#c9e8e9')
    a.oval(x,y-2,16,6,WHITE)
    a.oval(x-10,y-2,1,1,INK)
    a.poly([(x+11,y),(x+21,y-5),(x+18,y-11),(x+25,y-7),(x+31,y-9),(x+26,y),(x+15,y+4)],CREAM)
    a.box(x-18,y+6,36,2,'#6adede')
    for i in range(8):
        a.dot(x-5+sin(3*i)*(t*13+i)%9-4,y-8-(t*10+i)%10,WHITE)


@lru_cache(6)
def seafloor(west,light,depth):
    a = Canvas(depth)
    rand = Random(52+west)
    a.band(0,115,'#1ca9b9' if light=='sun' else '#146488','#195785')
    a.band(115,220,'#195785','#102552')
    a.band(335,depth-335,'#102552','#10132e')
    for i in range(23):
        x = rand.randrange(-20,120)
        a.poly([(x,0),(x+rand.randrange(3,19),0),(x-58,rand.randrange(80,230))],'#0fa9fff4')
    for j in range(6+(depth-DEPTH)//91):
        y = 74+j*91
        side = (j+west)%2
        a.p.save()
        if side:
            a.p.translate(100,0)
            a.p.scale(-1,1)
        for i in range(12):
            x = rand.randrange(0,20)
            yy = y+rand.randrange(0,31)
            r = rand.randrange(4,14)
            a.oval(x,yy,r,r,'#0b2045')
            a.oval(x-1,yy-3,r-2,r-3,'#215277')
            a.box(x-3,yy-r,6,1,'#39889a')
        for i in range(9):
            x = rand.randrange(0,23)
            c = rand.choice(('#158e8b','#2cb38d','#23677c'))
            for h in range(rand.randrange(7,53)):
                xx = x+sin(i+h*.25)*2
                a.box(xx,y-h,2,1,c)
                if h%5==0:
                    a.box(xx+(-2 if h%2 else 2),y-h,2,2,c)
        for i in range(4):
            x = rand.randrange(8,28)
            yy = y+rand.randrange(2,14)
            c = rand.choice(('#ed696e','#fc9764','#9b75bf'))
            a.box(x,yy-10,2,12,c)
            for d in (-1,1):
                a.line(x,yy-2,x+4*d,yy-6,c)
                a.box(x+4*d,yy-10,2,5,c)
        a.p.restore()
    for i in range(200):
        x,y = rand.randrange(100),rand.randrange(depth-55,depth)
        a.oval(x,y+23,rand.randrange(3,9),6,'#1d3860' if y%2 else '#22526c')
    # Shipwreck and a chest on the seabed.
    a.p.translate(0,depth-DEPTH)
    a.p.save()
    a.p.translate(41,565)
    a.p.rotate(-14 if west else 12)
    a.poly([(-31,-22),(27,-22),(20,0),(-24,0)],'#523648')
    for i in range(6):
        a.box(-30+i,-23+4*i,55-2*i,2,'#9f5653')
    a.box(-6,-72,3,51,WOOD)
    a.box(-24,-58,39,2,WOOD)
    a.poly([(-22,-56),(12,-56),(4,-49),(10,-46),(-19,-38)],'#6387a0')
    for i in (-16,-2,12):
        a.oval(i,-14,3,3,INK)
    a.p.restore()
    a.box(64,558,20,14,WOOD)
    a.box(64,562,20,2,GOLD)
    a.box(73,562,3,4,INK)
    a.glow(74,562,17,'#88ffb236')
    return a.done()


def depths(a,s,t,g,west,light,scroll,depth):
    a.blit(seafloor(west,light,depth),0,s)
    for j in range(1+depth//27):
        y = j*27+22+round(4*sin(t+j))
        if y+s<scroll-20 or y+s>scroll+a.img.height()+14:
            continue
        d = 1 if (j+west)%2 else -1
        x = round((t*(4+j%4)*d+41*j+56+west*12)%136)-18
        if j%5==3:
            a.glow(x,y+s,17,'#4ab78eff')
            for i in range(4):
                for q in range(11):
                    a.dot(x-4+i*3+sin(t*3+q),y+s+q,'#ddabcefc')
            a.oval(x,y+s-2,7,5,'#cfb4a6ff')
            a.box(x-7,y+s,15,2,'#edceff')
        else:
            k = j%min(len(FISH),max(4,g.found))
            fish(a,x,s+y,FISH[k][3],d,k)
            if j%3==0:
                fish(a,x-14*d,s+y+7,FISH[k][3],d,k)
        for i in range(5):
            xx,yy = (j*53+i*17)%100,y+s-(t*7+i*6)%30
            a.dot(xx,yy,'#9ad6ffff')
            if i==1:
                a.box(xx,yy+1,2,1,'#77afffff')
    # Bright, broken lip of the waterline.
    for x in range(0,100,2):
        dy = round(sin(x*.3+t*2)+sin(x*.11+t))
        a.box(x,s+dy-2,2,5,'#71d6ef' if light=='sun' else '#459abb')
        a.box(x,s+dy-2,2,2,'#cdf9f5')
        if x%8==2:
            a.box(x,s+dy+5,5,1,'#94befaff')


def draw(p,west,g,w,h,scroll,reduced,hour):
    height = max(round(h*100/w),min(314,round(1.5*h*100/w)))
    s = max(304,min(460,round(height*.79)))
    # On very tall displays continue the reef down to the bottom of the panel.
    depth = max(DEPTH,height-s)
    limit = round((s+depth-height)*h/height)
    offset = min(s+depth-height,round(min(limit,scroll)*height/h))
    a = Canvas(height)
    a.p.translate(0,-offset)
    light = season(time.localtime().tm_hour if hour is None else hour)
    t = 0 if reduced else g.time/1000
    if offset<s+6:
        surface(a,s,t,west,light)
        if not west:
            village(a,s,g,t,light)
        else:
            sweep(a,161,max(128,round(s*.42))-87,t)
            # A distant sail on the horizon and schools breaking the surface.
            sx,sy = (t*.75+19)%125-12,s//3+11
            a.poly([(sx-6,sy),(sx+6,sy),(sx+2,sy+3),(sx-4,sy+3)],INK)
            a.line(sx,sy,sx,sy-13,INK)
            a.poly([(sx-1,sy-12),(sx-1,sy-1),(sx-6,sy-1)],CREAM)
            a.poly([(sx+1,sy-9),(sx+5,sy-1),(sx+1,sy-1)],'#ff9658')
            for j in range(3):
                y = round(s*(.58+j*.11))
                for k in range(5):
                    x = (t*(5+j)+17*j+4*k)%138-19
                    f = (t+3*j-k*.23)%13
                    yy = y+(k%3)*3
                    if f<1:
                        a.oval(x,yy-8*sin(pi*f),2,1,'#fef4cc')
                        a.box(x-4,yy,4,1,'#a5fbff')
                    else:
                        a.box(x,yy,3,1,'#6c0a525d')
                        a.dot(x-1,yy-1,'#84095667')
            for x,y in ((12,s*.62),(86,s*.54),(50,s*.87)):
                y += sin(t*3+x)
                a.oval(x,y+2,5,1,'#719ffafa')
                a.box(x-2,y-4,5,6,RED)
                a.box(x-2,y-2,5,2,CREAM)
                a.box(x,y-8,1,4,INK)
                a.dot(x,y-9,GOLD)
            if g.whale and g.next_sale()[0]<=10000:
                whale(a,5 if reduced else 10-g.next_sale()[0]/1000,s*.58)
        boats = [(y,x,i) for i in range(g.fleet) for x,y in [boat_position(g,i,s,reduced)]]
        for y,x,i in sorted(boats):
            x -= 0 if west else 100
            if -35<x<135:
                trawler(a,g,i,x,y,t)
        if not west and g.time-g.last_time<2300:
            for i in range(5):
                x = 29+i*5
                y = s-50-(0 if reduced else 10*sin((g.time-g.last_time)*.0013+i*.4))
                a.oval(x,y,2,3,WOOD)
                a.oval(x,y-1,2,2,GOLD)
                a.dot(x-1,y-2,WHITE)
    depths(a,s,t,g,west,light,offset,depth)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,False)
    p.drawImage(QRect(0,0,w,h),a.done())
    return limit
