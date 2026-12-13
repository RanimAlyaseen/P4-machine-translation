from __future__ import annotations

import argparse
import csv
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import PurePosixPath


EXPECTED = {
    "coordinator": {
        "calibration_manifest_PRIVATE.csv",
        "COORDINATOR_ONLY_pair_links_PRIVATE.csv",
        "calibration_source_review_PRIVATE.csv",
        "calibration_target_review_PRIVATE.csv",
        "COORDINATOR_README.txt",
    },
    "reviewer": {
        "README.txt",
        "01_independent_source_gloss.csv",
        "02_blinded_target_comparison.csv",
    },
}
SYSTEM_TERMS = re.compile(r"\b(?:b1|b2|e1|e2|direct|pivot|mapping)\b", re.I)


def read_archive(path: str, kind: str) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if not n.endswith("/")]
        for name in names:
            pure = PurePosixPath(name)
            if pure.is_absolute() or ".." in pure.parts:
                raise ValueError(f"unsafe archive entry in {kind}")
        basenames = [PurePosixPath(n).name for n in names]
        if len(set(basenames)) != len(basenames) or set(basenames) != EXPECTED[kind]:
            raise ValueError(f"unexpected archive contents in {kind}")
        return {PurePosixPath(n).name: archive.read(n) for n in names}


def read_csv(files: dict[str, bytes], name: str) -> list[dict[str, str]]:
    text = files[name].decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text, newline="")))


def ids(rows: list[dict[str, str]], key: str = "review_id") -> set[str]:
    return {row[key] for row in rows}


def unique(rows: list[dict[str, str]], key: str) -> bool:
    values = [row.get(key, "") for row in rows]
    return all(values) and len(values) == len(set(values))


