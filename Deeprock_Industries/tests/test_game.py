import json
import unittest

from game import Game


class GameTests(unittest.TestCase):
    def test_truck_and_first_purchase(self):
        g = Game()
        self.assertEqual((g.cargo, g.stock, g.cash), (24, 0, 0))
        self.assertFalse(g.buy(0))
        g.advance(9)
        self.assertEqual((g.shipments, g.stock, g.cargo), (0, 0, 24))
        g.advance(1)
        self.assertEqual((g.shipments, g.stock, g.cargo, g.cash), (1, 24, 0, 0))
        g.advance(1)
        self.assertEqual((g.stock, g.cash), (23, g.price))
        g.advance(8)
        rate, balance, cost = g.mine_rate, g.cash, g.upgrades[0].cost
        self.assertTrue(g.buy(0))
        self.assertEqual((g.cash, g.upgrades[0].cost), (balance - cost, cost*2))
        self.assertAlmostEqual(g.mine_rate - rate, 0.2)
        g.advance(1)
        self.assertEqual(g.cargo, min(g.mined, g.capacity))
        self.assertGreater(g.cargo, 0)
        self.assertFalse(g.buy(-1))
        self.assertFalse(g.buy(5))

    def test_passive_progress_and_launches(self):
        g = Game()
        upcoming = g.next_seam
        g.advance(30)
        self.assertEqual(g.seam, upcoming[0])
        self.assertGreaterEqual(g.depth, upcoming[1])
        g.advance(30)
        self.assertEqual((g.floors, len(g.workers)), (6, 10))
        self.assertIn('crystal', g.log[0][1])
        self.assertEqual(g.launches, 0)
        g.advance(899)
        self.assertGreaterEqual(g.floors, 20)
        self.assertEqual(g.launches, 0)
        g.advance(1)
        self.assertEqual(g.launches, 1)
        self.assertIn('launched', g.log[0][1])
        self.assertEqual(g.cash, g.earned)
        self.assertEqual(g.shipments, 48)
        self.assertGreater(g.workers[0].level, 1)

    def test_people_and_assignments(self):
        g = Game()
        a, b = g.workers[:2]
        self.assertEqual((a.name, b.name), (b.friend, a.friend))
        self.assertIn(b.name, g.perk(0))
        mine, smelt = g.mine_rate, g.factory_rate
        self.assertFalse(g.set_focus(0, 'Trade'))
        self.assertFalse(g.set_focus(0, a.focus))
        self.assertTrue(g.set_focus(0, 'Drill'))
        self.assertLess(g.mine_rate, mine)
        self.assertLess(g.factory_rate, smelt)  # Ada lost her matching buddy bonus.
        self.assertIn('Drill', a.history[0])
        g.advance(100)
        self.assertIn(g.workers[7].name, g.workers[6].history[0])
        self.assertTrue(any(g.task(i) == 'On break' for i in range(len(g.workers))))
        self.assertTrue(all(0 <= w.xp < 1 and 0 < w.mood <= 100 for w in g.workers))

    def test_workday_matches_one_second_steps(self):
        live, idle = Game(), Game()
        idle.advance(28800)
        for _ in range(28800):
            live.advance(1)
        self.assertEqual(live.to_dict(), idle.to_dict())
        self.assertGreater(idle.earned, 1_000_000)
        self.assertEqual(idle.stock + idle.ore + idle.sold + idle.cargo, 24 + idle.mined)

    def test_investments_across_save_and_resume(self):
        live, idle = Game(), Game()
        for step in (105, 113, 101, 200, 738, 1001, 2901):
            for _ in range(step):
                live.advance(1)
            idle.advance(step)
            self.assertEqual(live.to_dict(), idle.to_dict())
            for g in (live, idle):
                for index in range(len(g.upgrades)):
                    g.buy(index)
                g.set_focus(3, g.focuses(3)[step % 3])
            idle = Game.from_dict(json.loads(json.dumps(idle.to_dict())))
            self.assertEqual(idle.to_dict(), live.to_dict())
        self.assertGreater(idle.earned, idle.cash)
        self.assertTrue(all(u.level >= 4 for u in idle.upgrades))

    def test_large_gap_and_bounded_histories(self):
        g = Game()
        for _ in range(7):
            g.advance(86400)
        idle = Game()
        idle.advance(7*86400)
        self.assertEqual(Game.from_dict(g.to_dict()).to_dict(), idle.to_dict())
        self.assertLessEqual(len(g.log), 80)
        self.assertTrue(all(len(w.history) <= 8 for w in g.workers))

    def test_invalid_checkpoint_and_input(self):
        g = Game()
        for mutation in (dict(cash=-1), dict(ore=37), dict(time=True), dict(version=2),
                         dict(log=[[10, 'future']]), dict(workers=[None]*8),
                         dict(earned=17), dict(levels=[1]*4), dict(floors=2)):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                Game.from_dict(g.to_dict() | mutation)
        bad = g.to_dict()
        bad['workers'][0]['focus'] = 'Trade'
        with self.assertRaises(ValueError):
            Game.from_dict(bad)
        for elapsed in (-1, 0.1):
            with self.assertRaises(ValueError):
                g.advance(elapsed)
        g.advance(0)
        self.assertEqual(g.time, 0)
