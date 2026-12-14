"""Editable rules for Dungeon & Tavern. Durations are in milliseconds."""

TRAVEL_MS = 4_000
ROOM_MS = 12_000
REST_MS = 16_000
CLEARS_PER_TRIP = 3
MAX_AWAY_MS = 8 * 60 * 60 * 1_000
AWAY_SUMMARY_MS = 60_000
JOURNAL_LIMIT = 100

BASE_POWER = 4
TRAINING_POWER = 2
ATTEMPTS_PER_TRAINING = 2
XP_PER_LEVEL = 2
ALLY_POWER = 1
POWER_PER_RANK = 1
BASE_DIFFICULTY = 2
EXTRA_DIFFICULTY_EVERY = 10
BOSS_DIFFICULTY = 2
BOSS_EVERY = 5
SCENES = (
    ("Mossy cellar", "Skeleton King", "Crooked crown"),
    ("Flooded archive", "Ink Eater", "Bottomless inkwell"),
    ("Ember kitchen", "The Last Cook", "Singing ladle"),
)
CELEBRATE_EVERY = 10
CELEBRATION_MS = 6_000
ROOM_GOLD = 4
BOSS_GOLD = 12
ROOM_ORE = 1

PARTY_SIZE = 3
# Gold, ore. First two ranks keep the opening curve. Later ranks are
# priced against repeated expeditions at 15 minutes, one hour and a workday.
COAT_COSTS = ((12, 3), (24, 6), (108, 21), (540, 99), (2160, 390))
MAX_RANK = len(COAT_COSTS)
HIRE_COST = {"pip": 20, "jun": 40, "successor": 40}
RETIRE_LEVEL = 10
SCOUT_MS = 4_000
SMITH_ORE = 1
BARTENDER_GOLD = 2
BUNK_KEEPER_MS = 2_000
FORGE_KEEPER_ORE = 1
