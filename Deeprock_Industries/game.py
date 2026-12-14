"""Deeprock's shared simulation. All production uses integer hundredths.

Shipments set a 20-second rhythm. Advance only as far as the next delivery,
departure, new gallery or completed floor so offline and live play agree.
"""
from dataclasses import dataclass, field

SEAMS = ('Copper', 'Iron', 'Amethyst', 'Gold', 'Magma', 'Cobalt',
         'Emerald', 'Obsidian', 'Diamond')
UPGRADES = (
    ('Drill rigs', '+20% base ore and drilling', 84),
    ('Truck bed', '+6 ore per trip', 120),
    ('Smelters', '+20% base processing', 96),
    ('Cranes', '+25% base building speed', 160),
    ('Exports', '+25% base sale value', 225),
)
FOCI = (('Extract', 'Drill', 'Haul'), ('Smelt', 'Build', 'Trade'))
JOBS = {'Extract': 'Mining ore', 'Drill': 'Boring shafts', 'Haul': 'Loading carts',
        'Smelt': 'Pouring bars', 'Build': 'Raising beams', 'Trade': 'Filling orders'}
# Friends work on opposite sides. Their preferred duties need not match.
CREW = (
    ('Bram', 'Rockhound', 'Extract', 'Still carries the first stone Ada polished.'),
    ('Ada', 'Firebrand', 'Smelt', 'Can tell the heat of a forge by its hum.'),
    ('Kit', 'Pioneer', 'Drill', 'Drew a map to the center of the earth at age six.'),
    ('Juno', 'Architect', 'Build', 'Wants to build a ballroom above the clouds.'),
    ('Moss', 'Strongarm', 'Haul', 'Once pushed a loaded truck up the pass.'),
    ('Bea', 'Silver tongue', 'Trade', 'Traded a paper clip for a bicycle in a week.'),
    ('Rye', 'Rockhound', 'Extract', 'Keeps a secret garden of glowing mushrooms.'),
    ('Otto', 'Architect', 'Build', 'Makes tiny bridges out of bent nails.'),
    ('Fern', 'Pioneer', 'Drill', 'Can find the way home by following echoes.'),
    ('Remy', 'Firebrand', 'Smelt', 'Bakes bread on the smelter roof.'),
    ('Luca', 'Strongarm', 'Haul', 'Dreams of racing trucks on the moon.'),
    ('Nell', 'Silver tongue', 'Trade', 'Writes a poem on every invoice.'),
    ('Tess', 'Rockhound', 'Extract', 'Knows every fossil in the town museum.'),
    ('Ash', 'Firebrand', 'Smelt', 'Makes glass marbles from old bottles.'),
    ('Oren', 'Pioneer', 'Drill', 'Collects recordings of underground rivers.'),
    ('Pip', 'Architect', 'Build', 'Designed a rooftop nest for passing geese.'),
    ('Lin', 'Strongarm', 'Haul', 'Teaches the crew to dance on weekends.'),
    ('Vale', 'Firebrand', 'Smelt', 'Cast a bell for the village clock tower.'),
    ('Gus', 'Rockhound', 'Extract', 'Names each new crystal after a song.'),
    ('Wren', 'Silver tongue', 'Trade', 'Once sold a telescope to an astronaut.'),
)
HIRING_FLOORS = (6, 9, 14, 22, 35, 60)
STORIES = (
    'Sent {} a tiny brass badger.', 'Shared a thermos of cocoa with {}.',
    'Beat {} at checkers.', 'Planted a rooftop garden with {}.',
    'Built a clockwork bird for {}.', 'Taught {} a new sea shanty.',
    'Traded lunch boxes with {}.', 'Made a lucky charm for {}.',
    'Stargazed on the roof with {}.', 'Started a fossil club with {}.',
    'Left {} a scavenger hunt.', 'Baked a cherry pie for {}.',
)


@dataclass
class Upgrade:
    name: str
    description: str
    base: int
    level: int = 1

    @property
    def cost(self):
        return self.base * 2 ** (self.level - 1)


