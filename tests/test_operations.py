import json
from pathlib import Path
import tempfile
import unittest

import operations
from test_market_v013 import a, market, worker


class Operations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.out = self.root / 'out'
        self.out.mkdir(mode=0o700)
        self.report = self.out / 'recommendations.json'
        self.history = self.root / 'history.sqlite'
        db = a.database(self.history)
        try:
            for start, pool, income in [(1000, 'Nanopool', .0002), (1400, 'Zpool', .0001)]:
                for i in range(6):
                    ts = start + i * 60
                    a.collect(db, [worker(ts, pool, income)], {'generated_at': ts, 'pools': []}, ts, 1000)
        finally:
            db.close()
        policy = a.read_json(Path(operations.__file__).parent / 'policy.example.json')
        policy['electricity_fiat_kwh'] = .2
        (self.root / 'policy.json').write_text(json.dumps(policy))
        (self.root / 'market.json').write_text(json.dumps(market(2000)))

    def test_published_then_stale(self):
        before = self.history.read_bytes()
        stats = operations.publish(self.root, self.out, lambda: 2000)
        self.assertEqual(stats['recommended'], 1)
        self.assertFalse(stats['production_apply'])
        self.assertEqual(self.report.stat().st_mode & 0o777, 0o600)
        report = json.loads(self.report.read_text())
        self.assertEqual(report['expires_at'], 2090)
        self.assertFalse(report['apply_supported'])
        self.assertEqual(before, self.history.read_bytes())
        with self.assertRaises(ValueError):
            operations.publish(self.root, self.out, lambda: 3001)
        self.assertFalse(self.report.exists())

    def test_invalid_input_withdraws_previous_plan(self):
        operations.publish(self.root, self.out, lambda: 2000)
        (self.root / 'market.json').write_text('{}')
        with self.assertRaises(ValueError):
            operations.publish(self.root, self.out, lambda: 2000)
        self.assertFalse(self.report.exists())

    def test_expired_before_publication(self):
        times = iter((2000, 2090))
        with self.assertRaises(ValueError):
            operations.publish(self.root, self.out, lambda: next(times))
        self.assertEqual(list(self.out.iterdir()), [])

    def test_private_output_only(self):
        self.out.chmod(0o755)
        with self.assertRaises(ValueError):
            operations.publish(self.root, self.out, lambda: 2000)
