"""One freight timetable. All simulation times are integer milliseconds."""
from dataclasses import asdict, dataclass, field

PHASES = ('Loading', 'To port', 'Unloading', 'To mine')
UPGRADES = ('Mine tools', 'Rolling stock', 'Trade office')
RANKS = ((0, 'Local'), (5, 'Regional'), (25, 'Coastal'), (100, 'National'),
         (500, 'Overseas'), (2000, 'Global'), (10000, 'Legendary'))
LIMIT = 20
WEEK = 7 * 86400 * 1000


@dataclass
class Railway:
    phase: int = 0
    remaining: int = 5000
    duration: int = 5000
    stock: int = 10
    production: int = 0
    cargo: int = 0
    capacity: int = 12
    trips: int = 0
    exported: int = 0
    coins: int = 0
    last_sale: int = 0
    levels: list = field(default_factory=lambda: [1, 1, 1])
    elapsed: int = 0
    log: list = field(default_factory=list)

    @property
    def rank(self):
        return sum(self.trips >= threshold for threshold, _ in RANKS) - 1

    @property
    def price(self):
        return 3 + self.levels[2] + self.rank

    @property
    def rate(self):
        return 3 + self.levels[0]  # units per ten seconds

    @property
    def storage(self):
        return 6 * self.rate

    @property
    def max_load(self):
        return 9 + 3 * self.levels[1]

    @property
    def transit(self):
        return 8100 - 100 * self.levels[1]

    @property
    def progress(self):
        return 1 - self.remaining / self.duration

    @property
    def special(self):
        # A visiting gold ship pays double on every seventeenth delivery.
        return (self.trips + 1) % 17 == 0 and self.phase != 3

    def cost(self, i):
        level = self.levels[i]
        return (40, 60, 80)[i] * 2**(level-1) if level < LIMIT else None

    def note(self, message):
        self.log.insert(0, [self.elapsed, message])
        del self.log[60:]

    def buy(self, i):
        price = self.cost(i)
        if price is None or self.coins < price:
            return False
        self.coins -= price
        self.levels[i] += 1
        self.note(f'{UPGRADES[i]} reached level {self.levels[i]}.')
        return True

    def advance(self, ms):
        while ms > 0:
            step = min(ms, self.remaining)
            self.elapsed += step
            ms -= step
            units, self.production = divmod(self.production + step*self.rate, 10000)
            self.stock = min(self.storage, self.stock + units)
            self.remaining -= step
            if self.remaining:
                break
            if self.phase == 0:
                self.capacity = self.max_load
                self.cargo = min(self.stock, self.capacity)
                self.stock -= self.cargo
            elif self.phase == 2:
                rank = self.rank
                special = self.special
                earned = self.cargo * self.price * (2 if special else 1)
                self.exported += self.cargo
                self.last_sale = earned
                self.coins += earned
                self.trips += 1
                tag = 'Gold ship! Double pay. ' if special else ''
                self.note(f'{tag}Trip {self.trips:,} sold {self.cargo} ore for {earned:,} coins.')
                if rank != self.rank:
                    self.note(f'{RANKS[self.rank][1]} trade unlocked! +1 coin per ore.')
                self.cargo = 0
            self.phase = (self.phase + 1) % 4
            self.duration = self.remaining = self.transit if self.phase % 2 else 5000

    def as_dict(self):
        return asdict(self)

    def validate(self):
        if not all(type(v) is int and v >= 0 for k, v in vars(self).items()
                   if k not in ('levels', 'log')):
            raise ValueError('Invalid quantities')
        if not (len(self.levels) == 3 and all(type(v) is int and 1 <= v <= LIMIT for v in self.levels)
                and self.phase in range(4) and 0 < self.remaining <= self.duration <= 8000
                and self.stock <= self.storage and self.production < 10000
                and self.cargo <= self.capacity <= self.max_load and self.capacity >= 12
                and isinstance(self.log, list) and all(type(t) is int and isinstance(m, str)
                                                        for t, m in self.log)):
            raise ValueError('Invalid railway state')
