"""Scrolling detail pages. The game continues behind either page."""
import balance
import game
import sprites
from paint import IVORY, MINT, GOLD, PEACH

PRIZES = [row[2] for row in balance.SCENES]
BADGES = dict(zip(PRIZES, ['crown', 'inkwell', 'ladle']))
BEA = dict(name='Bea', portrait=-1, role='keeper', retired=True,
           personality='Retired adventurer. Always saves a chair for the last one home.',
           story=['Opened the Crooked Crown and gave Steve his first lantern.'])
TITLES = dict(party='Party', hero='Story', forge='Workshop', hire='Recruit',
              retire='Retirement', journal='Journal', menu='Menu', trophy='Trophy', wall='Portraits')


def portrait(s, key, pose='idle', frame=0):
    hero = s['heroes'].get(key, BEA)
    rank = 0 if hero['retired'] else s['gear'][hero['slot']]
    return sprites.hero(hero['portrait'], hero['role'], rank, pose, frame)


def pending_label(s, order):
    key = order['hero']
    name = s['heroes'][key]['name'] if key in s['heroes'] else key.capitalize()
    return {'forge': 'Coat for ', 'retire': 'Retire ', 'hire': 'Hire '}[order['action']] + name


class Pages:
    def __init__(self, p, s, desktop):
        self.p, self.s, self.d, self.w = p, s, desktop, p.w
        self.y = 8

    def title(self, label):
        self.y = self.p.paragraph(self.y, label, self.p.accent, 15, True, center=True) + 5

    def line(self, label, c=IVORY, bold=False):
        self.y = self.p.paragraph(self.y, label, c, 13, bold) + 6

    def button(self, label, action, icon=None, hot=False):
        self.p.button(6, self.y, self.w-12, label, action, icon, hot)
        self.y += 37

    def rule(self):
        self.p.fill(8, self.y+3, self.w-16, 1, self.p.edge)
        self.y += 12

    def hero_card(self, key):
        s, p, y, w = self.s, self.p, self.y, self.w
        h = s['heroes'].get(key, BEA)
        hover = p.hit(5, y, w-10, 56, ('hero', key))
        p.frame(5, y, w-10, 56, p.raised if hover else p.panel, p.accent if hover else p.edge)
        p.image(7, y+2, 40, 52, portrait(s, key))
        p.text(49, y+4, w-59, 21, h['name'], IVORY, 15, True, 'left')
        desc = 'Retired' if h['retired'] else f"Level {game.level(h)}"
        p.text(49, y+25, w-59, 21, desc, p.accent, 13, False, 'left')
        self.y += 62

    def party(self):
        s = self.s
        self.title(f'{game.power(s)} power')
        for k, n in game.breakdown(s).items():
            label = {'heroes':'Allies', 'gear':'Coats'}.get(k, k.title())
            self.p.text(10, self.y, self.w-20, 19, label, self.p.muted, 13, False, 'left')
            self.p.text(10, self.y, self.w-20, 19, n, IVORY, 13, True, 'right')
            self.y += 19
        self.rule()
        for key in game.active(s):
            self.hero_card(key)
        self.button('Workshop', ('forge',), 'anvil')
        self.button('Recruit', ('hire',), 'party')
        self.button('Portraits', ('wall',), 'star')
        self.rule()
        self.line(f"Training grows every {balance.ATTEMPTS_PER_TRAINING} attempts. Even a retreat earns XP.")
        self.line(f"Level {balance.RETIRE_LEVEL} heroes can retire from their story page if a teammate stays.")

    def wall(self):
        self.title('Tavern staff')
        for key in ['bea']+self.s['retired']:
            self.hero_card(key)
        self.rule()
        self.title('Trophies')
        for prize, icon in BADGES.items():
            self.button(f"× {self.s['trophies'].get(prize, 0)}", ('trophy', prize), icon)

    def hero(self, key):
        s, p = self.s, self.p
        h = s['heroes'].get(key, BEA)
        p.image((self.w-60)//2, self.y, 60, 78, portrait(s, key))
        self.y += 78
        self.title(h['name'])
        if key != 'bea':
            self.line(f"Lv {game.level(h)} {h['role']} · {h['xp']} XP", bold=True)
            self.line(f"Deepest floor · {h['deepest'] or '—'}")
            if not h['retired']:
                self.line(f"Coat rank {s['gear'][h['slot']]} / {balance.MAX_RANK}")
                self.button('Forge', ('forge', key), 'coat')
                self.button('Retire…', ('retire', key), 'mug')
        if h['retired']:
            self.line('Retired · ' + {'keeper':'Landlady', 'smith':'Workshop',
                                     'barbarian':'Bar', 'scout':'Bunks'}[h['role']], GOLD, True)
        self.rule()
        self.line(h['personality'], p.muted)
        for line in h['story']:
            self.line(line)
        for prize, count in h.get('trophies', {}).items():
            self.line(f'{prize} ×{count}', GOLD)

    def shop(self, action, key=None):
        s, p = self.s, self.p
        p.wallet(self.y, s['wallet'])
        self.y += 30
        if s['phase'] != 'rest':
            self.line('Pay now. Takes effect on return.', p.muted)
        if s['pending']:
            self.line('Pending', GOLD, True)
            for order in s['pending']:
                self.line(pending_label(s, order))
        self.rule()
        rows = [r for r in game.offers(s) if r['cmd']['action'] == action
                and (key is None or r['cmd']['hero'] == key)]
        if not rows:
            self.line('This hero has retired.')
        for row in rows:
            who = row['cmd']['hero']
            if who in s['heroes']:
                img = portrait(s, who)
            else:
                n = {'pip':1, 'jun':2}.get(who, s['successors']+3)
                img = sprites.hero(n, 'scout' if n % 2 else 'smith', 0, 'idle', 0)
            p.image((p.w-40)//2, self.y, 40, 52, img)
            self.y += 55
            self.title(row['label'])
            self.line(row['effect'])
            if row['gold']:
                self.line(f"{row['gold']} gold" + (f" · {row['ore']} ore" if row['ore'] else ''), GOLD, True)
            if action == 'retire':
                self.line('The coat stays on its peg. Job starts next trip.', p.muted)
            buy = None if row['error'] else ('buy', action, who, row['gold'], row['ore'])
            verb = {'retire':'Confirm', 'hire':'Hire', 'forge':'Forge'}[action]
            self.button(row['error'] or verb, buy, hot=bool(buy))
            self.rule()

    def trophy(self, prize):
        p, s = self.p, self.s
        p.icon(BADGES[prize], (p.w-48)//2, self.y+5, 48)
        self.y += 60
        self.title(prize)
        scene, boss, _ = balance.SCENES[PRIZES.index(prize)]
        self.line(f'{boss} · {scene}')
        self.line(f"Collected ×{s['trophies'].get(prize, 0)}", GOLD, True)
        if prize in s['pack']['trophies']:
            self.line('One in the pack.')
        for key, h in s['heroes'].items():
            if prize in h['trophies']:
                self.hero_card(key)

    def journal(self):
        p, s = self.p, self.s
        for entry in s['journal']:
            prize, who = entry['trophy'], entry['hero']
            y = self.y
            if entry['kind'] == 'celebration':
                for i, icon in enumerate(('star', 'mug', 'star')):
                    p.icon(icon, p.w//2-40+i*28, self.y, 24)
                self.y += 28
            self.line(entry['headline'], GOLD if prize else p.accent, True)
            self.line(entry['detail'])
            if prize or who:
                target = ('trophy', prize) if prize else ('hero', who)
                if p.hit(2, y, p.w-4, self.y-y, target):
                    p.fill(2, y, 3, self.y-y, p.accent)
            self.rule()

    def menu(self):
        d, prefs = self.d, self.s['preferences']
        width = prefs.get('width', 160)
        self.title(f'Width · {width} px')
        half = (self.w-16)//2
        for i, step in enumerate((-10, 10)):
            v = width+step
            self.p.button(6+i*(half+4), self.y, half, '−' if i == 0 else '+',
                          ('set', 'width', v) if 120 <= v <= 180 else None)
        self.y += 39
        self.button('Compact · 64', ('set', 'compact', True))
        reduced = prefs.get('reduced', False)
        self.button('Motion off' if reduced else 'Motion on', ('set', 'reduced', not reduced))
        self.rule()
        if d.layer:
            dock = prefs.get('dock', True)
            self.button('Dock' if dock else 'Overlay', ('set', 'dock', not dock))
            self.line('Reserves both edges.' if dock else 'Floats over work.', self.p.muted)
        else:
            self.line('Manual windows', GOLD, True)
            self.line('Move or resize with your desktop. Docking is off.', self.p.muted)
        self.title('Monitor')
        for screen in d.app.screens():
            self.button(screen.name() or 'Primary', ('set', 'monitor', screen.name()),
                        hot=screen == d.windows[0].screen())
        self.rule()
        self.line('Pass-through off. Tray recovery unverified.', self.p.muted)
        if d.can_hide:
            self.button('Hide both', ('hide',))
        else:
            self.line('Hide needs a system tray.', self.p.muted)
        self.button('Save & quit', ('quit',), 'door')

    def draw(self, page):
        name, *args = page
        if name in ('hire', 'forge', 'retire'):
            self.shop(name, *args)
        else:
            getattr(self, name)(*args)
        return self.y+6