@dataclass
class Worker:
    index: int
    joined: int
    focus: str
    mood: int
    training: int = 0
    level: int = 1
    history: list = field(default_factory=list)

    @property
    def name(self):
        return CREW[self.index][0]

    @property
    def trait(self):
        return CREW[self.index][1]

    @property
    def biography(self):
        return CREW[self.index][3]

    @property
    def friend(self):
        return CREW[self.index ^ 1][0]

    @property
    def xp(self):
        return self.training / (3 + 3*self.level)

    def remember(self, message):
        self.history.insert(0, message)
        del self.history[8:]


class Game:
    def __init__(self):
        self.time = self.cash = self.earned = self.shipments = self.launches = 0
        self.ore = self.stock = self.mined = self.sold = 0
        self.cargo = 24
        self.galleries, self.floors = 4, 5
        self.drilling = self.construction = 0
        self.mining = self.processing = 0
        self.upgrades = [Upgrade(*u) for u in UPGRADES]
        self.log, self.workers = [], []
        for _ in range(4):
            self._hire()
        self._rates()
        self.note('First truck on the road. The crew works around the clock.')

    @property
    def gallery_cost(self):
        return (32 + (self.galleries - 4) * 6) * 100

    @property
    def floor_cost(self):
        return (44 + (self.floors - 5) * 9) * 100

    @property
    def depth(self):
        return 10 * (self.galleries + self.drilling / self.gallery_cost)

    @property
    def build(self):
        return self.construction / self.floor_cost

    @property
    def seam(self):
        return SEAMS[(self.galleries - 1) % len(SEAMS)]

    @property
    def next_seam(self):
        return SEAMS[self.galleries % len(SEAMS)], (self.galleries + 1) * 10

    @property
    def mine_rate(self):
        return self._mine / 100

    @property
    def factory_rate(self):
        return self._smelt / 100

    @property
    def price(self):
        # New galleries improve the grade even when a mineral reappears.
        return ((6 + self.galleries // 2) * self._trade + 50) // 100

    def note(self, message):
        self.log.insert(0, (self.time, message))
        del self.log[80:]

    def _hire(self):
        for _ in range(2):
            i = len(self.workers)
            w = Worker(i, self.time, CREW[i][2], 80 + i*7 % 19)
            w.remember(f'Joined {w.friend} on floor {self.floors}.')
            self.workers.append(w)
        if self.time:
            self.note(f'{w.friend} and {w.name} joined the crew!')

    def buy(self, index):
        if not 0 <= index < len(self.upgrades):
            return False
        u = self.upgrades[index]
        if self.cash < u.cost:
            return False
        self.cash -= u.cost
        u.level += 1
        self._rates()
        self.note(f'{u.name} upgraded to level {u.level}.')
        return True

    def focuses(self, index):
        return FOCI[index % 2]

    def set_focus(self, index, focus):
        if not 0 <= index < len(self.workers) or focus not in self.focuses(index):
            return False
        w = self.workers[index]
        if w.focus == focus:
            return False
        w.focus = focus
        w.remember(f'Switched to {focus}.')
        self._rates()
        return True

    def resting(self, index):
        return (self.time // 20 + index*5 + 2) % 13 == 0

    def task(self, index):
        return 'On break' if self.resting(index) else JOBS[self.workers[index].focus]

    def _match(self, index):
        slot = self.focuses(index).index(self.workers[index].focus)
        return self.focuses(index ^ 1)[slot]

    def perk(self, index):
        w = self.workers[index]
        return f'+50% on {CREW[index][2]}. +30% if {w.friend} picks {self._match(index)}.'

    def _power(self, w):
        if self.resting(w.index):
            return 0
        bonus = 50 if w.focus == CREW[w.index][2] else 0
        if self.workers[w.index ^ 1].focus == self._match(w.index):
            bonus += 30
        power = (8 + w.level) * (50 + w.mood) * (100 + bonus) // 14000
        return power // 3 if w.focus == 'Haul' else power

    def effect(self, index):
        w = self.workers[index]
        if self.resting(index):
            return 'Recharging'
        suffix = {'Extract': '% ore', 'Drill': '% drilling', 'Haul': ' ore/trip',
                  'Smelt': '% processing', 'Build': '% building', 'Trade': '% price'}
        return f'+{self._power(w)}{suffix[w.focus]}'

    def _rates(self):
        power = dict.fromkeys(JOBS, 0)
        for w in self.workers:
            power[w.focus] += self._power(w)
        rigs, truck, smelters, cranes, exports = (u.level - 1 for u in self.upgrades)
        self._mine = 100 + 20 * rigs + power['Extract']
        self._drill = 100 + 20 * rigs + power['Drill']
        self.capacity = 24 + 6 * truck + power['Haul']
        self._smelt = 100 + 20 * smelters + power['Smelt']
        self._build = 100 + 25 * cranes + power['Build']
        self._trade = 100 + 25 * exports + power['Trade']

    def _shift(self):
        for w in self.workers:
            if self.resting(w.index):
                w.mood = min(100, w.mood + 10)
                continue
            w.mood = max(15, w.mood - 1)
            w.training += 1
            if w.training == 3 + 3*w.level:
                w.training = 0
                w.level += 1
                w.remember(f'Reached level {w.level} on {w.focus}.')
        if self.time % 100 == 0:
            event = self.time // 100
            i = (event * 7) % len(self.workers)
            w, buddy = self.workers[i], self.workers[i ^ 1]
            story = STORIES[(event + event // len(self.workers)) % len(STORIES)]
            text = story.format(buddy.name)
            w.remember(text)
            buddy.remember(f'{w.name} {story.format("me").lower()}')
            self.note(f'{w.name} {text[0].lower()}{text[1:]}')
            w.mood, buddy.mood = min(100, w.mood + 15), min(100, buddy.mood + 15)

    def _special(self):
        w = self.workers[(self.time // 300 * 3) % len(self.workers)]
        if self.floors >= 20:
            self.launches += 1
            bonus = 5 * self.capacity * self.price
            w.remember(f'Led launch #{self.launches}.')
            self.note(f'{w.name} launched rocket #{self.launches}! +${bonus:,}.')
        else:
            bonus = 2 * self.capacity * self.price
            w.remember('Found a rare crystal.')
            self.note(f'{w.name} found a rare crystal! +${bonus:,}.')
        self.cash += bonus
        self.earned += bonus

    def advance(self, seconds):
        if type(seconds) is not int or seconds < 0:
            raise ValueError('Expected whole nonnegative seconds')
        end = self.time + seconds
        while self.time < end:
            # Stop exactly when new bonuses or crew can change production.
            gallery = self.gallery_cost - self.drilling
            needed = (self.floor_cost - self.construction + self._build - 1) // self._build
            dt = min(end - self.time, 10 - self.time % 10,
                     (gallery + self._drill - 1) // self._drill)
            if not self.sold and self.stock:
                dt = 1  # Record the first sale at its actual time.
            if needed <= self.stock:
                dt = min(dt, (100*needed - self.processing + self._smelt - 1) // self._smelt)
            self.time += dt
            ore, self.mining = divmod(self.mining + dt*self._mine, 100)
            self.ore += ore
            self.mined += ore
            self.drilling += dt*self._drill
            bars, self.processing = divmod(self.processing + dt*self._smelt, 100)
            if bars >= self.stock:
                bars, self.processing = self.stock, 0
            self.stock -= bars
            self.sold += bars
            self.construction += bars*self._build
            sale = bars*self.price
            self.cash += sale
            self.earned += sale
            if bars and self.sold == bars:
                self.note('First bars sold. Reinvest profits in upgrades.')

            while self.drilling >= self.gallery_cost:
                self.drilling -= self.gallery_cost
                self.galleries += 1
                self.note(f'{self.seam} at {self.galleries*10:,} m.')
            while self.construction >= self.floor_cost:
                self.construction -= self.floor_cost
                self.floors += 1
                if self.floors == 20:
                    self.note('Launch pad ready. Rockets depart every five minutes.')
                else:
                    self.note(f'Floor {self.floors:,} opened.')
                if self.floors in HIRING_FLOORS:
                    self._hire()
                    self._rates()

            if self.time % 20 == 10:
                self.stock += self.cargo
                self.shipments += 1
                if self.shipments == 1 or self.shipments % 50 == 0:
                    self.note(f'Truck #{self.shipments:,} delivered {self.cargo:,} ore.')
                self.cargo = 0
            elif self.time % 20 == 0:
                self._shift()
                self._rates()
                self.cargo = min(self.capacity, self.ore)
                self.ore -= self.cargo
                if self.time % 300 == 60:
                    self._special()

    # Derived values (rates, prices, descriptions) never enter a checkpoint.
    _COUNTERS = ('time', 'cash', 'earned', 'shipments', 'launches', 'ore', 'stock',
                 'mined', 'sold', 'cargo', 'galleries', 'floors', 'drilling',
                 'construction', 'mining', 'processing')

    def to_dict(self):
        return {
            'version': 1, **{k: getattr(self, k) for k in self._COUNTERS},
            'levels': [u.level for u in self.upgrades],
            'workers': [dict(vars(w), history=w.history.copy()) for w in self.workers],
            'log': [list(entry) for entry in self.log],
        }

    @classmethod
    def from_dict(cls, data):
        def valid(condition):
            if not condition:
                raise ValueError('Invalid Deep Rock game state')

        def number(v):
            return type(v) is int and 0 <= v < 2**128

        def message(v):
            return isinstance(v, str) and 0 < len(v) <= 512

        valid(isinstance(data, dict) and number(data.get('version')) and data['version'] == 1)
        g = cls()
        for k in cls._COUNTERS:
            valid(number(data.get(k)))
            setattr(g, k, data[k])
        valid(g.galleries >= 4 and g.drilling < g.gallery_cost and
              g.floors >= 5 and g.construction < g.floor_cost and
              g.mining < 100 and g.processing < 100 and
              g.shipments == (g.time + 10) // 20 and
              g.launches <= (g.time + 240) // 300 and
              (g.cargo > 0) == (g.time % 20 < 10) and
              24 + g.mined == g.ore + g.cargo + g.stock + g.sold)

        levels = data.get('levels')
        valid(isinstance(levels, list) and len(levels) == len(UPGRADES))
        for u, level in zip(g.upgrades, levels):
            valid(number(level) and 1 <= level <= 128)
            u.level = level
        valid(g.cash + sum(u.cost - u.base for u in g.upgrades) == g.earned)

        workers = data.get('workers')
        count = 8 + 2*sum(g.floors >= threshold for threshold in HIRING_FLOORS)
        valid(isinstance(workers, list) and len(workers) == count)
        g.workers = []
        for i, row in enumerate(workers):
            valid(isinstance(row, dict) and row.keys() == Worker.__dataclass_fields__.keys())
            w = Worker(**row)
            valid(all(number(x) for x in (w.index, w.mood, w.joined, w.training, w.level)))
            valid(w.index == i and w.focus in g.focuses(i) and w.mood <= 100 and
                  w.joined <= g.time and w.level >= 1 and w.training < 3 + 3*w.level and
                  isinstance(w.history, list) and len(w.history) <= 8 and
                  all(message(m) for m in w.history))
            w.history = w.history.copy()
            g.workers.append(w)
        entries = data.get('log')
        valid(isinstance(entries, list) and len(entries) <= 80)
        g.log = []
        for entry in entries:
            valid(isinstance(entry, list) and len(entry) == 2)
            t, m = entry
            valid(number(t) and t <= g.time and message(m))
            g.log.append((t, m))
        g._rates()
        return g
