"""Port Luma. Each new landmark occupies a real place on the hillside."""
from math import sin, cos, pi
from random import Random
from art import Canvas, CREAM, GOLD, WHITE, INK

RED = '#e14c39'
BRICK = '#973451'
WOOD = '#995039'
OAK = '#e39750'
SHADOW = '#494061'


def sweep(a,x,lamp,t):
    # The far edge of the cone swings in and out of the picture.
    f = cos(t*.76+3)
    reach = 115*f
    for width,c in ((25,'#34fff4a1'),(16,'#54fff9bf'),(6,'#4effffdb')):
        a.poly([(x,lamp-2),(x+reach,lamp-width*abs(f)),(x+reach,lamp+width*abs(f)),(x,lamp+2)],c)


def beacon(a,x,y,light,level,t):
    night = light != 'sun'
    lamp = y-82
    sweep(a,x,lamp,t)
    a.box(x-19,y-4,39,6,INK)
    for j in range(70):
        r = 15-j//10
        a.box(x-r,y-j,2*r+1,1,INK)
        red = j//14%2
        for dx,w,c in ((-r+1,2*r-1,BRICK if red else '#9998bd'),
                       (-r+1,r+3,RED if red else '#efd3aa'),
                       (-r+2,r-4,'#ff7751' if red else WHITE)):
            a.box(x+dx,y-j,w,1,c)
    for i in (22,42,59):
        a.box(x-2,y-i-1,5,8,INK)
        a.box(x-1,y-i,3,5,GOLD if night else '#5a91a7')
        a.box(x-1,y-i,1,3,CREAM)
        a.box(x-3,y-i+6,7,1,SHADOW)
    a.box(x-5,y-13,11,14,INK)
    a.box(x-3,y-12,7,12,WOOD)
    a.dot(x+2,y-6,GOLD)
    for j in range(3):
        a.box(x-6-j,y-2+2*j,13+2*j,2,SHADOW)
        a.box(x-6-j,y-2+2*j,13+2*j,1,'#dfc596')
    a.box(x-11,lamp-7,23,17,INK)
    a.box(x-9,lamp-5,19,12,'#ff912b')
    a.box(x-7,lamp-5,15,11,GOLD)
    for i in (-6,6):
        a.box(x+i,lamp-6,1,13,WOOD)
    a.box(x-3,lamp-5,7,10,WHITE)
    a.box(x-16,lamp+10,33,4,INK)
    for j in range(-15,16,5):
        a.box(x+j,lamp+4,1,7,INK)
    a.box(x-15,lamp+4,31,1,INK)
    a.box(x-13,lamp+11,27,1,RED)
    a.box(x,lamp-26,1,18,INK)
    a.poly([(x+1,lamp-25),(x+10,lamp-22+sin(t*4)),(x+1,lamp-19)],RED if level<3 else GOLD)
    for j in range(10):
        r = 14-j
        a.box(x-r,lamp-7-j,2*r+1,1,INK)
        if 1<j<9:
            a.box(x-r+2,lamp-7-j,2*r-3,1,BRICK)
            a.box(x-r+2,lamp-7-j,r+1,1,RED)
            a.box(x-r+4,lamp-7-j,4,1,'#ff9355')
    a.box(x-4,lamp-18,9,3,INK)
    a.box(x-2,lamp-19,5,2,GOLD)
    a.glow(x,lamp,22+level,'#eaffc24b' if night else '#aaffd454')
    a.oval(x,lamp,3,4,WHITE)


def app_icon():
    a = Canvas(110,110)
    a.box(0,0,110,110,'#174469')
    beacon(a,55,107,'moon',1,0)
    return a.done()


def pine(a,x,y,h):
    a.box(x-1,y-h,3,h,WOOD)
    for k in range(3):
        r = int(h*(.24-.04*k))
        z = y-3-int(k*h*.22)
        a.poly([(x-r,z),(x,z-2*r-2),(x+r,z)],'#154255')
        a.poly([(x-r,z-2),(x,z-2*r-2),(x+1,z-2)],'#207261')
        a.line(x-r+2,z-4,x,z-2*r-2,'#67a557')


def cottage(a,x,y,i,night,t,market):
    roof = (RED,'#239996','#eb8242','#507cb4','#d4504d','#4f9784','#cc6840','#4497b6')[i]
    h = [17,13,16,17,24,22,36,20][i]
    z = y-h
    a.box(x-13,z,27,h+2,INK)
    a.box(x-12,z,25,h,CREAM)
    a.box(x+4,z,9,h,'#cb926c')
    a.box(x-12,y-2,25,2,WOOD)
    if i in (0,2,4):
        a.box(x+6,z-15,5,13,BRICK)
        a.box(x+5,z-15,7,2,INK)
        for j in range(3):
            dy = (t*5+6*j)%18
            a.oval(x+8+dy*.34+sin(dy*.5),z-17-dy,1+j,1+j,'#7bf6dfcb')
    for j in range(12):
        w = 16-j
        a.box(x-w,z-j,2*w,1,INK)
        if 1<j<11:
            a.box(x-w+2,z-j,w*2-4,1,roof)
            a.box(x-w+2,z-j,6,1,'#5fffd696')
            if j%3==2:
                a.box(x-w+3,z-j,w*2-6,1,'#56252b58')
    a.box(x-4,y-9,6,9,INK)
    a.box(x-3,y-8,4,8,WOOD)
    a.dot(x,y-4,GOLD)
    for dx in (-9,7):
        for floor in range(1+(i==4)):
            b = y-10-floor*10
            a.box(x+dx-2,b,5,7,INK)
            a.box(x+dx-1,b+1,3,4,GOLD if night else '#468ba7')
            a.box(x+dx-1,b+1,1,3,WHITE)
            if night:
                a.glow(x+dx,b+2,7,'#99ffb034')
    if i == 1:
        for j in range(8):
            a.box(x-16+j*4,z+1,4,5+j%2,CREAM if j%2 else RED)
        for j in range(1+min(3,market)):
            a.box(x-14+j*7,y-2,6,4,WOOD)
            a.box(x-14+j*7,y-3,6,2,GOLD)
    elif i==5:
        for j in range(4):
            ang = t*.8+j*pi/2
            for radius in range(2,18):
                a.box(x+cos(ang)*radius-1,z+1+sin(ang)*radius-1,3,3,INK)
                if radius>5:
                    a.box(x+cos(ang)*radius-1,z+1+sin(ang)*radius-1,2,2,CREAM)
        a.oval(x,z+1,2,2,GOLD)
    elif i==6:
        a.oval(x,z+8,6,6,INK)
        a.oval(x,z+8,5,5,CREAM)
        a.line(x,z+8,x,z+4,INK)
        a.line(x,z+8,x+3,z+9,INK)
    elif i==7:
        a.oval(x,z,13,12,INK)
        a.oval(x,z,12,11,'#5da4b5')
        a.line(x,z-3,x-11,z-14,INK)
        a.line(x+1,z-3,x-10,z-14,INK)
        a.oval(x-11,z-14,2,2,GOLD)