def by_id(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    return {row["review_id"]: row for row in rows}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate-only integrity check for the private Person 5 reviewer packets."
    )
    parser.add_argument("--coordinator-zip", required=True)
    parser.add_argument("--persian-zip", required=True)
    parser.add_argument("--korean-zip", required=True)
    args = parser.parse_args()

    coordinator = read_archive(args.coordinator_zip, "coordinator")
    persian = read_archive(args.persian_zip, "reviewer")
    korean = read_archive(args.korean_zip, "reviewer")
    manifest = read_csv(coordinator, "calibration_manifest_PRIVATE.csv")
    links = read_csv(coordinator, "COORDINATOR_ONLY_pair_links_PRIVATE.csv")
    source = read_csv(coordinator, "calibration_source_review_PRIVATE.csv")
    target = read_csv(coordinator, "calibration_target_review_PRIVATE.csv")
    p_gloss = read_csv(persian, "01_independent_source_gloss.csv")
    p_judge = read_csv(persian, "02_blinded_target_comparison.csv")
    k_gloss = read_csv(korean, "01_independent_source_gloss.csv")
    k_judge = read_csv(korean, "02_blinded_target_comparison.csv")

    checks: dict[str, bool] = {}
    checks["manifest_unique_sample_ids"] = unique(manifest, "sample_id")
    checks["pair_links_unique_sample_ids"] = unique(links, "sample_id")
    checks["coordinator_unique_directional_ids"] = unique(source, "review_id") and unique(target, "review_id")
    checks["reviewer_unique_ids"] = all(unique(rows, "review_id") for rows in (p_gloss, p_judge, k_gloss, k_judge))
    checks["50_underlying_pairs"] = len(manifest) == 50 and len(links) == 50
    checks["expected_split_counts"] = Counter(r["split"] for r in manifest) == {
        "in_domain": 25, "cross_domain": 8, "flores_devtest": 17
    }
    checks["100_rows_each_coordinator_form"] = len(source) == 100 and len(target) == 100
    checks["50_rows_per_reviewer_task"] = all(len(rows) == 50 for rows in (p_gloss, p_judge, k_gloss, k_judge))
    checks["two_directions_each_coordinator_form"] = all(
        Counter(r["direction"] for r in rows) == {"fa_ko": 50, "ko_fa": 50} for rows in (source, target)
    )

    pair_ids = {r["sample_id"] for r in manifest}
    checks["manifest_links_same_sample_ids"] = pair_ids == {r["sample_id"] for r in links}
    fa_ids = {r["fa_ko_review_id"] for r in links}
    ko_ids = {r["ko_fa_review_id"] for r in links}
    checks["pair_links_cover_coordinator_ids"] = fa_ids.isdisjoint(ko_ids) and fa_ids | ko_ids == ids(source) == ids(target)

    p_gl, p_j, k_gl, k_j = map(by_id, (p_gloss, p_judge, k_gloss, k_judge))
    src, tgt = by_id(source), by_id(target)
    manifest_by_sample = {r["sample_id"]: r for r in manifest}
    checks["pair_links_match_manifest_and_directions"] = all(
        row["sample_id"] in manifest_by_sample
        and row["split"] == manifest_by_sample[row["sample_id"]]["split"]
        and src[row["fa_ko_review_id"]]["direction"] == "fa_ko"
        and src[row["ko_fa_review_id"]]["direction"] == "ko_fa"
        and tgt[row["fa_ko_review_id"]]["direction"] == "fa_ko"
        and tgt[row["ko_fa_review_id"]]["direction"] == "ko_fa"
        and src[row["fa_ko_review_id"]]["source"] == src[row["ko_fa_review_id"]]["reference"]
        and src[row["fa_ko_review_id"]]["reference"] == src[row["ko_fa_review_id"]]["source"]
        for row in links
    )
    checks["reviewer_gloss_id_coverage"] = set(p_gl) | set(k_gl) == set(src) and set(p_gl).isdisjoint(k_gl)
    checks["reviewer_judgment_id_coverage"] = set(p_j) | set(k_j) == set(tgt) and set(p_j).isdisjoint(k_j)
    checks["language_direction_assignment"] = (
        all(r["direction"] == "fa_ko" for r in p_gl.values())
        and all(r["direction"] == "ko_fa" for r in p_j.values())
        and all(r["direction"] == "ko_fa" for r in k_gl.values())
        and all(r["direction"] == "fa_ko" for r in k_j.values())
    )

    checks["reviewer_field_parity"] = all(
        p_gl[i][f] == src[i][f] for i in p_gl for f in ("direction", "split", "source")
    ) and all(
        k_gl[i][f] == src[i][f] for i in k_gl for f in ("direction", "split", "source")
    ) and all(
        p_j[i][f] == tgt[i][f] for i in p_j for f in ("direction", "split", "reference", "candidate_A", "candidate_B")
    ) and all(
        k_j[i][f] == tgt[i][f] for i in k_j for f in ("direction", "split", "reference", "candidate_A", "candidate_B")
    )

    candidate_equal = sum(r["candidate_A"] == r["candidate_B"] for r in target)
    checks["six_identical_ab_rows_retained"] = candidate_equal == 6
    checks["no_empty_candidates"] = all(r["candidate_A"].strip() and r["candidate_B"].strip() for r in target)
    checks["reviewer_response_fields_blank"] = all(
        not r[field].strip() for r in p_gloss + k_gloss for field in ("source_english_gloss",)
    ) and all(
        not r[field].strip()
        for r in p_judge + k_judge
        for field in ("preference_A_B_TIE_REVIEW", "candidate_A_error_categories", "candidate_B_error_categories", "reviewer_notes")
    )
    checks["coordinator_reference_fields_blank"] = all(
        not r[field].strip()
        for r in source
        for field in ("source_english_gloss", "reference_english_gloss", "reference_status_VALID_DEFECTIVE_UNCERTAIN", "reference_review_notes")
    )
    reviewer_headers = [
        set(read_csv(persian, "01_independent_source_gloss.csv")[0]),
        set(read_csv(persian, "02_blinded_target_comparison.csv")[0]),
        set(read_csv(korean, "01_independent_source_gloss.csv")[0]),
        set(read_csv(korean, "02_blinded_target_comparison.csv")[0]),
    ]
    checks["no_system_mapping_columns"] = all(
        not any(SYSTEM_TERMS.search(column) for column in headers) for headers in reviewer_headers
    )
    checks["reviewer_archives_separate"] = set(persian) == EXPECTED["reviewer"] and set(korean) == EXPECTED["reviewer"]

    summary = {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "aggregate_counts": {
            "pairs": len(manifest),
            "pairs_by_split": dict(Counter(r["split"] for r in manifest)),
            "directional_rows": len(source),
            "rows_per_language_reviewer_task": 50,
            "identical_A_B_rows": candidate_equal,
        },
        "privacy": "No sentence text, review IDs, mapping, names, or individual answers are printed.",
        "scope_limit": "This verifies packet structure and field parity only; it cannot establish data-sharing permission, reviewer consent, sample selection validity, or translation/reference quality.",
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
