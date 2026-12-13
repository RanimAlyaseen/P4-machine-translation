import csv
import io
import json
import subprocess
import sys
import tempfile
import tarfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from scripts.training_preflight import TEST_SPLITS, run_preflight, sha256_file

FIELDS = ["sample_id", "source", "target", "corpus", "pair_id"]


def row(name, corpus="A"):
    return {"sample_id": name, "source": "source " + name,
            "target": "target " + name, "corpus": corpus, "pair_id": name}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.split = self.root / "processed" / "standard"
        self.split.mkdir(parents=True)
        a, b = row("train-a", "A"), row("train-b", "B")
        self.files = {
            "train.csv": [a, b], "validation.csv": [row("val")],
            "test_in_domain.csv": [row("in")], "test_cross_domain.csv": [row("cross")],
            "test_flores_devtest.csv": [row("FLORES200_devtest_00000000")],
            "train_unfiltered_2.csv": [a, b], "train_quality_070_2.csv": [a, b],
        }
        for name, rows in self.files.items():
            write_csv(self.split / name, rows)
        self.zip_path = self.root / "baseline.zip"
        self.write_baselines()
        self.flores = self.root / "flores.tar.gz"
        with tarfile.open(self.flores, "w:gz") as archive:
            example = self.files["test_flores_devtest.csv"][0]
            for lang, column in (("pes_Arab", "source"), ("kor_Hang", "target")):
                raw = (example[column] + "\n").encode("utf-8")
                info = tarfile.TarInfo(f"flores/devtest/{lang}.devtest")
                info.size = len(raw)
                archive.addfile(info, io.BytesIO(raw))
        self.metadata = [self.root / "B1.json", self.root / "B2.json"]
        self.refresh_metadata()
        self.manifest = self.root / "manifest.json"
        self.refresh_manifest()

    def refresh_metadata(self):
        checksums = {name: sha256_file(self.split / name) for name in ("test_in_domain.csv", "test_cross_domain.csv")}
        checksums["flores200_dataset.tar.gz"] = sha256_file(self.flores)
        counts = {split: len(self.files[name]) for name, split in TEST_SPLITS.items()}
        for model, path in zip(("B1", "B2"), self.metadata):
            path.write_text(json.dumps({"experiment_id": model, "dataset_checksums_sha256": checksums,
                                        "evaluated_sample_counts": counts}), encoding="utf-8")

    def write_baselines(self, wrong=False, missing=False):
        with ZipFile(self.zip_path, "w") as archive:
            for filename, split in TEST_SPLITS.items():
                for model in ("B1", "B2"):
                    for direction in ("fa_ko", "ko_fa"):
                        if missing and split == "in_domain" and model == "B1" and direction == "fa_ko":
                            continue
                        stream = io.StringIO(newline="")
                        writer = csv.DictWriter(stream, fieldnames=["sample_id", "model_id", "direction"])
                        writer.writeheader()
                        for r in self.files[filename]:
                            writer.writerow({"sample_id": "wrong" if wrong else r["sample_id"], "model_id": model, "direction": direction})
                        archive.writestr(f"{model}_{direction}_{split}.csv", stream.getvalue())

    def refresh_manifest(self):
        hashes = {name: sha256_file(self.split / name) for name in self.files if (self.split / name).exists()}
        self.manifest.write_text(json.dumps({"files": hashes, "baseline_predictions_sha256": sha256_file(self.zip_path)}), encoding="utf-8")

    def run_check(self, experiment="E1"):
        return run_preflight(self.split, self.manifest, self.zip_path, 2, {"A": 1, "B": 1}, experiment,
                             self.metadata, self.flores)

    def test_matching_data_and_baselines_pass(self):
        out = self.run_check()
        self.assertEqual(out["baseline_id_files_checked"], 12)
        self.assertEqual(len(out["files"]), 7)
        self.assertNotIn("source train-a", str(out))

    def test_missing_flores_fails_closed(self):
        (self.split / "test_flores_devtest.csv").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "test_flores_devtest"):
            self.run_check()

    def test_manifest_hash_mismatch_fails(self):
        (self.split / "validation.csv").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.run_check()

    def test_changed_parent_content_with_same_id_fails(self):
        altered = [dict(r) for r in self.files["train_unfiltered_2.csv"]]
        altered[0]["target"] = "different"
        write_csv(self.split / "train_unfiltered_2.csv", altered)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "does not match the parent"):
            self.run_check()

    def test_normalized_eval_overlap_fails(self):
        train = self.files["train_unfiltered_2.csv"][0]
        overlap = dict(self.files["test_in_domain.csv"][0], source=train["source"] + "!", target=train["target"] + ".")
        write_csv(self.split / "test_in_domain.csv", [overlap])
        self.refresh_manifest()
        self.refresh_metadata()
        with self.assertRaisesRegex(ValueError, "normalized pair overlap"):
            self.run_check()

    def test_e2_incorrect_corpus_quota_fails_even_for_e1(self):
        a = self.files["train_unfiltered_2.csv"][0]
        c = row("train-c", "A")
        write_csv(self.split / "train.csv", self.files["train.csv"] + [c])
        write_csv(self.split / "train_quality_070_2.csv", [a, c])
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "corpus quotas"):
            self.run_check("E1")

    def test_baseline_id_mismatch_fails(self):
        self.write_baselines(wrong=True)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "Baseline IDs or metadata mismatch"):
            self.run_check()

    def test_missing_baseline_file_fails(self):
        self.write_baselines(missing=True)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "Baseline file missing"):
            self.run_check()

    def test_changed_test_reference_fails_even_if_manifest_is_updated(self):
        altered = [dict(self.files["test_cross_domain.csv"][0], target="changed")]
        write_csv(self.split / "test_cross_domain.csv", altered)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "hash differs from B1 frozen"):
            self.run_check()

    def test_changed_flores_text_fails_even_if_manifest_is_updated(self):
        altered = [dict(self.files["test_flores_devtest.csv"][0], target="changed")]
        write_csv(self.split / "test_flores_devtest.csv", altered)
        self.refresh_manifest()
        with self.assertRaisesRegex(ValueError, "FLORES IDs or source/reference"):
            self.run_check()

    def test_e3_requires_own_file_and_hash(self):
        with self.assertRaisesRegex(ValueError, "missing one or more"):
            self.run_check("E3")

    def test_standard_audit_returns_nonzero_when_files_missing(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "audit_training_overlap.py"
        result = subprocess.run([sys.executable, str(script), "--data-root", str(self.root / "empty"),
                                 "--mode", "standard", "--output", str(self.root / "audit.json")],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Standard overlap audit failed", result.stderr)


if __name__ == "__main__":
    unittest.main()
