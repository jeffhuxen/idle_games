"""Scene composition. Coordinates inside the dioramas use an 80-pixel grid."""
import time
from PyQt6.QtGui import QColor, QPainter

import balance
import game
import scenery
import sprites
from paint import GOLD, IVORY, MINT, PEACH, short, metrics
from panels import BADGES, PRIZES, portrait


def phase(s):
    return {'out':'Setting out', 'room':'In battle', 'rest':'Resting',
            'home':'Retreat' if s['trip']['retreat'] else 'Returning'}[s['phase']]


def seconds(s):
    return f"{(s['remaining_ms']+999)//1000}s"


def affordable(s, kind=None):
    return any(not row['error'] and (row['cmd']['action'] == kind if kind else
               row['cmd']['action'] != 'retire') for row in game.offers(s))


def header(p, s):
    w = p.w
    p.fill(0, 0, w, 86, p.panel)
    p.fill(0, 0, w, 2, p.edge)
    p.sign(11, 'DUNGEON' if p.left else 'TAVERN')
    if p.left:
        f = s['floor']
        p.text(3, 31, w-6, 20, game.boss(f) or game.scene(f), IVORY, 14, True)
        p.icon('stairs', 9, 57)
        p.text(29, 53, w-36, 26, f'Floor {f}', p.accent, 15, True)
    else:
        p.text(3, 31, w-6, 20, 'The Crooked Crown', IVORY, 14, True)
        p.wallet(53, s['wallet'])
    p.fill(0, 84, w, 2, p.edge)


