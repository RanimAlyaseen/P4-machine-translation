import unittest
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import torch

from scripts.fine_tune_bidirectional import collate_translation, expand_directions, train
from scripts.audit_training_overlap import normalize_for_overlap, pair_key


class BidirectionalFineTuningTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{
            "sample_id": "CCMatrix_v1_12",
            "source": "سلام",
            "target": "안녕하세요",
            "corpus": "CCMatrix",
            "pair_id": "12",
        }]

    def test_expands_each_pair_into_both_directions_with_stable_ids(self):
        expanded = expand_directions(self.rows)
        self.assertEqual([row["direction"] for row in expanded], ["fa_ko", "ko_fa"])
        self.assertEqual([row["source"] for row in expanded], ["سلام", "안녕하세요"])
        self.assertEqual([row["target"] for row in expanded], ["안녕하세요", "سلام"])
        self.assertEqual(
            [row["directional_id"] for row in expanded],
            ["CCMatrix_v1_12::fa_ko", "CCMatrix_v1_12::ko_fa"],
        )
        self.assertEqual(expand_directions(self.rows), expanded)

    def test_collator_masks_label_padding_and_preserves_direction(self):
        batch = [
            {
                "input_ids": torch.tensor([1, 2]),
                "attention_mask": torch.tensor([1, 1]),
                "labels": torch.tensor([4, 5]),
                "direction": "fa_ko",
                "reference": "안녕",
                "sample_id": "id::fa_ko",
            },
            {
                "input_ids": torch.tensor([3]),
                "attention_mask": torch.tensor([1]),
                "labels": torch.tensor([6]),
                "direction": "ko_fa",
                "reference": "سلام",
                "sample_id": "id::ko_fa",
            },
        ]
        result = collate_translation(batch, pad_id=0)
        self.assertEqual(result["input_ids"].tolist(), [[1, 2], [3, 0]])
        self.assertEqual(result["attention_mask"].tolist(), [[1, 1], [1, 0]])
        self.assertEqual(result["labels"].tolist(), [[4, 5], [6, -100]])
        self.assertEqual(result["directions"], ["fa_ko", "ko_fa"])

    def test_overlap_normalizer_ignores_punctuation_and_spacing(self):
        self.assertEqual(normalize_for_overlap(" سلام،  دنیا! "), "سلام دنیا")
        self.assertEqual(
            pair_key({"source": "سلام، دنیا!", "target": "안녕 하세요."}),
            pair_key({"source": "سلام دنیا", "target": "안녕 하세요"}),
        )

    def test_standard_approval_gate_stays_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"training": {}, "data_release": {"agreement_status": "pending", "legal_clearance_status": "pending"}, "checkpoint_selection": {"agreement_status": "pending"}}), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Standard training is gated"):
                train(SimpleNamespace(config=str(path), mode="standard"))

    def test_standard_missing_manifest_and_resume_are_rejected_before_model_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"training": {}, "data_release": {"agreement_status": "approved", "legal_clearance_status": "approved"}, "checkpoint_selection": {"agreement_status": "approved"}}), encoding="utf-8")
            args = SimpleNamespace(config=str(path), mode="standard", resume=None,
                                   data_manifest=None, baseline_predictions=None, flores_archive=None)
            with self.assertRaisesRegex(ValueError, "requires --data-manifest"):
                train(args)
            args.resume = "unverified.pt"
            with self.assertRaisesRegex(ValueError, "resume is disabled"):
                train(args)

    def test_standard_invokes_preflight_before_loading_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"training": {"pairs_per_condition": 2, "corpus_counts": {"A": 2}}, "data_release": {"agreement_status": "approved", "legal_clearance_status": "approved"}, "checkpoint_selection": {"agreement_status": "approved"}}), encoding="utf-8")
            args = SimpleNamespace(config=str(path), mode="standard", resume=None,
                                   data_manifest="manifest", baseline_predictions="baseline.zip",
                                   flores_archive="flores.tar.gz", training_size=None, data_root=tmp, experiment="E1")
            with patch("scripts.fine_tune_bidirectional.run_preflight", side_effect=ValueError("preflight stopped")) as check:
                with self.assertRaisesRegex(ValueError, "preflight stopped"):
                    train(args)
                check.assert_called_once()

    def test_conditional_private_research_status_is_recorded_without_claiming_clearance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            config = {"training": {"pairs_per_condition": 2, "corpus_counts": {"A": 2}},
                      "data_release": {"agreement_status": "accepted_for_local_run",
                                       "legal_clearance_status": "conditional_private_academic_use_source_rights_unresolved"},
                      "checkpoint_selection": {"agreement_status": "selected_for_local_run"}}
            path.write_text(json.dumps(config), encoding="utf-8")
            args = SimpleNamespace(config=str(path), mode="standard", resume=None,
                                   data_manifest="manifest", baseline_predictions="baseline.zip",
                                   flores_archive="flores.tar.gz", training_size=None, data_root=tmp, experiment="E1")
            with patch("scripts.fine_tune_bidirectional.run_preflight", side_effect=ValueError("preflight stopped")) as check:
                with self.assertRaisesRegex(ValueError, "preflight stopped"):
                    train(args)
                check.assert_called_once()
            self.assertNotEqual(config["data_release"]["legal_clearance_status"], "approved")


if __name__ == "__main__":
    unittest.main()
