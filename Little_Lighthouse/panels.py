"""In-strip reference pages, purchases and desktop controls."""
from math import ceil

from art import Canvas, fish
from game import BOATS, TOWN, FISH, UPGRADES
from paint import BORDER, GOLD, GREEN, MUTED, PAPER, LEFT


def status(game,i):
    phase = game.phase(i)
    if phase<1300 or phase>30700:
        return 'At the pier'
    if phase<10000:
        return 'Heading out'
    if phase<22000:
        return 'Fishing'
    return 'Coming home'


def fleet(a,c):
    g,w = c.game,a.w
    y = a.wrap(12,f'{g.trips:,} landings',GREEN,15)
    y = a.wrap(y,'Boats fish and sell their hauls every 32 seconds.')+8
    for i,(name,place,needed,_,_,color) in enumerate(BOATS):
        a.box(9,y,w-18,1,BORDER)
        a.box(10,y+12,9,9,color)
        a.text(25,y+6,w-33,20,name,PAPER,16,True,LEFT)
        y = a.wrap(y+29,place,GREEN)
        if i < g.fleet:
            y = a.wrap(y,status(g,i)+f' · {g.load(i)} fish')
            y = a.wrap(y,f'Sale in {ceil((32000-g.phase(i))/1000)}s',GOLD)
        else:
            y = a.wrap(y,f'Joins after {needed} landings.')
        y += 9
    return y


def book(a,c):
    g,w = c.game,a.w
    y = a.wrap(10,f'{g.found} / {len(FISH)} found',GREEN,15)
    y = a.wrap(y,f'Base price is {g.price} coins per fish. Some species earn extra.')
    for i,(target,name,value,color) in enumerate(FISH):
        a.box(9,y,w-18,1,BORDER)
        icon = Canvas(10,14)
        fish(icon,7,5,color if g.catches[i] else BORDER,1,i)
        a.p.drawImage(8,y+9,icon.done().scaled(28,20))
        a.text(40,y+6,w-48,23,name if g.catches[i] else '???',PAPER,14,True,LEFT)
        label = f'{g.catches[i]:,} sold · +{value}' if g.catches[i] else f'Landing {target:,}'
        a.text(10,y+28,w-20,20,label,GOLD if g.catches[i] else MUTED,13,False,LEFT)
        y += 57
    return y


def upgrades(a,c):
    w,g = a.w,c.game
    a.text(8,6,w-16,27,f'{g.coins:,} coins',GOLD,16,True)
    y = 40
    for i,name in enumerate(UPGRADES):
        level,price = g.levels[i],g.cost(i)
        a.box(0,y,w,1,BORDER)
        a.text(8,y+8,w-16,23,name,PAPER,15,True,LEFT)
        a.text(8,y+30,w-16,20,f'Level {level}',GREEN,13,False,LEFT)
        y += 53
        if price:
            desc = ('Catch 2 more fish per boat on every trip.',
                    f'Base price rises from {g.price} to {g.price+1} coins per fish.',
                    f'Whale bonus rises from {g.bonus}× to {g.bonus+1}×.')[i]
            y = a.wrap(y,desc)
        can = price is not None and g.coins>=price
        a.button('buy'+str(i),9,y+3,w-18,f'{price:,} coins' if price else 'Max level',can,can)
        y += 48
    return a.wrap(y,'The white whale visits on landing 4 and every 24 landings after that.')+8


def log(a,c):
    g, w = c.game,a.w
    y = 12
    if c.session.summary:
        y = a.wrap(y,'While away',GOLD,14)
        y = a.wrap(y,c.session.summary,PAPER)+6
    y = a.wrap(y,f'{g.sold:,} fish sold in {g.trips:,} trips.',GREEN,14)
    if g.trips:
        y = a.wrap(y,f'Last sale · {FISH[g.last_fish][1]} for {g.last_sale:,} coins.')
    if g.stage+1<len(TOWN):
        sold, name, _ = TOWN[g.stage+1]
        y = a.wrap(y,f'{name} opens at {sold:,} fish sold. Each landmark adds 1 coin per fish.')
    for ms,msg in g.log:
        if msg == c.session.summary:
            continue
        a.box(10,y,w-20,1,BORDER)
        a.text(10,y+5,w-20,20,f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}',GOLD,12,True,LEFT)
        y = a.wrap(y+26,msg,PAPER)+8
    return y


def menu(a,c):
    d, prefs, w = c.desktop,c.prefs,a.w
    y = 8
    def button(key,label):
        nonlocal y
        a.button(key,8,y,w-16,label)
        y += 40
    a.text(6,y,w-12,25,'Little Lighthouse',GREEN,15,True)
    y += 30
    button('Log','Harbor log')
    a.text(6,y,w-12,20,f"Width  {prefs['width']} px",PAPER,13)
    y += 26
    half = (w-22)//2
    a.button('smaller',8,y,half,'−',enabled=prefs['width']>120)
    a.button('larger',14+half,y,half,'+',enabled=prefs['width']<180)
    y += 40
    button('compact','Compact')
    button('reduced','Motion  '+('low' if prefs['reduced'] else 'full'))
    if len(d.app.screens())>1:
        button('monitor',prefs['monitor'] or 'Main display')
    if d.docked:
        button('overlay','Mode  '+('overlay' if prefs['overlay'] else 'dock'))
    else:
        y = a.wrap(y,'Movable windows')
        button('overlay','On top  '+('on' if prefs['overlay'] else 'off'))
    if prefs['overlay']:
        button('pass','Click-through')
    button('hide','Hide both')
    y = a.wrap(y,'Use the tray or launch again to restore both windows and clicks.')+4
    button('quit','Save & quit')
    return y+6


PAGES = {'Fleet':fleet, 'Fish book':book, 'Upgrades':upgrades, 'Log':log, 'Menu':menu}
