"""End-to-end test of scripts/assemble_evaluation.py on invented data."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assemble_evaluation  # noqa: E402

SPLITS = {"in_domain": 6, "cross_domain": 5, "flores_devtest": 4}
WORDS = ["river", "stone", "light", "window", "garden", "letter", "market", "winter", "bridge"]


def sentence(i, shift=0):
    return " ".join(WORDS[(i + k + shift) % len(WORDS)] for k in range(5))


class AssembleEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.refs = base / "refs"
        self.preds = base / "preds"
        self.refs.mkdir()
        self.preds.mkdir()
        for split, n in SPLITS.items():
            with (self.refs / f"test_{split}.csv").open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["sample_id", "source", "target", "corpus", "pair_id"])
                for i in range(n):
                    w.writerow([f"{split}_{i:03d}", sentence(i), sentence(i, 1), "demo", f"p{i}"])
            for system, quality in {"B1": 2, "B2": 3, "E1": 0, "E2": 1}.items():
                for direction in ("fa_ko", "ko_fa"):
                    with (self.preds / f"{system}_{direction}_{split}.csv").open("w", encoding="utf-8", newline="") as f:
                        w = csv.writer(f)
                        header = ["sample_id", "model_id", "direction", "prediction", "latency_ms"]
                        w.writerow(header + (["pivot_text"] if system == "B2" else []))
                        for i in range(n):
                            ref_shift = 1 if direction == "fa_ko" else 0
                            text = sentence(i, ref_shift) if (i + quality) % 3 else sentence(i, 4)
                            row = [f"{split}_{i:03d}", system, direction, text, "1.0"]
                            w.writerow(row + (["pivot " + text] if system == "B2" else []))
        self.config = base / "config.json"
        self.config.write_text(json.dumps({
            "dataset_version": "demo",
            "seed": 42,
            "systems": {s: s for s in ("B1", "B2", "E1", "E2")},
            "directions": {"fa_ko": "demo", "ko_fa": "demo"},
            "splits": SPLITS,
            "bleu": {"fa_ko": "char", "ko_fa": "intl"},
            "chrf": {"char_order": 6, "word_order": 2, "beta": 2},
            "statistics": {"bootstrap_iterations": 50, "randomization_iterations": 50,
                           "confidence_level": 0.95, "alpha": 0.05, "correction": "holm",
                           "alternative": "two-sided"},
        }), encoding="utf-8")
        ids = [f"demo_bleu__E1-B1__{d}__{s}" for d in ("fa_ko", "ko_fa") for s in SPLITS]
        self.membership = base / "membership.json"
        self.membership.write_text(json.dumps({
            "correction_method": "holm",
            "alpha": 0.05,
            "expected_family_sizes": {"demo_bleu": len(ids)},
            "family_membership": {"demo_bleu": ids},
        }), encoding="utf-8")
        self.out = base / "out"

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, out, extra=()):
        return assemble_evaluation.main([
            "--config", str(self.config), "--membership", str(self.membership),
            "--families", "demo_bleu", "--references-dir", str(self.refs),
            "--predictions-dir", str(self.preds), "--output-dir", str(out), *extra,
        ])

    def test_outputs_and_self_comparison(self):
        self.assertEqual(self.run_script(self.out), 0)
        with (self.out / "quality" / "four_system_automatic_metrics.csv").open(encoding="utf-8") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 24)
        with (self.out / "statistics" / "four_system_primary_statistical_results.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r["holm_status"] == "COMPLETE" for r in rows))
        self.assertTrue(all(r["exact_membership_validated"] == "True" for r in rows))
        manifest = json.loads((self.out / "input_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["predictions"]), 24)
        # A second run must reproduce the first exactly.
        second = Path(self.tmp.name) / "out2"
        self.assertEqual(self.run_script(second, ["--compare-to", str(self.out)]), 0)

    def test_refuses_existing_output(self):
        self.out.mkdir()
        with self.assertRaises(SystemExit):
            self.run_script(self.out)

    def test_detects_changed_prediction(self):
        self.assertEqual(self.run_script(self.out), 0)
        path = self.preds / "E1_fa_ko_in_domain.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[1] = lines[1].replace("E1,fa_ko,", "E1,fa_ko,changed ", 1)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        second = Path(self.tmp.name) / "out2"
        self.assertEqual(self.run_script(second, ["--compare-to", str(self.out)]), 1)


if __name__ == "__main__":
    unittest.main()