def progress(p, s, y):
    p.frame(7, y, p.w-14, 10, '#0b101d', p.edge)
    n = round((p.w-20)*(s['duration_ms']-s['remaining_ms'])/s['duration_ms'])
    p.fill(10, y+3, n, 4, MINT)
    for i in range(1, 10):
        p.fill(10+(p.w-20)*i//10, y+3, 2, 4, '#132435')


def footer(p, s, y, following):
    w = p.w
    p.fill(0, y, w, p.h-y, p.panel)
    p.fill(0, y, w, 2, p.edge)
    if p.left:
        power, diff = game.power(s), game.difficulty(s['floor'])
        p.text(8, y+5, w-42, 23, 'Leaves in' if s['phase']=='rest' else phase(s),
               IVORY, 14, True, 'left')
        p.text(w-34, y+5, 27, 23, seconds(s), MINT, 14, True, 'right')
        progress(p, s, y+32)
        p.icon('power', 7, y+50)
        good = power >= diff
        label = 'Clear' if good else 'Risk'
        result = f'{power} vs {diff} · {label}'
        if metrics(12, True).horizontalAdvance(result) > w-31:
            result = f'{power} ≥ {diff}' if good else f'{power} < {diff}'
        p.text(26, y+46, w-31, 25, result, MINT if good else PEACH, 14, True)
        p.fill(6, y+74, w-12, 1, p.edge)
        p.wallet(y+79, s['pack'], True)
        p.hit(0, y+45, w, 61, ('party',))
        actions = [('Party', ('party',), 'party'), ('Follow', ('follow',), None)]
    else:
        event = s['journal'][0]
        p.icon('book', 8, y+8)
        p.text(29, y+4, w-34, 24, "Bea’s notes", GOLD, 14, True, 'left')
        p.hit(0, y, w, 109, ('journal',))
        end = p.paragraph(y+31, event['headline'], IVORY, 13 if w<140 else 14, True, bottom=y+108)
        if end < y+91:
            if event['kind']=='return':
                rewards = event['detail'].split(' · ')[1:3]
                detail = ' · '.join(rewards)
            elif event['kind']=='away':
                detail = event['detail'].split('.')[0]
            else:
                detail = event['detail']
            p.paragraph(end+2, detail, p.muted, 13, bottom=y+108)
        actions = [('Journal', ('journal',), 'book'), ('Menu', ('menu',), 'gear')]
    split = (w-16)//2 + (4 if w<140 and not p.left else 0)
    for i, (label, action, icon) in enumerate(actions):
        width = w-16-split if i else split
        p.button(6+i*(split+4), p.h-40, width, label, action, icon,
                 hot=p.left and i==1 and not following, h=34)


def compact(p, s, t):
    mid = p.h//2
    w = p.w
    p.fill(0, 0, w, p.h, p.panel)
    p.icon('lantern' if p.left else 'mug', w//2-12, 18, 24)
    if p.left:
        p.text(2, 51, w-4, 26, 'F'+str(s['floor']), MINT, 16, True)
        keys = game.active(s)
        for i, key in enumerate(keys):
            p.image(w//2-20, mid-30*len(keys)+60*i, 40, 52, portrait(s, key, 'idle', t))
        p.text(2, p.h-116, w-4, 19, {'out':'Out', 'room':'Battle', 'home':'Home', 'rest':'Rest'}[s['phase']])
        p.text(2, p.h-95, w-4, 22, seconds(s), MINT, 16, True)
        progress(p, s, p.h-67)
    else:
        for i, item in enumerate(('gold', 'ore')):
            p.icon(item, w//2-12, 62+60*i, 24)
            p.text(2, 88+60*i, w-4, 22, short(s['wallet'][item]), IVORY, 15, True)
        ready = affordable(s)
        p.icon('star' if ready else 'anvil', w//2-12, mid, 24)
        p.text(2, mid+25, w-4, 20, 'Ready' if ready else 'Saving', GOLD, 13, True)
    p.button(5, p.h-42, w-10, '»' if p.left else '«', ('set','compact',False))
    p.hit(0, 0, w, p.h, ('set','compact',False))


class Scene:
    def __init__(self, p, s, t, hour=None):
        self.p, self.s, self.t = p, s, t
        self.w, self.rh = p.w, round(p.w*72/80)
        self.hour = time.localtime().tm_hour if hour is None else hour
        self.still = s['preferences'].get('reduced', False)
        self.progress = 1 - s['remaining_ms']/s['duration_ms']
        self.keys = game.active(s)
        self.moving = s['phase'] in ('out', 'home')
        self.distance = self.progress if s['phase']=='out' else 1-self.progress

    def actor(self, canvas, key, x, pose, y, flip=False):
        image = portrait(self.s, key, pose, self.t)
        if flip:
            image = image.mirrored(True, False)
        canvas.fillRect(x-7, 60, 14, 2, QColor('#65120e1d'))
        canvas.drawImage(x-10, 35, image)
        self.p.hit(round((x-7)*self.w/80), y+round(34*self.w/80),
                   round(15*self.w/80), round(28*self.w/80), ('hero', key))

    def dungeon(self, height, scroll, tracking):
        p, s, rh, w = self.p, self.s, self.rh, self.w
        floor, t = s['floor'], self.t
        # The camera is expressed in absolute room coordinates. Paint visible rooms only.
        margin = min(rh//2, height//7)
        target = max(0, (floor+1)*rh - height + margin)
        limit = max(target, (floor+1)*rh - height//2)
        scroll = target if tracking else min(scroll, limit)
        p.begin(86, 86+height, 0)
        for f in range(scroll//rh, min(floor+1, (scroll+height)//rh+1)):
            self.room(f, f*rh-scroll)
        y = (floor+1)*rh-scroll
        if y < height:
            boss = (floor//balance.BOSS_EVERY + 1)*balance.BOSS_EVERY
            # Reveal a dim glimpse of the rooms ahead on taller screens.
            for j, top in enumerate(range(y, height, rh), 1):
                f = floor+j
                if height-top < rh or f > boss:
                    p.image(0, top, w, rh, scenery.shaft(t))
                else:
                    p.image(0, top, w, rh, scenery.dungeon(f, s['seed'], False, 0))
                    p.image(w//2-w*3//16, top+rh*27//72, w*3//8, rh*34//72,
                            sprites.enemy(f, 0))
                    p.fill(0, top, w, rh, '#b609101f' if f==boss else '#c809101f')
                    p.text(6, top+6, w-12, 20, f'F{f}  ·  {game.boss(f) or "?"}', p.muted, 13, True)
                if f == boss+1 and height-top > 76:
                    p.text(4, top+16, w-8, 21, 'Beyond', p.muted, 13, True)
                    p.text(4, top+39, w-8, 21, game.scene(f), MINT, 14, True)
        p.end()
        return scroll, limit

    def room(self, f, y):
        p, s, w, rh, t = self.p, self.s, self.w, self.rh, self.t
        active = s['floor']==f
        lit = s['phase']=='room' or (self.moving and self.distance >= .55)
        img = scenery.dungeon(f, s['seed'], (not lit if f==0 else not active), t)
        if active:
            c = QPainter(img)
            beat = (s['duration_ms']-s['remaining_ms'])//1000
            battle = s['phase']=='room'
            c.drawImage(47, 27, sprites.enemy(f, t if battle else 0))
            if battle or (lit and not self.still):
                for i, key in enumerate(self.keys):
                    x = 25 + i*15 - (len(self.keys)-1)*7
                    attack = battle and not self.still and (beat+i)%3 == 1
                    if not battle:
                        x -= round((1-self.distance)*36)
                    self.actor(c, key, x+(4 if attack else 0),
                               ('fight' if attack else 'idle') if battle else 'walk', y,
                               s['phase']=='home')
            else:
                c.drawImage(14, 48, sprites.icon('lantern'))
            c.end()
        p.image(0, y, w, rh, img)
        if f and not active:
            p.fill(0, y, w, rh, '#32101826')
        label = ('F'+str(f)) if f else 'Gate'
        n = min(w-10, metrics(13, True).horizontalAdvance(label)+16)
        p.frame(5, y+5, n, 21, '#e0101421', MINT if active else p.edge)
        p.text(6, y+5, n-2, 20, label, MINT if active else IVORY, 13, True)
        if active:
            for a in (0, w-2):
                p.fill(a, y, 2, rh, '#458b87')
            for b in (y, y+rh-2):
                p.fill(0, b, w, 2, MINT)
            key = self.keys[0]
            name = s['heroes'][key]['name'] if s['phase']=='room' else 'Next'
            width = min(w-n-13, metrics(13, True).horizontalAdvance(name)+10)
            p.frame(w-5-width, y+5, width, 21, '#e0101421', p.edge)
            p.text(w-4-width, y+5, width-2, 20, name, IVORY, 13, True)
            p.hit(n+6, y+4, w-n-13, 22, ('hero', key))

    def tavern(self, height, scroll, tracking):
        p, s, w, rh, t = self.p, self.s, self.w, self.rh, self.t
        extra = height-4*rh
        garden = extra >= rh+120
        pad = max(0, min(46, (extra - (rh if garden else 0))//4))
        content = 4*(rh+pad)+(rh if garden else 0)
        limit = max(0, content-height)
        scroll = min(limit, 2*rh-40) if tracking else min(scroll, limit)
        p.begin(86, 86+height, scroll)
        prizes = [int(bool(s['trophies'].get(j))) for j in PRIZES]
        retired = {}
        for key in s['retired']:
            retired.setdefault(s['heroes'][key]['role'], key)
        workers = {retired.get(role) for role in ('scout', 'smith')}
        visitors = [key for key in s['retired'] if key not in workers]
        for i in range(4):
            y = i*(rh+pad)
            door = i==3 and self.moving and .22 <= self.distance < .56 and not self.still
            img = scenery.tavern(i, prizes, max(s['gear']), self.hour,
                                 (t%4+4*door) if i==3 else t)
            c = QPainter(img)
            if i == 0:
                if 'scout' in retired:
                    self.actor(c, retired['scout'], 32, 'rest', y)
            elif i == 1:
                if 'smith' in retired:
                    self.actor(c, retired['smith'], 25, 'work', y)
            elif i == 2:
                self.actor(c, 'bea', 50, 'work', y, True)
                if visitors:
                    j = 0 if self.still else (s['attempts']//2)%len(visitors)
                    guest = visitors[j]
                    self.actor(c, guest, 66, 'work' if guest=='steve' else 'idle', y, True)
                if s['phase']=='rest':
                    for j, key in enumerate(self.keys):
                        self.actor(c, key, 10+j*13, 'rest', y)
                for j, prize in enumerate(PRIZES):
                    if prizes[j]:
                        p.hit(round(w*(21+j*14)/80), y+round(w*.08), w//5, w//5, ('trophy', prize))
                if s['celebration_ms'] and not self.still:
                    for j in range(13):
                        c.fillRect(2+6*j, (t*7+j*13)%56, 2, 2, QColor((GOLD,MINT,PEACH)[j%3]))
            elif self.moving and self.distance < .55:
                for j, key in enumerate(self.keys):
                    x = 29+int(57*self.distance) if not self.still else 46
                    self.actor(c, key, x-j*12, 'idle' if self.still else 'walk', y, s['phase']=='home')
            c.end()
            p.image(0, y, w, rh, img)
            self.beam(i, y+rh, pad)
        y = 4*(rh+pad)
        if garden:
            p.image(0, y, w, rh, scenery.garden(self.hour, t))
            y += rh
        if height-y >= 70:
            p.text(3, y+8, w-6, 22, 'Trophy shelf', GOLD, 14, True)
            for j, prize in enumerate(PRIZES):
                x = (2*j+1)*w//6
                if prizes[j]:
                    p.icon(BADGES[prize], x-12, y+34, 24)
                else:
                    p.diamond(x, y+46, p.edge)
                p.hit(x-18, y+31, 36, 32, ('trophy', prize))
            y += 70
        if height-y > 45:
            p.button(7, y+3, w-14, 'Portrait wall', ('wall',), 'party')
            y += 45
            for key in ['bea']+s['retired']:
                if y+58 > height:
                    break
                p.image(9, y, 40, 52, portrait(s,key))
                p.text(52, y+13, w-60, 24, s['heroes'][key]['name'] if key!='bea' else 'Bea', IVORY, 14, True)
                p.hit(0, y, w, 52, ('hero', key))
                y += 58
        p.end()
        return scroll, limit

    def beam(self, i, y, pad):
        p, s, w = self.p, self.s, self.w
        p.fill(0, y, w, pad, '#331c22')
        if i in (1, 2):
            action = 'forge' if i==1 else 'hire'
            ready = affordable(s, action)
            pending = any(order['action']==action for order in s['pending'])
            label = 'Forge' if i==1 else 'Hire'
            if pending:
                label += ' · queued'
            height = 33 if pad>=28 else 27
            p.button(9, y+pad-height-2, w-18, label, (action,),
                     'anvil' if i==1 else 'party', ready, height)
        else:
            if i==0:
                label = f'Bunks · {len(self.keys)}/{balance.PARTY_SIZE}'
            else:
                label = {'out':'Leaving', 'room':'Party away', 'rest':'At the bar', 'home':'Coming home'}[s['phase']]
            a = y+pad-22
            p.fill(0, a, w, 22, '#e1382126')
            p.text(3, a, w-6, 21, label, p.muted, 13, True)
            p.hit(0, a, w, 22, ('party',))
