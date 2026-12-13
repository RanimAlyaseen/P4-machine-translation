"""Fail-closed checks for standard E1/E2 inputs; never writes sentence data."""

from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import tarfile
from zipfile import BadZipFile, ZipFile

try:
    from .audit_training_overlap import pair_key
except ImportError:
    from audit_training_overlap import pair_key


TEST_SPLITS = {
    "test_in_domain.csv": "in_domain",
    "test_cross_domain.csv": "cross_domain",
    "test_flores_devtest.csv": "flores_devtest",
}
FIELDS = {"sample_id", "source", "target", "corpus", "pair_id"}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_rows(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not FIELDS.issubset(reader.fieldnames):
            raise ValueError(f"{Path(path).name}: missing required columns")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{Path(path).name}: empty CSV")
    ids = [row["sample_id"] for row in rows]
    if any(not item.strip() for item in ids) or len(ids) != len(set(ids)):
        raise ValueError(f"{Path(path).name}: missing or duplicate sample IDs")
    if any(not row["source"].strip() or not row["target"].strip() for row in rows):
        raise ValueError(f"{Path(path).name}: empty source or target")
    return rows


def run_preflight(split_dir, manifest_path, baseline_zip, size, corpus_counts,
                  experiment="E1", baseline_metadata=None, flores_archive=None):
    """Verify both conditions and all frozen sets using a team-supplied manifest.

    The manifest identifies expected hashes; its authorization and provenance must
    be reviewed separately. ID alignment cannot establish reference correctness.
    """
    split_dir = Path(split_dir)
    files = ["train.csv", "validation.csv", *TEST_SPLITS,
             f"train_unfiltered_{size}.csv", f"train_quality_070_{size}.csv"]
    if experiment not in {"E1", "E2", "E3"}:
        raise ValueError("Unknown experiment")
    condition_files = files[-2:]
    if experiment == "E3":
        condition_files = condition_files + [f"train_quality_080_{size}.csv"]
        files.append(condition_files[-1])
    manifest_path, baseline_zip = Path(manifest_path), Path(baseline_zip)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    expected_hashes = manifest.get("files")
    if not isinstance(expected_hashes, dict) or not all(name in expected_hashes for name in files):
        raise ValueError("Manifest is missing one or more required file hashes")
    paths = {name: split_dir / name for name in files}
    for name, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(f"Required input is missing: {name}")
        if sha256_file(path) != expected_hashes[name]:
            raise ValueError(f"SHA-256 mismatch: {name}")
    if not baseline_zip.is_file():
        raise FileNotFoundError("Required private baseline prediction ZIP is missing")
    baseline_hash = sha256_file(baseline_zip)
    if baseline_hash != manifest.get("baseline_predictions_sha256"):
        raise ValueError("Baseline prediction ZIP SHA-256 mismatch")

    datasets = {name: load_rows(path) for name, path in paths.items()}
    if not baseline_metadata or len(baseline_metadata) != 2 or not flores_archive:
        raise ValueError("Both baseline metadata files and the original FLORES archive are required")
    metadata = [json.loads(Path(path).read_text(encoding="utf-8-sig")) for path in baseline_metadata]
    for model, record in zip(("B1", "B2"), metadata):
        if record.get("experiment_id") != model:
            raise ValueError(f"Unexpected baseline metadata: expected {model}")
        checksums, counts = record["dataset_checksums_sha256"], record["evaluated_sample_counts"]
        for filename, split in TEST_SPLITS.items():
            if len(datasets[filename]) != counts[split]:
                raise ValueError(f"{filename}: count differs from {model} baseline metadata")
            if filename != "test_flores_devtest.csv" and sha256_file(paths[filename]) != checksums[filename]:
                raise ValueError(f"{filename}: hash differs from {model} frozen baseline input")
        if sha256_file(flores_archive) != checksums["flores200_dataset.tar.gz"]:
            raise ValueError(f"FLORES archive hash differs from {model} baseline metadata")

    with tarfile.open(flores_archive, "r:gz") as archive:
        lines = {}
        for language in ("pes_Arab", "kor_Hang"):
            suffix = f"/devtest/{language}.devtest"
            matches = [item for item in archive.getmembers() if item.isfile() and item.name.endswith(suffix)]
            if len(matches) != 1:
                raise ValueError(f"FLORES archive missing or duplicates {language} devtest")
            with archive.extractfile(matches[0]) as stream:
                lines[language] = stream.read().decode("utf-8").splitlines()
    fa, ko = lines["pes_Arab"], lines["kor_Hang"]
    if len(fa) != len(ko) or len(fa) != len(datasets["test_flores_devtest.csv"]):
        raise ValueError("FLORES sentence counts do not match")
    expected_flores = {f"FLORES200_devtest_{i:08d}": (source, target)
                       for i, (source, target) in enumerate(zip(fa, ko))}
    if any(expected_flores.get(row["sample_id"]) != (row["source"], row["target"])
           for row in datasets["test_flores_devtest.csv"]):
        raise ValueError("FLORES IDs or source/reference text do not match the original archive")
    parent = {row["sample_id"]: row for row in datasets["train.csv"]}
    eval_names = ["validation.csv", *TEST_SPLITS]
    for name in condition_files:
        rows = datasets[name]
        if len(rows) != size or dict(Counter(row["corpus"] for row in rows)) != corpus_counts:
            raise ValueError(f"{name}: wrong row count or corpus quotas")
        for row in rows:
            parent_row = parent.get(row["sample_id"])
            if parent_row is None or any(row[field] != parent_row[field] for field in FIELDS):
                raise ValueError(f"{name}: row does not match the parent training pool")
        keys = [pair_key(row) for row in rows]
        if len(keys) != len(set(keys)):
            raise ValueError(f"{name}: duplicate normalized training pairs")
        train_ids, train_keys = {row["sample_id"] for row in rows}, set(keys)
        for eval_name in eval_names:
            evaluation = datasets[eval_name]
            if train_ids & {row["sample_id"] for row in evaluation}:
                raise ValueError(f"{name}: sample ID overlap with {eval_name}")
            if train_keys & {pair_key(row) for row in evaluation}:
                raise ValueError(f"{name}: normalized pair overlap with {eval_name}")

    try:
        with ZipFile(baseline_zip) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError("Baseline archive contains duplicate member names")
            for filename, split in TEST_SPLITS.items():
                expected_ids = {row["sample_id"] for row in datasets[filename]}
                for model in ("B1", "B2"):
                    for direction in ("fa_ko", "ko_fa"):
                        name = f"{model}_{direction}_{split}.csv"
                        try:
                            with archive.open(name) as raw:
                                reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
                                if not reader.fieldnames or not {"sample_id", "model_id", "direction"}.issubset(reader.fieldnames):
                                    raise ValueError(f"Baseline file missing columns: {name}")
                                rows = list(reader)
                        except KeyError as error:
                            raise ValueError(f"Baseline file missing: {name}") from error
                        ids = [row["sample_id"] for row in rows]
                        if (len(ids) != len(set(ids)) or set(ids) != expected_ids
                                or any(row["model_id"] != model or row["direction"] != direction for row in rows)):
                            raise ValueError(f"Baseline IDs or metadata mismatch: {name}")
    except BadZipFile as error:
        raise ValueError("Invalid baseline prediction ZIP") from error
    return {
        "manifest_sha256": sha256_file(manifest_path),
        "baseline_predictions_sha256": baseline_hash,
        "baseline_metadata_sha256": [sha256_file(path) for path in baseline_metadata],
        "flores_archive_sha256": sha256_file(flores_archive),
        "files": {name: {"sha256": expected_hashes[name], "rows": len(datasets[name])} for name in files},
        "baseline_id_files_checked": 12,
        "limitations": "Checks frozen test inputs and normalized pairs, not all near duplicates, translation correctness, licenses or pretrained-model contamination.",
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/training.json")
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--data-manifest", required=True)
    parser.add_argument("--baseline-predictions", required=True)
    parser.add_argument("--flores-archive", required=True)
    parser.add_argument("--baseline-b1-metadata", default="results/baselines/B1_metadata.json")
    parser.add_argument("--baseline-b2-metadata", default="results/baselines/B2_metadata.json")
    parser.add_argument("--experiment", choices=("E1", "E2", "E3"), default="E1")
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))["training"]
    result = run_preflight(Path(args.data_root) / "processed" / "standard",
                           args.data_manifest, args.baseline_predictions,
                           config["pairs_per_condition"], config["corpus_counts"], args.experiment,
                           [args.baseline_b1_metadata, args.baseline_b2_metadata], args.flores_archive)
    print(json.dumps(result, indent=2))
