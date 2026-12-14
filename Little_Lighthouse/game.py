"""The fleet uses four berthing slots on one continuous clock (milliseconds)."""
from dataclasses import asdict, dataclass, field

CYCLE = 32000
# Name, grounds, trips required, first berth offset, base catch, hull paint
BOATS = (
    ('Poppy', 'Gull Bank', 0, 16000, 5, '#ef5140'),
    ('Fern', 'Kelp Forest', 3, 0, 7, '#24b990'),
    ('Sunny', 'Honey Shoal', 12, 24000, 9, '#ffae27'),
    ('Iris', 'Blue Trench', 40, 8000, 12, '#b486ec'),
)
# Fish sold, new landmark, population
TOWN = (
    (0, "Keeper’s cottage", 3), (10, 'Fish market', 6), (40, 'Bakery', 11),
    (120, 'Boathouse', 17), (260, 'Cliffside inn', 26), (600, 'Windmill', 38),
    (1400, 'Clock tower', 52), (3000, 'Observatory', 70), (6500, 'Lantern walk', 90),
    (15000, 'Festival square', 120),
)
# First trip, species, extra coins per fish, color
FISH = (
    (1,'Sprat',0,'#93d7e6'), (2,'Mackerel',1,'#42bbce'), (3,'Red mullet',2,'#ff825c'),
    (5,'Butterfish',2,'#ffcd56'), (10,'Sea bass',3,'#aaddac'), (18,'Bluefin',4,'#789cff'),
    (32,'Clownfish',5,'#ff8533'), (55,'Parrotfish',6,'#23dca7'), (90,'Sun bream',7,'#ffb848'),
    (160,'Koi',9,'#f05239'), (300,'Moon wrasse',11,'#a998ff'), (600,'Lionfish',13,'#e45261'),
    (1200,'Star tang',16,'#f895ce'), (2400,'Glassfin',19,'#adfbff'), (5000,'Golden ray',25,'#ffe054'),
)
UPGRADES = ('Wide nets', 'Fish stalls', 'Beacon lens')
MAX_LEVEL = 15


@dataclass
class Game:
    time: int = 0
    coins: int = 0
    sold: int = 0
    trips: int = 0
    levels: list = field(default_factory=lambda: [0,0,0])
    catches: list = field(default_factory=lambda: [0]*len(FISH))
    log: list = field(default_factory=lambda: [[0, 'Poppy is fishing off Gull Bank. Boats land and sell their catch automatically.']])
    last_sale: int = 0
    last_time: int = -100000
    last_fish: int = 0
    last_boat: int = 0
    last_whale: int = -100000

    @property
    def fleet(self):
        return sum(self.trips >= row[2] for row in BOATS)

    @property
    def found(self):
        return sum(n > 0 for n in self.catches)

    @property
    def stage(self):
        return sum(self.sold >= row[0] for row in TOWN) - 1

    @property
    def population(self):
        return TOWN[self.stage][2] + max(0, self.sold-TOWN[-1][0])//500

    @property
    def price(self):
        return 4 + self.levels[1] + self.stage

    @property
    def bonus(self):
        return 2 + self.levels[2]

    @property
    def whale(self):
        return (self.trips+1) % 24 == 4

    def load(self, i):
        return BOATS[i][4]+2*self.levels[0]

    def phase(self, i):
        return (self.time - BOATS[i][3]) % CYCLE

    def next_sale(self):
        return min((CYCLE-self.phase(i), i) for i in range(self.fleet))

    def cost(self, i):
        level = self.levels[i]
        if level < MAX_LEVEL:
            return (20,30,45)[i] * 2**level

    def buy(self, i):
        cost = self.cost(i)
        if cost is None or self.coins < cost:
            return False
        self.coins -= cost
        self.levels[i] += 1
        self.note(f'{UPGRADES[i]} reached level {self.levels[i]}.')
        return True

    def note(self, message):
        self.log.insert(0, [self.time,message])
        del self.log[32:]

    def land(self, i):
        trip = self.trips+1
        stage, fleet = self.stage, self.fleet
        latest = sum(trip >= f[0] for f in FISH)-1
        # A new species is guaranteed on its discovery trip. Later catches
        # sample all open waters deterministically, even after a long absence.
        species = latest if trip == FISH[latest][0] else (trip*7919 ^ (trip>>2)) % (latest+1)
        amount = self.load(i)
        pay = amount * (self.price+FISH[species][2])
        if self.whale:
            pay *= self.bonus
            self.last_whale = self.time
            self.note(f'A white whale led {BOATS[i][0]} home. {self.bonus}× pay!')
        self.last_fish, self.last_boat = species, i
        self.last_sale, self.last_time = pay, self.time
        self.sold += amount
        self.coins += pay
        self.trips = trip
        if not self.catches[species]:
            self.note(f'First {FISH[species][1]}! Found by {BOATS[i][0]}.')
        self.catches[species] += amount
        for level in range(stage+1,self.stage+1):
            self.note(f'{TOWN[level][1]} opened in Port Luma. Fish now sell for 1 more coin.')
        if fleet < self.fleet:
            self.note(f'{BOATS[fleet][0]} joined the fleet at {BOATS[fleet][1]}.')

    def advance(self, ms):
        if ms < 0:
            raise ValueError('Time cannot run backwards')
        end = self.time+ms
        while self.time < end:
            delay, boat = self.next_sale()
            if self.time+delay > end:
                self.time = end
                break
            self.time += delay
            self.land(boat)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        game = cls(**data)
        counts = [game.time,game.coins,game.sold,game.trips,game.last_sale,game.last_fish,game.last_boat,*game.catches]
        if (len(game.catches) != len(FISH) or len(game.levels) != 3
                or any(type(x) is not int or x < 0 for x in counts)
                or any(type(x) is not int or not 0 <= x <= MAX_LEVEL for x in game.levels)
                or sum(game.catches) != game.sold
                or game.last_boat not in range(game.fleet) or game.last_fish not in range(len(FISH))
                or any(type(v) is not int or v>game.time for v in (game.last_time,game.last_whale))
                or any(type(t) is not int or not isinstance(msg,str) for t,msg in game.log)):
            raise ValueError('Invalid game data')
        return game
