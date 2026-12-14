"""One deterministic simulation. State and commands are plain JSON data.

advance and apply_command mutate the supplied game in place. The caller advances
to the command time first, so transitions win ties. No system clock or UI here.
"""

from secrets import randbits

import balance as b


_FOUNDERS = {
    "steve": ("Steve", "barbarian", "Stubborn. Knits his own red scarves."),
    "pip": ("Pip", "scout", "Quick-footed. Counts stairs two at a time."),
    "jun": ("Jun", "smith", "Meticulous. Polishes even the bent nails."),
}
_NAMES = ("Moss", "Nell", "Fenn", "Kite", "Rye", "Ori", "Tess", "Ash", "Kit", "Wren")
_TRAITS = (
    "Collects keys to doors no one remembers.",
    "Draws maps in the foam of a drink.",
    "Hums when the lantern burns low.",
    "Can smell a storm from three floors down.",
    "Knows the name of every tavern cat.",
    "Always saves the last biscuit for Bea.",
    "Names the stars after old friends.",
)
_JOBS = {
    "barbarian": ("tend bar", f"+{b.BARTENDER_GOLD} gold per haul"),
    "scout": ("run the bunks", f"−{b.BUNK_KEEPER_MS // 1000}s rest"),
    "smith": ("work the forge", f"+{b.FORGE_KEEPER_ORE} ore per haul"),
}


