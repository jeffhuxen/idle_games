import json
import unittest

import game


def order(action, hero):
    return dict(action=action, hero=hero)


def until(s, phase):
    for _ in range(10):
        if s["phase"] == phase:
            return
        game.advance(s, s["remaining_ms"])
    raise AssertionError(f"Never entered {phase}")


class Expeditions(unittest.TestCase):
    def test_unattended_opening(self):
        s = game.new_game()
        steve = s["heroes"]["steve"]
        self.assertEqual((s["phase"], s["floor"], game.level(steve)), ("out", 1, 1))
        for f in range(1, 4):
            game.advance(s, 16_000 if f == 1 else 12_000)
            self.assertEqual((s["floor"], s["pack"]["gold"], steve["xp"]), (f + 1, 4 * f, f))
            self.assertEqual(game.level(steve), 1 if f == 1 else 2)
        game.advance(s, 4_000)
        self.assertEqual((s["phase"], s["attempts"]), ("rest", 3))
        self.assertEqual(s["wallet"], dict(gold=12, ore=3))
        self.assertEqual(s["pack"], dict(gold=0, ore=0, trophies=[]))
        game.advance(s, 43_000)
        self.assertEqual(game.power(s), 8)
        self.assertEqual(game.difficulty(s["floor"]), 9)
        s = json.loads(json.dumps(s))
        game.advance(s, 1_000)
        self.assertTrue(s["trip"]["retreat"])
        self.assertEqual((s["phase"], s["floor"], s["attempts"]), ("home", 5, 5))
        self.assertEqual(s["heroes"]["steve"]["xp"], 5)
        self.assertEqual(s["wallet"], dict(gold=12, ore=3))
        self.assertEqual(s["pack"], dict(gold=4, ore=1, trophies=[]))
        self.assertIn("elbows", s["journal"][0]["detail"])
        game.advance(s, 72_000)
        self.assertEqual(s["pack"]["trophies"], ["Crooked crown"])
        self.assertEqual(s["trophies"], {})
        game.advance(s, 28_000)
        self.assertEqual((s["phase"], s["floor"], s["attempts"]), ("rest", 8, 9))
        self.assertEqual(s["wallet"], dict(gold=36, ore=7))
        self.assertEqual(s["trophies"], {"Crooked crown": 1})
        self.assertIn("Third try", s["journal"][0]["headline"])

    def test_coat_changes_first_boss(self):
        s = game.new_game()
        game.advance(s, 44_000)
        self.assertIsNone(game.apply_command(s, order("forge", "steve")))
        self.assertEqual(s["wallet"], dict(gold=0, ore=0))
        game.advance(s, 43_999)
        self.assertEqual(game.breakdown(s), dict(base=4, training=4, heroes=0, gear=1))
        self.assertEqual(game.power(s), game.difficulty(5))
        game.advance(s, 1)
        self.assertEqual(s["floor"], 6)
        self.assertIn("First try", s["journal"][0]["detail"])
        game.advance(s, 16_000)
        self.assertEqual(s["wallet"], dict(gold=20, ore=3))
        self.assertEqual(s["trophies"], {"Crooked crown": 1})

    def test_long_advance_and_offline_cap(self):
        s, steps, away = (game.new_game(7) for _ in range(3))
        game.advance(s, 28_800_000)
        for _ in range(28_800):
            game.advance(steps, 1000)
        self.assertEqual(s, steps)
        self.assertEqual((s["floor"], s["attempts"]), (1263, 1389))
        self.assertEqual((s["phase"], s["remaining_ms"]), ("room", 4000))
        self.assertEqual(s["wallet"], dict(gold=7060, ore=1261))
        self.assertEqual(s["pack"], dict(gold=4, ore=1, trophies=[]))
        self.assertEqual(len(s["journal"]), 100)
        self.assertEqual(sum(s["trophies"].values()), 252)
        self.assertEqual(len(s["trophies"]), 3)
        self.assertEqual(s["heroes"]["steve"]["first_retreat"], 5)
        self.assertEqual(s["heroes"]["steve"]["first_victory"], 5)
        game.advance_away(away, 36_000_000)
        entry = away.pop("journal")[0]
        self.assertIn("Capped", entry["headline"])
        self.assertIn("1262", entry["headline"])
        for word in ("7060", "1261", "252", "The Last Cook", "F1263"):
            self.assertIn(word, entry["detail"])
        del s["journal"]
        self.assertEqual(s, away)

    def test_workday_pacing(self):
        import balance as b
        all_gold = b.HIRE_COST["pip"] + b.HIRE_COST["jun"] + b.PARTY_SIZE * sum(g for g, _ in b.COAT_COSTS)
        all_ore = b.PARTY_SIZE * sum(o for _, o in b.COAT_COSTS)
        for seconds, expected in [(900,(38,208,38)), (3600,(156,868,155)), (28800,(1262,7060,1261))]:
            s = game.new_game()
            game.advance(s, seconds * 1000)
            g, o = s["wallet"]["gold"], s["wallet"]["ore"]
            self.assertEqual((s["floor"]-1, g, o), expected)
            self.assertTrue(g < all_gold or o < all_ore)

    def test_celebration_starts_on_arrival(self):
        s = game.new_game()
        for _ in range(150):
            if sum(s["trophies"].values()) == 10:
                break
            self.assertEqual(s["celebration_ms"], 0)
            game.advance(s, s["remaining_ms"])
        self.assertEqual(s["phase"], "rest")
        self.assertGreater(s["celebration_ms"], 0)
        game.advance(s, s["celebration_ms"])
        self.assertEqual(s["celebration_ms"], 0)
        event, = [e for e in s["journal"] if e["kind"] == "celebration"]
        self.assertEqual(event["trophy"], game.trophy(50))
        self.assertEqual(event["hero"], "steve")


