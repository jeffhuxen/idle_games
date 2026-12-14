import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from session import Session, Running, WEEK


class Checkpoints(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.boot = 0
        self.utc = 1_000_000

    def open(self):
        return Session(self.root, lambda:self.boot, lambda:self.utc)

    def elapse(self,ms):
        self.boot += ms
        self.utc += ms

    def test_time_and_return(self):
        s = self.open()
        self.elapse(19900)
        s.tick()
        self.assertEqual(s.game.time,19)
        self.assertTrue(s.game.buy(0))
        s.prefs.update(width=130)
        s.close()
        self.elapse(200)
        s = self.open()
        self.assertEqual(s.game.time,20)
        self.assertEqual(s.game.upgrades[0].level,2)
        self.assertEqual(s.prefs['width'],130)
        self.elapse(3600_000)
        s.tick()
        self.assertEqual(s.game.time,3620)
        s.close()
        self.utc += 8*3600_000
        s = self.open()
        self.assertIn('480 min',s.summary)
        self.assertEqual(s.game.time,32420)
        before = s.game.to_dict()
        s.close()
        s = self.open()
        self.assertEqual(s.game.to_dict(),before)
        s.close()

    def test_clock_changes(self):
        s = self.open()
        s.close()
        self.utc -= 3600_000
        s = self.open()
        self.assertEqual(s.game.time,0)
        self.utc += 3600_000
        s.tick()
        self.assertEqual(s.game.time,0)
        s.close()
        self.utc += (WEEK+60)*1000
        s = self.open()
        self.assertEqual(s.game.time,WEEK)
        self.assertIn('limit',s.summary)
        s.close()

    def test_lock(self):
        s = self.open()
        with self.assertRaises(Running):
            self.open()
        self.assertTrue(s.restore.exists())
        s.close()

    def test_corruption(self):
        s = self.open()
        self.elapse(51000)
        s.tick()
        s.close()
        data = json.loads(s.path.read_text())
        data['game']['cash'] += 1
        s.path.write_text(json.dumps(data))
        s = self.open()
        self.assertIn('Recovered',s.game.log[0][1])
        self.assertEqual(s.game.time,51)
        s.close()
        for file in (s.path,s.backup):
            file.write_bytes(b'bad')
        with self.assertRaises(RuntimeError):
            self.open()
        for file in (s.path,s.backup):
            self.assertEqual(file.read_bytes(),b'bad')