def _region(f):
    return b.SCENES[(f - 1) // b.BOSS_EVERY % len(b.SCENES)]


def scene(f):
    return _region(f)[0]


def boss(f):
    return "" if f % b.BOSS_EVERY else _region(f)[1]


def trophy(f):
    return "" if f % b.BOSS_EVERY else _region(f)[2]


def difficulty(f):
    return (f + b.BASE_DIFFICULTY + f // b.EXTRA_DIFFICULTY_EVERY
            + (b.BOSS_DIFFICULTY if boss(f) else 0))


def level(hero):
    return 1 + hero["xp"] // b.XP_PER_LEVEL


def active(s):
    return [key for key in s["slots"] if key]


def _ranks(s, roster):
    return [s["gear"][s["heroes"][key]["slot"]] for key in roster]


def breakdown(s):
    if s["phase"] == "rest":
        ranks = _ranks(s, active(s))
    else:
        ranks = s["trip"]["gear"]
    return {
        "base": b.BASE_POWER,
        "training": b.TRAINING_POWER * (s["attempts"] // b.ATTEMPTS_PER_TRAINING),
        "heroes": b.ALLY_POWER * (len(ranks) - 1),
        "gear": b.POWER_PER_RANK * sum(ranks),
    }


def power(s):
    return sum(breakdown(s).values())


def _money():
    return {"gold": 0, "ore": 0}


def _log(s, kind, headline, detail, hero="", trophy=""):
    s["journal"].insert(0, dict(kind=kind, headline=headline, detail=detail,
                                hero=hero, trophy=trophy))
    del s["journal"][b.JOURNAL_LIMIT:]


def _recruit(s, key):
    if key in _FOUNDERS:
        name, role, personality = _FOUNDERS[key]
        portrait = list(_FOUNDERS).index(key)
    else:
        n = s["successors"]
        key = f"heir{n + 1}"
        name = _NAMES[(s["seed"] + n) % len(_NAMES)]
        if n >= len(_NAMES):
            name += f" {1 + n // len(_NAMES)}"
        role = ("scout", "smith")[n % 2]
        personality = _TRAITS[(s["seed"] + n) % len(_TRAITS)]
        portrait = len(_FOUNDERS) + n
        s["successors"] += 1

    slot = s["slots"].index(None)
    rank = s["gear"][slot]
    line = f"Joined as a {role} before F{s['floor']}."
    if rank:
        line += f" Inherited a rank {rank} coat."
    s["slots"][slot] = key
    s["heroes"][key] = dict(
        id=key, name=name, role=role, personality=personality, portrait=portrait,
        slot=slot, xp=0, deepest=0, trophies={}, story=[line], retired=False,
        first_retreat=0, first_victory=0,
    )
    if key == "steve":
        _log(s, "start", "Steve sets out", "Bea lights the first lantern.", key)
    else:
        _log(s, "career", f"{name} joined", line, key)


def new_game(seed=None):
    s = dict(
        seed=randbits(31) if seed is None else seed, floor=1, attempts=0, tries=0,
        wallet=_money(), slots=[None] * b.PARTY_SIZE, gear=[0] * b.PARTY_SIZE,
        heroes={}, retired=[], successors=0, pending=[], trophies={}, journal=[],
        celebration_ms=0, preferences={},
    )
    _recruit(s, "steve")
    _depart(s)
    return s


def _phase(s, phase, duration):
    s.update(phase=phase, remaining_ms=duration, duration_ms=duration)


def _roles(s, ids):
    return {s["heroes"][key]["role"] for key in ids}


def _depart(s):
    roster = active(s)
    s["trip"] = dict(roster=roster, gear=_ranks(s, roster), clears=0, retreat=False,
                     jobs=sorted(_roles(s, s["retired"])), note="")
    s["pack"] = dict(**_money(), trophies=[])
    _phase(s, "out", b.TRAVEL_MS)


def _count(counts, key):
    counts[key] = counts.get(key, 0) + 1
    return counts[key]


def _boss_note(name, f, tries):
    attempt = {1: "First try", 2: "Second try", 3: "Third try"}.get(tries, f"Try {tries}")
    moment = {
        "Skeleton King": f"{name} brought me a crown. It leaks.",
        "Ink Eater": f"{name} got the inkwell. Every page is blank.",
        "The Last Cook": f"{name} found a ladle. It sings for its supper.",
    }
    line = moment.get(boss(f), f"{name} beat {boss(f)}.")
    return f"{attempt}. {line}"


def _resolve(s):
    t, pack, f = s["trip"], s["pack"], s["floor"]
    lead = t["roster"][0]
    name = s["heroes"][lead]["name"]
    strength, target = power(s), difficulty(f)
    won = strength >= target
    s["attempts"] += 1
    s["tries"] += 1
    for key in t["roster"]:
        hero = s["heroes"][key]
        hero["xp"] += 1
        hero["deepest"] = f
        if not won and not hero["first_retreat"]:
            hero["first_retreat"] = f
            hero["story"].append(f"First retreat at F{f} ({strength} vs {target}).")
        if won and boss(f):
            _count(hero["trophies"], trophy(f))
            if not hero["first_victory"]:
                hero["first_victory"] = f
                hero["story"].append(f"Beat {boss(f)} on F{f} and won the {trophy(f).lower()}.")

    if won:
        gold = b.BOSS_GOLD if boss(f) else b.ROOM_GOLD
        pack["gold"] += gold
        pack["ore"] += b.ROOM_ORE
        t["clears"] += 1
        if boss(f):
            pack["trophies"].append(trophy(f))
            t["note"] = _boss_note(name, f, s["tries"])
            _log(s, "boss", f"{boss(f)} fell", t["note"], lead, trophy(f))
        else:
            _log(s, "clear", f"{name} cleared F{f}", f"+{gold} gold · +{b.ROOM_ORE} ore", lead)
        s["floor"] += 1
        s["tries"] = 0
    else:
        t["retreat"] = True
        if boss(f) == "Skeleton King" and s["tries"] == 1:
            t["note"] = f"{name} says the King has an unfair number of elbows."
        elif boss(f) == "Skeleton King":
            t["note"] = f"{name} counted the elbows. Lost count at six."
        else:
            t["note"] = f"{name} will try F{f} again."
        _log(s, "retreat", f"Retreat · F{f}", f"{t['note']} {strength} vs {target}. +1 XP.", lead)

    if not won or t["clears"] >= b.CLEARS_PER_TRIP:
        _phase(s, "home", b.TRAVEL_MS)
    else:
        _phase(s, "room", b.ROOM_MS)


def _rest_time(s):
    ms = b.REST_MS
    if "scout" in _roles(s, active(s)):
        ms -= b.SCOUT_MS
    if "scout" in s["trip"]["jobs"]:
        ms -= b.BUNK_KEEPER_MS
    return ms


def _arrive(s):
    t, pack = s["trip"], s["pack"]
    lead = t["roster"][0]
    name = s["heroes"][lead]["name"]
    if t["clears"]:
        if "smith" in _roles(s, t["roster"]):
            pack["ore"] += b.SMITH_ORE
        if "smith" in t["jobs"]:
            pack["ore"] += b.FORGE_KEEPER_ORE
        if "barbarian" in t["jobs"]:
            pack["gold"] += b.BARTENDER_GOLD
    for item in s["wallet"]:
        s["wallet"][item] += pack[item]
    summary = f"{t['clears']} cleared · +{pack['gold']} gold · +{pack['ore']} ore"
    prize = ""
    for prize in pack["trophies"]:
        number = _count(s["trophies"], prize)
        summary += f" · {prize} ×{number}"
        wins = sum(s["trophies"].values())
        if wins % b.CELEBRATE_EVERY == 0:
            s["celebration_ms"] = b.CELEBRATION_MS
            _log(s, "celebration", f"{wins} bosses down!",
                 f"Bea rings the dinner bell. A toast to {name}!", lead, prize)
    s["pack"] = dict(**_money(), trophies=[])
    for order in s["pending"]:
        _fulfil(s, order)
    s["pending"].clear()
    _log(s, "return", t["note"] or f"{name} came home", summary, lead, prize)
    _phase(s, "rest", _rest_time(s))


def advance(s, elapsed_ms):
    """Consume elapsed time, returning whether a phase transition occurred."""
    changed = False
    while elapsed_ms > 0:
        step = min(elapsed_ms, s["remaining_ms"])
        s["remaining_ms"] -= step
        elapsed_ms -= step
        s["celebration_ms"] = max(0, s["celebration_ms"] - step)
        if not s["remaining_ms"]:
            changed = True
            phase = s["phase"]
            if phase == "out":
                _phase(s, "room", b.ROOM_MS)
            elif phase == "room":
                _resolve(s)
            elif phase == "home":
                _arrive(s)
            elif phase == "rest":
                _depart(s)
            else:
                raise ValueError(f"Unknown phase {phase!r}")
    return changed


def advance_away(s, elapsed_ms):
    """Apply an absence once. A caller persists its new UTC checkpoint."""
    if elapsed_ms < b.AWAY_SUMMARY_MS:
        return advance(s, elapsed_ms)
    old_floor, old_wallet = s["floor"], s["wallet"].copy()
    duration = min(elapsed_ms, b.MAX_AWAY_MS)
    changed = advance(s, duration)
    s["celebration_ms"] = 0
    f = s["floor"]
    gold = s["wallet"]["gold"] - old_wallet["gold"]
    ore = s["wallet"]["ore"] - old_wallet["ore"]
    wins = (f - 1) // b.BOSS_EVERY - (old_floor - 1) // b.BOSS_EVERY
    last = (f - 1) // b.BOSS_EVERY * b.BOSS_EVERY
    lead = active(s)[0]
    name = s["heroes"][lead]["name"]
    location = {"rest": "at the bar", "out": f"heading to F{f}", "room": f"on F{f}",
                "home": "heading home"}[s["phase"]]
    detail = f"Banked {gold} gold · {ore} ore. "
    if wins == 1:
        detail += f"Defeated {boss(last)}. "
    elif wins:
        detail += f"{wins} boss wins, last {boss(last)}. "
    detail += f"{name} is {location}."
    minutes = duration // 60_000
    hours, minutes = divmod(minutes, 60)
    time = f"{hours}h" if hours else ""
    if minutes:
        time = f"{time} {minutes}m".strip()
    prefix = "Capped at" if elapsed_ms > duration else "Away"
    _log(s, "away", f"{prefix} {time} · {f - old_floor} cleared", detail,
         lead, trophy(last) if wins else "")
    return changed


def offers(s):
    """Price, describe and validate actions from the same snapshot as the UI."""
    rows = []
    roster = active(s)
    pending = {order["hero"]: order["action"] for order in s["pending"]}
    retiring = [key for key in pending if pending[key] == "retire"]
    # Orders are fulfilled in this order. Preview the actual peg a recruit inherits.
    slots = list(s["slots"])
    for order in s["pending"]:
        if order["action"] == "hire":
            slots[slots.index(None)] = order["hero"]
        elif order["action"] == "retire":
            slots[slots.index(order["hero"])] = None
    jobs = _roles(s, s["retired"] + retiring)

    def add(action, key, label, effect, gold=0, ore=0, error=""):
        if key in pending:
            error = "Order pending"
        if not error and (s["wallet"]["gold"] < gold or s["wallet"]["ore"] < ore):
            error = "Save up"
        rows.append(dict(cmd=dict(action=action, hero=key), label=label,
                         effect=effect, gold=gold, ore=ore, error=error))

    for key in roster:
        hero = s["heroes"][key]
        rank = s["gear"][hero["slot"]]
        if rank < b.MAX_RANK:
            add("forge", key, f"{hero['name']} · coat {rank + 1}", f"+{b.POWER_PER_RANK} power",
                *b.COAT_COSTS[rank])
        else:
            add("forge", key, f"{hero['name']} · coat {rank}", "Fully reinforced", error="Max rank")

    hires = [key for key in ("pip", "jun") if key not in s["heroes"]]
    for key in hires or ["successor"]:
        if key == "successor":
            role = ("scout", "smith")[s["successors"] % 2]
            label = f"Hire {role}"
        else:
            name, role, _ = _FOUNDERS[key]
            label = f"Hire {name}"
        if role == "scout":
            benefit = f"−{b.SCOUT_MS // 1000}s rest"
        else:
            benefit = f"+{b.SMITH_ORE} ore per haul"
        if role in _roles(s, [k for k in roster if k not in retiring]):
            benefit = "bonus once per role"
        rank = s["gear"][slots.index(None)] if None in slots else 0
        gain = b.ALLY_POWER + b.POWER_PER_RANK * rank
        coat = f" · coat {rank}" if rank else ""
        add("hire", key, label, f"{role.title()}{coat} · +{gain} power · {benefit}",
            b.HIRE_COST[key], error="" if None in slots else "Party full")

    for key in roster:
        hero = s["heroes"][key]
        loss = b.ALLY_POWER + b.POWER_PER_RANK * s["gear"][hero["slot"]]
        job, bonus = _JOBS[hero["role"]]
        if hero["role"] in jobs:
            bonus = "job bonus already active"
        effect = f"−{loss} power until replaced. Permanently {job} · {bonus}."
        error = ""
        if len(roster) - len(retiring) <= 1:
            error = "Last hero"
        elif level(hero) < b.RETIRE_LEVEL:
            error = f"Level {b.RETIRE_LEVEL} needed"
        add("retire", key, f"Retire {hero['name']}", effect, error=error)
    return rows


def _fulfil(s, command):
    key, action = command["hero"], command["action"]
    if action == "hire":
        _recruit(s, key)
        return
    hero = s["heroes"][key]
    slot = hero["slot"]
    if action == "forge":
        s["gear"][slot] += 1
        _log(s, "order", f"{hero['name']} · coat {s['gear'][slot]}",
             f"Reinforced. +{b.POWER_PER_RANK} power.", key)
    elif action == "retire":
        s["slots"][slot] = None
        s["retired"].append(key)
        hero["retired"] = True
        job, _ = _JOBS[hero["role"]]
        line = f"Retired at level {level(hero)} to {job}."
        hero["story"].append(line)
        _log(s, "career", f"{hero['name']} retired", line, key)


def apply_command(s, command):
    """Return an error string on rejection, otherwise charge once and fulfil or queue."""
    row = next((row for row in offers(s) if command == row["cmd"]), None)
    if not row:
        return "Unavailable order"
    if row["error"]:
        return row["error"]
    for item in s["wallet"]:
        s["wallet"][item] -= row[item]
    if s["phase"] == "rest":
        _fulfil(s, command)
        # A newly hired scout can shorten this rest, including when it is nearly over.
        if command["action"] == "hire":
            reduction = max(0, s["duration_ms"] - _rest_time(s))
            s["duration_ms"] -= reduction
            s["remaining_ms"] -= reduction
            if s["remaining_ms"] <= 0:
                _depart(s)
    else:
        s["pending"].append(row["cmd"])
        _log(s, "order", row["label"], "Reserved until the party returns.",
             command["hero"] if command["hero"] in s["heroes"] else "")
    return None