def person(a,x,y,c,t):
    for i in (-1,1):
        a.box(x+i,y-2,1,2+int(sin(t*6)*i>.2),INK)
    a.box(x-2,y-6,5,4,INK)
    a.box(x-1,y-6,3,4,c)
    a.box(x-1,y-9,4,3,'#ffc783')
    a.dot(x+1,y-8,INK)
    a.box(x-2,y-10,5,2,INK)
    a.box(x-2,y-11,4,2,c)


def lantern(a,x,y,night):
    a.box(x-1,y-14,2,14,INK)
    a.box(x-3,y-17,6,6,INK)
    a.box(x-2,y-16,4,4,GOLD)
    if night:
        a.glow(x,y-14,14,'#ebffac26')
    a.box(x-1,y-16,2,3,CREAM)


def village(a,s,g,t,light):
    night = light != 'sun'
    base, pier = max(128,round(s*.42)),s-35
    rand = Random(123)
    gap = (pier-base-11)//4
    # The path winds back and forth over four stepped rock faces.
    for i in range(5):
        y = base+i*gap
        x = [24,8,1,8,21][i]
        face = gap+4 if i<4 else pier-y
        a.box(x,y,100,face,SHADOW)
        for j in range(x,100,5):
            ht = min(face,rand.randint(7,gap))
            a.box(j,y,5,ht,'#75586a')
            a.box(j,y,3,ht-3,'#ab7370')
        a.box(x-3,y-4,105,9,'#337159')
        a.box(x-3,y-4,105,5,'#78aa47')
        a.box(x,y-4,100,2,'#c1d65c')
        for j in range(33):
            xx = rand.randrange(x,100)
            a.box(xx,y+rand.randint(-4,4),rand.randrange(1,4),2,rand.choice(('#5e953f','#376442','#dde172','#e88a4c')))
        if i:
            start = 42 if i%2 else 65
            direction = 1 if i%2 else -1
            for j in range(gap):
                xx = start+round(direction*23*j/gap)
                a.box(xx-4,y-gap-3+j,10,1,WOOD if j%3==0 else '#edb874')
        if i==0:
            for xx in (29,37,84,95):
                pine(a,xx,y-3,rand.randrange(18,37))
            beacon(a,61,y-5,light,g.levels[2],t)
        else:
            for side in range(2):
                k = ((5,7),(2,4),(0,6),(3,1))[i-1][side]
                xx = ((24,83),(23,80),(23,82),(34,82))[i-1][side]
                if g.stage>=k:
                    cottage(a,xx,y-4,k,night,t,g.levels[1])
                else:
                    pine(a,xx-5,y-3,21)
                    pine(a,xx+5,y-3,rand.randrange(21,33))
            if i<=g.stage+1:
                person(a,52+11*sin(t*.52+i*2),y-2, (GOLD,RED,'#6adad9',CREAM)[i-1],t)
        if night and i<4:
            a.box(0,y+1,100,gap-6,'#44172556')
    # Quay and pilings
    a.box(20,pier-8,80,10,'#5f4354')
    for x in range(21,100,12):
        a.box(x,pier,4,14,INK)
        a.box(x,pier,2,11,WOOD)
        a.box(x-2,pier+14,9,1,'#94c9edec')
    a.box(18,pier-4,82,8,INK)
    a.box(18,pier-4,82,5,OAK)
    for x in range(19,100,5):
        a.box(x,pier-4,1,5,WOOD)
    for x in (22,94):
        lantern(a,x,pier-4,night)
    for x in (74,82):
        a.box(x,pier-11,7,7,WOOD)
        a.line(x,pier-11,x+6,pier-5,OAK)
        a.line(x+6,pier-11,x,pier-5,OAK)
    person(a,46+16*sin(t*.7),pier-4,RED,t)
    if g.stage>=8:
        for j in range(6):
            lantern(a,12+15*j,base+gap*3-1,True)
    if g.stage>=9:
        for i in range(20):
            x = i*5
            y = pier-22+5*sin(i*pi/20)
            a.line(x,y,x+5,y,INK)
            a.poly([(x,y),(x+4,y),(x+2,y+5)],(RED,GOLD,CREAM)[i%3])
