import csv
import tempfile
import unittest
from pathlib import Path

from scripts.matched_speed_benchmark import SYSTEMS, experiment_order, sample_rows


class MatchedSpeedBenchmarkTests(unittest.TestCase):
    def test_sample_is_deterministic_and_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'pairs.csv'
            with path.open('w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=['sample_id', 'source', 'target'])
                w.writeheader()
                w.writerows({'sample_id': str(i), 'source': 'x', 'target': 'y'} for i in range(10))
            self.assertEqual(sample_rows(path, 4, 42), sample_rows(path, 4, 42))
            self.assertEqual(len({r['sample_id'] for r in sample_rows(path, 4, 42)}), 4)
            with path.open('a', encoding='utf-8', newline='') as f:
                csv.writer(f).writerow(['0', 'x', 'y'])
            with self.assertRaises(ValueError):
                sample_rows(path, 4, 42)

    def test_each_repeat_covers_all_systems_deterministically(self):
        for repeat in range(3):
            self.assertCountEqual(experiment_order(42, repeat), SYSTEMS)
            self.assertEqual(experiment_order(42, repeat), experiment_order(42, repeat))


if __name__ == '__main__':
    unittest.main()
