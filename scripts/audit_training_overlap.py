"""Audit normalized train/evaluation pair overlap without emitting sentence text."""

import argparse
import csv
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path


CONDITIONS = {
    "E1": "train_unfiltered_{size}.csv",
    "E2": "train_quality_070_{size}.csv",
    "E3": "train_quality_080_{size}.csv",
}
EVALUATION_FILES = (
    "validation.csv",
    "test_in_domain.csv",
    "test_cross_domain.csv",
    "test_flores_devtest.csv",
)


def normalize_for_overlap(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = "".join(
        char for char in text
        if not unicodedata.category(char).startswith("P")
    )
    return " ".join(text.split())


def pair_key(row):
    return normalize_for_overlap(row["source"]), normalize_for_overlap(row["target"])


def load_csv(path):
    with Path(path).open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def audit(data_root, mode, size):
    split_dir = Path(data_root) / "processed" / mode
    result = {"mode": mode, "training_size": size, "conditions": {}, "evaluation_files": {}}
    evaluations = {}
    for filename in EVALUATION_FILES:
        path = split_dir / filename
        if path.exists():
            rows = load_csv(path)
            evaluations[filename] = rows
            result["evaluation_files"][filename] = {
                "count": len(rows), "sha256": digest(path),
            }
        else:
            result["evaluation_files"][filename] = {"status": "missing"}

    for condition, pattern in CONDITIONS.items():
        path = split_dir / pattern.format(size=size)
        if not path.exists():
            result["conditions"][condition] = {"status": "missing", "path": str(path)}
            continue
        train = load_csv(path)
        train_keys = {pair_key(row): row for row in train}
        train_sources = {normalize_for_overlap(row["source"]): row for row in train}
        train_targets = {normalize_for_overlap(row["target"]): row for row in train}
        checks = {}
        for name, rows in evaluations.items():
            overlaps = [
                {"train_sample_id": train_keys[pair_key(row)]["sample_id"],
                 "evaluation_sample_id": row["sample_id"]}
                for row in rows if pair_key(row) in train_keys
            ]
            source_overlaps = [
                {"train_sample_id": train_sources[normalize_for_overlap(row["source"])]["sample_id"],
                 "evaluation_sample_id": row["sample_id"]}
                for row in rows if normalize_for_overlap(row["source"]) in train_sources
            ]
            target_overlaps = [
                {"train_sample_id": train_targets[normalize_for_overlap(row["target"])]["sample_id"],
                 "evaluation_sample_id": row["sample_id"]}
                for row in rows if normalize_for_overlap(row["target"]) in train_targets
            ]
            checks[name] = {
                "overlap_count": len(overlaps), "overlap_ids": overlaps,
                "source_overlap_count": len(source_overlaps), "source_overlap_ids": source_overlaps,
                "target_overlap_count": len(target_overlaps), "target_overlap_ids": target_overlaps,
            }
        result["conditions"][condition] = {
            "status": "audited",
            "count": len(train),
            "sha256": digest(path),
            "corpus_counts": dict(Counter(row.get("corpus", "") for row in train)),
            "duplicate_normalized_pairs": len(train) - len(train_keys),
            "evaluation_overlap": checks,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", default="data")
    parser.add_argument("--mode", choices=("smoke", "standard"), default="smoke")
    parser.add_argument("--training-size", type=int, help="Defaults to 5000 for standard, 50 for smoke")
    parser.add_argument("--output", default="data/audits/training_overlap_audit.json")
    args = parser.parse_args()
    if args.training_size is None:
        args.training_size = 5000 if args.mode == "standard" else 50
    report = audit(args.data_root, args.mode, args.training_size)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {output}")
    for condition, item in report["conditions"].items():
        if item.get("status") != "audited":
            print(f"{condition}: {item['status']}")
            continue
        total = sum(x["overlap_count"] for x in item["evaluation_overlap"].values())
        print(f"{condition}: {item['count']} pairs, {total} train/evaluation overlaps")
    if args.mode == "standard":
        missing_eval = any(item.get("status") == "missing" for item in report["evaluation_files"].values())
        invalid = missing_eval
        for condition in ("E1", "E2"):
            item = report["conditions"][condition]
            if item.get("status") != "audited":
                invalid = True
                continue
            if item["count"] != args.training_size or item["duplicate_normalized_pairs"]:
                invalid = True
            if any(check["overlap_count"] for check in item["evaluation_overlap"].values()):
                invalid = True
        if invalid:
            raise SystemExit("Standard overlap audit failed: missing, duplicate, wrong-size or overlapping input")


if __name__ == "__main__":
    main()
