import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from game import Game, BOATS, CYCLE, FISH, MAX_LEVEL, TOWN
from session import Session, Running, WEEK


class GameTest(unittest.TestCase):
    def test_first_trip(self):
        g = Game()
        g.advance(15999)
        self.assertEqual(g.coins,0)
        self.assertEqual(g.next_sale(),(1,0))
        g.advance(1)
        self.assertEqual((g.sold,g.coins,g.found),(5,20,1))
        self.assertTrue(g.buy(0))
        self.assertEqual(g.coins,0)
        self.assertFalse(g.buy(1))
        g.advance(CYCLE)
        self.assertEqual((g.sold,g.stage,g.coins),(12,1,35))
        g.advance(CYCLE)
        self.assertEqual(g.fleet,2)
        self.assertTrue(g.whale)
        self.assertEqual(g.next_sale(),(16000,1))

    def test_upgrade_effects(self):
        g = Game()
        g.advance(80000)
        self.assertTrue(g.buy(1))
        self.assertTrue(g.buy(2))
        expected = g.price
        self.assertEqual((expected,g.bonus),(6,3))
        g.advance(16000)
        self.assertEqual(g.last_boat,1)
        self.assertEqual(g.time,g.last_whale)
        self.assertEqual(g.last_sale,g.load(1)*(expected+FISH[g.last_fish][2])*3)
        g.coins = 10**10
        for i in range(3):
            while g.buy(i):
                pass
            self.assertEqual(g.levels[i],MAX_LEVEL)
            self.assertIsNone(g.cost(i))

    def test_berths(self):
        g = Game()
        for n in range(1,1001):
            ms,i = g.next_sale()
            g.advance(ms)
            self.assertEqual((g.trips,g.last_boat,g.phase(i)),(n,i,0))
            self.assertEqual(g.fleet,sum(n>=b[2] for b in BOATS))
            if n>40:
                self.assertEqual(ms,8000)

    def test_shift_equivalence(self):
        manual,auto = Game(),Game()
        for _ in range(28800):
            manual.advance(1000)
        auto.advance(28800000)
        self.assertEqual(manual,auto)
        self.assertEqual((auto.trips,auto.sold,auto.coins),(3574,29419,543999))
        self.assertEqual(auto.stage,len(TOWN)-1)
        auto.advance(28800000)
        self.assertEqual(auto.found,len(FISH))
        self.assertEqual(sum(auto.catches),auto.sold)
        self.assertEqual(Game.from_dict(auto.to_dict()),auto)
        self.assertLessEqual(len(auto.log),32)


class SaveTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.ms = 0

    def open(self):
        return Session(self.home,lambda:self.ms,lambda:self.ms)

    def test_offline_once_and_clock_rollback(self):
        s = self.open()
        s.prefs['width'] = 130
        self.ms += 16003
        s.close()
        self.ms += 80000
        s = self.open()
        self.assertEqual(s.game.time,96003)
        self.assertIn('3 landings',s.summary)
        self.assertEqual(s.prefs['width'],130)
        s.close()
        self.ms -= 500
        s = self.open()
        self.assertEqual(s.game.time,96003)
        self.assertFalse(s.summary)
        s.close()

    def test_suspend_cap(self):
        s = self.open()
        self.ms += WEEK*2000
        s.tick()
        self.assertEqual(s.game.time,WEEK*1000)
        self.assertIn('7 days',s.summary)
        s.tick()
        self.assertEqual(s.game.time,WEEK*1000)
        s.close()

    def test_lock_and_recovery(self):
        s = self.open()
        with self.assertRaises(Running):
            self.open()
        self.assertTrue(s.restore.exists())
        self.ms = 46000
        s.close()
        data = json.loads(s.path.read_text())
        data['game']['coins'] = 100000
        s.path.write_text(json.dumps(data))
        s = self.open()
        self.assertEqual(s.game.coins,20)
        self.assertIn('Recovered',s.game.log[0][1])
        s.close()
        for p in (s.path,s.backup):
            p.write_text('{')
        with self.assertRaises(RuntimeError):
            self.open()
        for p in (s.path,s.backup):
            self.assertEqual(p.read_text(),'{')
