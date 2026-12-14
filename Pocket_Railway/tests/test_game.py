from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from game import Railway, WEEK, LIMIT
from session import Session


class Timetable(unittest.TestCase):
    def test_first_trip(self):
        g = Railway()
        g.advance(5000)
        self.assertEqual((g.phase,g.stock,g.cargo), (1,0,12))
        g.advance(8000)
        self.assertEqual((g.phase,g.stock,g.cargo,g.coins), (2,3,12,0))
        g.advance(4999)
        self.assertEqual(g.coins,0)
        g.advance(1)
        self.assertEqual((g.phase,g.trips,g.exported,g.cargo,g.coins), (3,1,12,0,48))
        g.advance(8000)
        self.assertEqual((g.phase,g.remaining,g.stock,g.coins), (0,5000,8,48))

    def test_eight_hours(self):
        g = Railway()
        g.advance(28800000)
        h = Railway()
        for _ in range(28800):
            h.advance(1000)
        self.assertEqual(g,h)
        self.assertEqual((g.trips,g.exported,g.coins), (1108,11524,90680))
        self.assertEqual(len(g.log),60)
        g.validate()

    def test_gold_vessel(self):
        g = Railway()
        g.advance(16*26000+17999)
        self.assertTrue(g.special)
        before, ore, price = g.coins, g.cargo, g.price
        g.advance(1)
        self.assertEqual(g.coins-before, 2*ore*price)
        self.assertFalse(g.special)
        self.assertIn('Gold ship',g.log[0][1])

    def test_upgrades(self):
        g = Railway()
        self.assertFalse(g.buy(0))
        g.advance(18000)
        self.assertTrue(g.buy(0))
        self.assertEqual((g.coins,g.rate,g.storage),(8,5,30))
        self.assertFalse(g.buy(0))
        g.advance(14000)
        g.coins = 10**10
        self.assertTrue(g.buy(1))
        self.assertEqual((g.capacity,g.max_load,g.duration,g.transit),(12,15,8000,7900))
        self.assertTrue(g.buy(2))
        self.assertEqual(g.price,5)
        for i in range(3):
            while g.buy(i):
                pass
            self.assertEqual(g.levels[i],LIMIT)
            self.assertIsNone(g.cost(i))
        g.advance(1000000)
        g.validate()


class Checkpoints(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.ms = 0

    def session(self):
        now = lambda: self.ms
        return Session(self.path,now,now)

    def test_relaunch_at_sale(self):
        s = self.session()
        self.ms = 17999
        s.close()
        self.ms += 1
        s = self.session()
        self.assertEqual((s.game.trips,s.game.coins),(1,48))
        s.close()
        s = self.session()
        self.assertEqual(s.game.coins,48)
        s.close()

    def test_one_week_cap(self):
        s = self.session()
        s.close()
        self.ms = WEEK*2
        s = self.session()
        self.assertEqual(s.game.elapsed,WEEK)
        self.assertIn('limit',s.game.log[0][1])
        s.close()
        s = self.session()
        self.assertEqual(s.game.elapsed,WEEK)
        s.close()

    def test_suspend_and_clock_rollback(self):
        s = self.session()
        self.ms += 600000
        s.tick()
        self.assertIn('coins',s.summary)
        s.close()
        self.ms -= 120000
        s = self.session()
        self.assertEqual(s.game.elapsed,600000)
        s.close()

    def test_writer_and_recovery(self):
        s = self.session()
        with self.assertRaises(RuntimeError):
            self.session()
        self.assertTrue(s.restore_request.exists())
        self.ms = 27000
        s.tick()
        s.close()
        s.path.write_text('{')
        s = self.session()
        self.assertEqual(s.game.coins,48)
        self.assertIn('backup',s.game.log[0][1])
        s.close()
        s.path.write_text('broken')
        s.backup.write_text('broken')
        with self.assertRaises(RuntimeError):
            self.session()
        self.assertEqual(s.path.read_text(),'broken')
