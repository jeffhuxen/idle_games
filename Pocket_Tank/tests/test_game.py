import unittest

from game import Game, MAX_LEVEL, SPECIES


class BayTest(unittest.TestCase):
    def test_crossing_both_ways(self):
        g = Game()
        sub = g.routes[0]
        for ms, x, east in ((0,46,True), (2000,46,True), (7000,160,True),
                            (12000,274,False), (19000,160,False), (24000,46,True)):
            g.advance(ms-g.elapsed)
            self.assertEqual(sub.position(0),x)
            self.assertEqual(sub.eastbound(0),east)
        self.assertEqual((g.trips,g.coins,g.price),(2,48,7))

    def test_fleet_and_bonus(self):
        g = Game()
        g.advance(60000)
        self.assertEqual(len(g.routes),2)
        self.assertEqual(g.routes[1].position(1),274)
        g.advance(10000)
        self.assertEqual(g.routes[1].position(1),160)
        g.advance(25999)
        self.assertEqual(g.trips,8)
        before = g.coins
        # At 96s, the sub and turtle arrive at the same moment.
        g.advance(1)
        self.assertEqual(g.trips,10)
        self.assertEqual(g.coins-before,(4+8*2)*8)
        self.assertIn('double',g.log[0][1])
        g.advance(300000)
        self.assertEqual(len(g.routes),3)
        self.assertGreater(g.routes[2].trips,0)

    def test_upgrades(self):
        g = Game()
        self.assertFalse(g.buy(0))
        g.advance(24000)
        self.assertTrue(g.buy(1))
        self.assertEqual(g.coins,12)
        self.assertEqual(g.routes[0].duration,12000)
        g.advance(12000)
        self.assertLess(g.routes[0].duration,12000)
        g.coins = 10**10
        for i in range(3):
            while g.buy(i):
                pass
            self.assertEqual(g.levels[i],MAX_LEVEL)
            self.assertIsNone(g.cost(i))
        self.assertEqual(g.cargo(0),23)
        self.assertEqual(g.price,26)

    def test_collectibles(self):
        g = Game()
        self.assertEqual(g.collect(0),24)
        self.assertFalse(g.collect(0))
        self.assertEqual(g.open_chest(True),72)
        self.assertFalse(g.open_chest(True))
        self.assertEqual(g.open_chest(False),72)
        g.advance(45000)
        self.assertFalse(g.collect(0))
        self.assertEqual(g.pearl,1)
        g.advance(23000)
        self.assertIsNone(g.pearl)
        g.advance(232000)
        self.assertGreater(g.open_chest(True),72)

    def test_idle_and_incremental_agree(self):
        idle, active = Game(),Game()
        idle.advance(28800000)
        for _ in range(28800):
            active.advance(1000)
        self.assertEqual(idle,active)
        self.assertEqual(idle.found,len(SPECIES))
        self.assertEqual(idle,Game.from_dict(idle.to_dict()))
        self.assertEqual(idle.levels,[1,1,1])
