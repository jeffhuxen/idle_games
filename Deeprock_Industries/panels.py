"""Scrollable control pages. All navigation is local to one edge."""
from art import box, worker
from hud import PANEL, SLATE, EDGE, WHITE, DIM, GOLD, MINT, LEFT, RIGHT, short
from game import HIRING_FLOORS


def row(a,y,label,value,color=WHITE):
    w = a.w
    a.text(10,y,w//2-8,21,label,DIM,13,False,LEFT)
    a.text(w//2,y,w//2-10,21,value,color,14,True,RIGHT)
    return y+22


def heading(a,y,label):
    box(a.p,0,y,a.w,1,EDGE)
    a.text(10,y+4,a.w-20,23,label,a.accent,14,True,LEFT)
    return y+30


def upgrades(a,g):
    w = a.w
    y = 8
    for i,u in enumerate(g.upgrades):
        a.text(10,y,w-57,24,u.name,WHITE,15,True,LEFT)
        a.text(w-47,y,37,24,f'Lv {u.level}',MINT,13,True,RIGHT)
        y = a.wrap(y+24,u.description)
        ready = g.cash >= u.cost
        a.button(('buy',i),9,y+2,w-18,f'Buy  ${short(u.cost)}',GOLD,ready,h=31)
        y += 46
        box(a.p,8,y-5,w-16,1,SLATE)
    return a.wrap(y,'A truck leaves every 20s. Balance the mine, truck and smelters to keep ore moving.')+8


def report(a,g):
    y = heading(a,6,'Production')
    y = row(a,y,'Mined',f'{g.mine_rate:.2f}/s')
    y = row(a,y,'Truck',f'{g.capacity} ore')
    y = row(a,y,'Smelt',f'{g.factory_rate:.2f}/s')
    y = row(a,y,'Price',f'${short(g.price)}')
    y = row(a,y,'In mill',short(g.stock))
    capacity = g.capacity/20
    if capacity < min(g.mine_rate,g.factory_rate):
        hint = 'A bigger truck can carry more ore.'
    elif g.mine_rate < g.factory_rate:
        hint = 'Drill rigs can feed the smelters faster.'
    else:
        hint = 'Faster smelters can turn more ore into cash.'
    y = a.wrap(y+4,hint,MINT)
    y = heading(a,y+6,'Milestones')
    name,depth = g.next_seam
    y = a.wrap(y,f'{name} at {depth:,} m. Ore value rises every two galleries.',WHITE)
    hire = next((n for n in HIRING_FLOORS if g.floors<n),None)
    if hire:
        y = a.wrap(y,f'Two new hires on floor {hire}.',WHITE)
    if g.floors<20:
        y = a.wrap(y,'Build floor 20 to launch rockets every five minutes.',WHITE)
    else:
        y = a.wrap(y,f'Next launch in {(60-g.time-1)%300+1}s.',WHITE)
    y = heading(a,y+6,'Lifetime')
    for label,value in [('Mined',g.mined),('Trucks',g.shipments),('Sold',g.sold),
                        ('Flights',g.launches)]:
        y = row(a,y,label,short(value))
    y = row(a,y,'Earned','$'+short(g.earned),GOLD)
    return y+10


def journal(a,g):
    y = 9
    a.button('Report',8,y,a.w-16,'Production',MINT)
    y += 44
    summary = a.view.c.session.summary
    if summary:
        y = a.wrap(y,summary,MINT)+6
    for seconds,message in g.log:
        if summary and message == summary:
            continue
        stamp = f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}'
        box(a.p,10,y,a.w-20,1,SLATE)
        a.text(10,y+3,a.w-20,18,stamp,GOLD,12,True,LEFT)
        y = a.wrap(y+23,message,WHITE)+6
    return y


def portrait(a,x,y,i,scale):
    p = a.p
    p.save()
    p.translate(x,y)
    p.scale(scale,scale)
    worker(p,0,0,i,0)
    p.restore()


def crew(a,g):
    y = 8
    for side,title in enumerate(('Mine','Factory')):
        y = heading(a,y,f'{title}  ·  {len(g.workers)//2}')
        for i in range(side,len(g.workers),2):
            w = g.workers[i]
            over = a.hotspot(('person',i),6,y,a.w-12,50)
            box(a.p,6,y,a.w-12,50,SLATE if over else PANEL)
            portrait(a,23,y+41,i,2)
            a.text(41,y+4,a.w-51,20,f'{w.name}  ·  {w.level}',WHITE,14,True,LEFT)
            a.text(41,y+24,a.w-51,20,'On break' if g.resting(i) else w.focus,
                   GOLD if side==0 else MINT,13,False,LEFT)
            y += 54
        y += 6
    return a.wrap(y,'Choose a worker to see their story or change their assignment.')+8


def profile(a,g):
    i = a.view.person
    w = g.workers[i]
    portrait(a,a.w//2,74,i,4)
    a.text(6,79,a.w-12,21,w.trait,GOLD,15,True)
    a.text(6,101,a.w-12,21,g.task(i),WHITE,14)
    y = row(a,128,'Mood',f'{w.mood}%',MINT)
    y = row(a,y,'Level',str(w.level))
    a.meter(10,y+2,a.w-20,w.xp,MINT)
    y = heading(a,y+22,'Assignment')
    y = a.wrap(y,g.perk(i))
    for focus in g.focuses(i):
        selected = focus == w.focus
        a.button(('focus',focus),9,y+3,a.w-18,('✓  ' if selected else '')+focus,
                 MINT if selected else None,h=31)
        y += 37
    a.text(5,y+3,a.w-10,22,g.effect(i),MINT,14,True)
    a.button(('friend',i^1),9,y+32,a.w-18,'Visit '+w.friend,h=31)
    y = heading(a,y+78,'About '+w.name)
    y = a.wrap(y,w.biography,WHITE)
    y = heading(a,y+6,'Memories')
    for memory in w.history:
        y = a.wrap(y,memory,WHITE)+5
    return y+4


def menu(a,g):
    d,prefs,w = a.view.c.desktop,a.view.c.prefs,a.w
    y = 8
    def button(key,label,accent=None):
        nonlocal y
        a.button(key,8,y,w-16,label,accent)
        y += 41
    button('Guide','How to play',MINT)
    a.text(4,y,w-8,25,f"Width   {prefs['width']} px",WHITE,14,True)
    y += 28
    half = (w-22)//2
    a.button('smaller',8,y,half,'−',enabled=prefs['width']>120)
    a.button('larger',14+half,y,half,'+',enabled=prefs['width']<180)
    y += 41
    button('compact','Compact')
    button('reduced','Motion  '+('low' if prefs['reduced'] else 'full'))
    if len(d.app.screens())>1:
        button('monitor',prefs['monitor'] or 'Main display')
    if d.docked:
        button('overlay','Mode  '+('overlay' if prefs['overlay'] else 'dock'))
    else:
        button('overlay','On top  '+('on' if prefs['overlay'] else 'off'))
    if prefs['overlay']:
        button('pass','Click-through')
    button('hide','Hide both')
    y = a.wrap(y,'Use the tray or launch again to show both sides and restore clicks.')+6
    button('quit','Save & quit')
    return y


def guide(a,g):
    y = 8
    sections = (
        ('Deeprock Industries', 'The mine digs down while the factory rises. Both run while you work or sleep.'),
        ('Ore to cash','Trucks leave every 20s. The factory smelts ore, sells bars and builds floors automatically.'),
        ('Reinvest','Use the log on the left to check production. Buy upgrades on the right. Cash stays yours until you spend it.'),
        ('Meet the crew','Tap a worker to change jobs. Friends work better on matching jobs. Breaks restore mood.'),
        ('Explore','Drag the thin scrollbar for long trips. Tap the depth or floor counter to jump between the road and the newest work.'),
        ('To space','Build 20 floors to open a launch pad. Watch for bonus events every five minutes.'),
    )
    for label,detail in sections:
        y = heading(a,y,label)
        y = a.wrap(y,detail,WHITE)+8
    return y


PAGES = {'Upgrades':upgrades,'Log':journal,'Crew':crew,'Profile':profile,
         'Menu':menu,'Guide':guide,'Report':report}
