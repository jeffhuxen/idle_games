"""One event clock for the two halves of the bay. All times are milliseconds."""
from dataclasses import asdict, dataclass, field

TOWNS = ('Coral Bay', 'Pearl Key')
# Carrier, deliveries to open, initial trip seconds, cargo, depth, starts in east
ROUTES = (
    ('Sunbeam', 0, 12, 4, 78, False),
    ('Turtle', 5, 18, 8, 237, True),
    ('Manta', 32, 25, 15, 404, False),
)
# The index identifies both the journal portrait and the wild swimmer.
SPECIES = (
    (0, 'Clownfish'), (0, 'Blue tang'), (0, 'Sunfish'), (0, 'Moon jelly'),
    (0, 'Pufferfish'), (2, 'Cherry barb'), (5, 'Sea turtle'), (12, 'Butterflyfish'),
    (20, 'Octopus'), (32, 'Manta ray'), (60, 'Lionfish'), (120, 'Orca'),
    (300, 'Ghost jelly'), (800, 'Whale shark'), (2000, 'Golden koi'),
    (5000, 'Star whale'),
)
UPGRADES = ('Cargo nets', 'Fast currents', 'Fish market')
MAX_LEVEL = 20
LOAD = 2000
CHEST_DELAY = 300_000


@dataclass
class Route:
    trips: int = 0
    time: int = 0
    duration: int = 0
    last_pay: int = 0

    @property
    def progress(self):
        return max(0, self.time - LOAD) / (self.duration - LOAD)

    def eastbound(self, i):
        return (self.trips % 2 == 0) != ROUTES[i][5]

    def position(self, i, reduced=False):
        # Both windows clip this same world, including when a carrier straddles the seam.
        f = self.progress
        if reduced:
            f = int(f >= .5)
        return round(46 + 228 * (f if self.eastbound(i) else 1-f))


@dataclass
class Game:
    elapsed: int = 0
    coins: int = 0
    levels: list = field(default_factory=lambda: [1, 1, 1])
    routes: list = field(default_factory=lambda: [Route(duration=12000)])
    pearls: int = 0
    last_pearl: int = -1
    chests: list = field(default_factory=lambda: [0, 0])
    log: list = field(default_factory=lambda: [[0, 'Sunbeam is carrying goods between towns.']])

    @property
    def trips(self):
        return sum(r.trips for r in self.routes)

    @property
    def found(self):
        count = self.trips
        return sum(count >= target for target, _ in SPECIES)

    @property
    def stage(self):
        return sum(self.trips >= threshold for threshold in (5, 32, 120, 800, 5000))

    @property
    def price(self):
        return self.levels[2] + self.found

    def cargo(self, i):
        return ROUTES[i][3] * (3 + self.levels[0]) // 4

    def duration(self, i):
        return LOAD + (ROUTES[i][2]*1000-LOAD)*20//(19+self.levels[1])

    @property
    def rate(self):
        # Long-run rate, including the double payout every tenth trip.
        return round(sum(66000*self.cargo(i)*self.price/self.duration(i)
                         for i in range(len(self.routes))))

    def cost(self, i):
        lvl = self.levels[i]
        if lvl < MAX_LEVEL:
            return round((24, 36, 48)[i] * 1.68**(lvl-1))

    def buy(self, i):
        price = self.cost(i)
        if not price or self.coins < price:
            return False
        self.coins -= price
        self.levels[i] += 1
        self.note(f'{UPGRADES[i]} reached level {self.levels[i]}.')
        return True

    @property
    def pearl(self):
        # One clickable pearl per tide, alternating shores.
        tide, ms = divmod(self.elapsed, 45000)
        if ms < 23000 and tide != self.last_pearl:
            return tide

    def collect(self, tide):
        if tide is None or tide != self.pearl:
            return 0
        self.last_pearl = tide
        self.pearls += 1
        value = self.price * self.cargo(0)
        self.coins += value
        self.note(f'Found a pearl! +{value:,} coins.')
        return value

    def open_chest(self, west):
        side = int(not west)
        if self.elapsed < self.chests[side]:
            return 0
        self.chests[side] = self.elapsed + CHEST_DELAY
        value = self.price * self.cargo(0) * 3
        self.coins += value
        self.note(f'Treasure at {TOWNS[side]}! +{value:,} coins.')
        return value

    def note(self, msg):
        self.log.insert(0, [self.elapsed, msg])
        del self.log[40:]

    def deliver(self, i, route):
        name = ROUTES[i][0]
        town = TOWNS[int(route.eastbound(i))]
        count = self.trips + 1
        double = count % 10 == 0
        pay = self.cargo(i)*self.price*(2 if double else 1)
        self.coins += pay
        route.last_pay = pay
        route.trips += 1
        route.time = 0
        route.duration = self.duration(i)
        self.note(f'{name} to {town}. +{pay:,} coins' + (' (double!)' if double else '.'))
        n = len(self.routes)
        if n < len(ROUTES) and count == ROUTES[n][1]:
            self.routes.append(Route(duration=self.duration(n)))
            self.note(f'{ROUTES[n][0]} joined the fleet!')
        target, species = SPECIES[self.found-1]
        if count == target:
            self.note(f'Discovered {species}. +1 coin per good.')

    def advance(self, ms):
        while ms > 0:
            step = min(ms, min(r.duration-r.time for r in self.routes))
            ms -= step
            self.elapsed += step
            for r in self.routes:
                r.time += step
            # Simultaneous arrivals settle in route order, including while away.
            for i, r in enumerate(self.routes):
                if r.time == r.duration:
                    self.deliver(i, r)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        g = cls(**data)
        g.routes = [Route(**r) for r in g.routes]
        values = [g.elapsed, g.coins, g.pearls, g.last_pearl+1, *g.levels, *g.chests]
        if (any(type(x) is not int or x < 0 for x in values)
                or len(g.chests) != 2 or len(g.levels) != 3 or not all(1 <= l <= MAX_LEVEL for l in g.levels)
                or len(g.routes) != sum(g.trips >= r[1] for r in ROUTES)
                or not isinstance(g.log, list) or len(g.log) > 40
                or any(type(ms) is not int or not isinstance(msg,str) for ms,msg in g.log)):
            raise ValueError('Invalid bay')
        for i, r in enumerate(g.routes):
            if (any(type(v) is not int for v in (r.time,r.duration,r.trips,r.last_pay))
                    or r.trips < 0 or r.last_pay < 0 or not 0 <= r.time < r.duration
                    or not g.duration(i) <= r.duration <= ROUTES[i][2]*1000):
                raise ValueError('Invalid crossing')
        return g