class Tavern(unittest.TestCase):
    def setUp(self):
        self.s = game.new_game(0)

    def buy(self, action, key):
        self.assertIsNone(game.apply_command(self.s, order(action, key)))

    def reject(self, action, key):
        before = json.loads(json.dumps(self.s))
        self.assertTrue(game.apply_command(self.s, order(action, key)))
        self.assertEqual(before, self.s)

    def funded_party(self):
        game.advance(self.s, 44_000)
        self.s["wallet"].update(gold=500, ore=200)
        self.buy("hire", "pip")
        self.buy("hire", "jun")

    def test_queued_coat_does_not_help_current_trip(self):
        s = self.s
        game.advance(s, 40_000)
        self.reject("forge", "steve")  # Pack is not spendable.
        game.advance(s, 20_000)
        self.buy("forge", "steve")
        self.assertEqual(s["wallet"], dict(gold=0, ore=0))
        self.assertEqual(s["gear"], [0, 0, 0])
        self.reject("forge", "steve")
        game.advance(s, 28_000)
        self.assertTrue(s["trip"]["retreat"])
        game.advance(s, 4_000)
        self.assertEqual(s["wallet"], dict(gold=4, ore=1))
        self.assertEqual(s["gear"], [1, 0, 0])
        self.assertFalse(s["pending"])

    def test_limits_and_costs(self):
        s = self.s
        self.reject("hire", "successor")
        self.reject("hire", "steve")
        self.reject("retire", "bea")
        self.reject("forge", "pip")
        self.reject("refund", "steve")
        self.funded_party()
        self.reject("retire", "steve")
        self.reject("hire", "successor")
        self.reject("hire", "jun")
        self.assertEqual(s["remaining_ms"], 12_000)
        s["wallet"].update(gold=3000, ore=600)
        for g, o in [(12, 3), (24, 6), (108, 21), (540, 99), (2160, 390)]:
            gold, ore = s["wallet"]["gold"], s["wallet"]["ore"]
            self.buy("forge", "jun")
            self.assertEqual(s["wallet"], dict(gold=gold - g, ore=ore - o))
        self.reject("forge", "jun")
        self.assertEqual(game.breakdown(s)["gear"], 5)

    def test_queue_hires_on_arrival_and_bonus_timing(self):
        s = self.s
        s["wallet"]["gold"] = 60
        self.buy("hire", "pip")
        self.buy("hire", "jun")
        self.assertEqual(s["trip"]["roster"], ["steve"])
        self.reject("hire", "pip")
        game.advance(s, 44_000)
        self.assertEqual(s["wallet"], dict(gold=12, ore=3))
        self.assertEqual(s["heroes"]["jun"]["xp"], 0)
        self.assertEqual(s["remaining_ms"], 12_000)
        game.advance(s, 56_000)
        self.assertEqual(s["heroes"]["jun"]["xp"], 3)
        self.assertEqual(s["wallet"], dict(gold=32, ore=7))

    def test_queued_retirement_keeps_coat_and_career(self):
        s = self.s
        game.advance(s, 900_000)
        self.reject("retire", "steve")
        until(s, "rest")
        self.buy("hire", "pip")
        self.buy("forge", "steve")
        until(s, "out")
        self.buy("retire", "steve")
        self.reject("forge", "steve")
        self.reject("retire", "steve")
        self.buy("hire", "jun")
        until(s, "home")
        total = s["wallet"]["gold"] + s["pack"]["gold"]
        game.advance(s, 4_000)
        self.assertEqual(s["wallet"]["gold"], total)
        self.assertEqual(s["retired"], ["steve"])
        self.assertEqual(s["slots"], ["jun", "pip", None])
        self.assertEqual(game.breakdown(s)["gear"], 1)
        steve = json.loads(json.dumps(s["heroes"]["steve"]))
        self.assertTrue(steve["trophies"])
        self.assertTrue(steve["retired"])
        self.assertIn("Retired", steve["story"][-1])
        self.s = s = json.loads(json.dumps(s))
        self.reject("forge", "steve")
        for _ in range(3):
            until(s, "home")
            total = s["wallet"]["gold"] + s["pack"]["gold"]
            bonus = 2 if s["trip"]["clears"] else 0
            game.advance(s, 4_000)
            self.assertEqual(s["wallet"]["gold"], total + bonus)
        game.advance(s, 3_600_000)
        self.assertEqual(s["heroes"]["steve"], steve)

    def test_successors_and_job_bonuses_stack_once(self):
        self.funded_party()
        s = self.s
        game.advance(s, 900_000)
        until(s, "rest")
        self.buy("retire", "pip")
        self.buy("retire", "jun")
        self.reject("retire", "steve")
        self.buy("hire", "successor")
        self.buy("hire", "successor")
        self.assertEqual(s["heroes"]["heir1"]["role"], "scout")
        self.assertEqual(s["heroes"]["heir2"]["role"], "smith")
        self.assertEqual(len({h["portrait"] for h in s["heroes"].values()}), 5)
        self.assertEqual(s["duration_ms"], 12_000)
        game.advance(s, 900_000)
        until(s, "rest")
        self.buy("retire", "heir1")
        self.buy("retire", "heir2")
        self.buy("hire", "successor")
        self.buy("hire", "successor")
        for _ in range(6):
            until(s, "home")
            total = s["wallet"]["ore"] + s["pack"]["ore"]
            bonus = 2 if s["trip"]["clears"] else 0
            game.advance(s, 4_000)
            self.assertEqual(s["wallet"]["ore"], total + bonus)
            self.assertEqual(s["duration_ms"], 10_000)
