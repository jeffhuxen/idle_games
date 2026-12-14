from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import game
from storage import Session, Store, SaveError


class Checkpoints(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.now = 1_000_000
        for clock in ('utc_ms', 'monotonic_ms'):
            mock = patch('storage.' + clock, lambda: self.now)
            mock.start()
            self.addCleanup(mock.stop)

    def open(self):
        store = Store(self.root)
        self.addCleanup(store.close)
        return Session(store)

    def test_boundary_and_lock(self):
        session = self.open()
        with self.assertRaises(SaveError):
            self.open()
        self.now += 87000
        session.close()
        self.now += 1000
        session = self.open()
        session.tick()
        self.assertEqual(session.state['phase'], 'home')
        self.assertEqual(session.state['heroes']['steve']['xp'], 5)
        self.assertEqual(session.state['pack']['gold'], 4)

    def test_resume_and_cap(self):
        session = self.open()
        self.now += 36_000_000
        session.tick()
        session.close()
        session = self.open()
        self.assertEqual(session.state['wallet'], dict(gold=7060, ore=1261))
        self.assertEqual(session.state['floor'], 1263)
        self.assertEqual(session.state['journal'][0]['kind'], 'away')
        session.close()
        self.now -= 10_000
        self.assertEqual(self.open().state, session.state)

    def test_command_runs_after_transition_and_survives_crash(self):
        session = self.open()
        self.now += 44000
        self.assertFalse(session.command(dict(action='forge', hero='steve')))
        session.store.close()
        self.assertEqual(self.open().state['gear'], [1, 0, 0])

    def test_backup_and_both_bad(self):
        session = self.open()
        session.close()
        session.store.path.write_text('damaged')
        recovery = self.open()
        self.assertTrue(recovery.store.recovered)
        self.assertEqual(recovery.state, session.state)
        recovery.close()
        for f in (session.store.path, session.store.backup):
            f.write_text('{}')
        with self.assertRaises(SaveError):
            self.open()
        self.assertEqual(session.store.path.read_text(), '{}')
