from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from session import Session, Running, WEEK


class CheckpointTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.ms = 0

    def start(self):
        return Session(self.root,lambda:self.ms,lambda:self.ms)

    def test_resume_and_lock(self):
        s = self.start()
        with self.assertRaises(Running):
            self.start()
        self.assertTrue(s.restore.exists())
        s.prefs['width'] = 120
        self.ms = 7012
        s.close()
        self.ms += 65000
        s = self.start()
        self.assertTrue(s.summary)
        self.assertEqual(s.prefs['width'],120)
        self.assertEqual(s.game.elapsed,self.ms)
        s.close()
        self.ms -= 5000
        again = self.start()
        self.assertEqual(again.game,s.game)
        again.close()

    def test_backup_and_preservation(self):
        s = self.start()
        s.game.collect(0)
        s.save()
        s.close()
        s.path.write_bytes(b'invalid')
        again = self.start()
        self.assertEqual(again.game.pearls,1)
        again.close()
        for path in (s.path,s.backup):
            path.write_bytes(b'broken')
        with self.assertRaises(RuntimeError):
            self.start()
        for path in (s.path,s.backup):
            self.assertEqual(path.read_bytes(),b'broken')

    def test_offline_cap(self):
        self.start().close()
        self.ms = WEEK*1100
        s = self.start()
        self.assertEqual(s.game.elapsed,WEEK*1000)
        self.assertIn('limit',s.summary)
        s.close()
