"""Assemble the four-system lexical evaluation tables from private inputs.

Rebuilds, from frozen references and saved predictions:

- quality/four_system_automatic_metrics.csv     (24 corpus BLEU / chrF++ rows)
- statistics/four_system_primary_statistical_results.csv
  (paired bootstrap CIs, approximate randomization p-values and strict
  Holm correction for the planned hypothesis families)
- statistics/four_system_statistical_family_summary.csv
- input_manifest.json (SHA-256 of every input, config and this script)

It uses only the functions in scripts/evaluate.py, with the settings in the
evaluation config, so every number comes from the same engine as the
single-file `evaluate.py score` / `compare` commands.

Inputs are restricted research data. Point --references-dir and
--predictions-dir at private copies, write --output-dir outside the public
repository, and review the aggregate output before publishing anything.
The output contains no sentences.

Expected file names:
    references-dir/test_<split>.csv               (sample_id, source, target, corpus, pair_id)
    predictions-dir/<SYSTEM>_<direction>_<split>.csv
        (sample_id, model_id, direction, prediction, latency_ms)

Not covered: LaBSE semantic metrics, sensitivity analyses, speed tables,
reviewer-preference tables and figures.
"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import evaluate as ev  # noqa: E402

SYSTEM_ORDER = ("B1", "B2", "E1", "E2")
SPLIT_ORDER = ("in_domain", "cross_domain", "flores_devtest")
METRIC_BY_FAMILY_SUFFIX = {"bleu": "BLEU", "chrf_pp": "chrF++"}


def parse_hypothesis(hypothesis_id):
    family, comparison, direction, split = hypothesis_id.split("__")
    first, second = comparison.split("-")
    suffix = family.split("_", 1)[1]
    return {
        "hypothesis_id": hypothesis_id,
        "family": family,
        "comparison": comparison,
        "first_system": first,
        "second_system": second,
        "direction": direction,
        "split": split,
        "metric": METRIC_BY_FAMILY_SUFFIX[suffix],
    }


def compare_tables(new_path, published_path, keys, tolerance):
    """Compare two CSVs row by row on shared columns."""

    new = pd.read_csv(new_path, dtype=str, keep_default_na=False)
    old = pd.read_csv(published_path, dtype=str, keep_default_na=False)
    if len(new) != len(old):
        return {"rows_new": len(new), "rows_published": len(old), "mismatches": ["row count"]}
    merged = new.merge(old, on=list(keys), suffixes=("_new", "_pub"), validate="one_to_one")
    if len(merged) != len(old):
        return {"rows_new": len(new), "rows_published": len(old), "mismatches": ["key alignment"]}
    shared = [c for c in old.columns if c in new.columns and c not in keys]
    mismatches = []
    for column in shared:
        for _, row in merged.iterrows():
            a, b = row[column + "_new"], row[column + "_pub"]
            if a == b:
                continue
            try:
                fa, fb = float(a), float(b)
                if (math.isnan(fa) and math.isnan(fb)) or abs(fa - fb) <= tolerance:
                    continue
            except ValueError:
                pass
            mismatches.append(f"{column} @ {'/'.join(row[k] for k in keys)}: {a} != {b}")
    return {
        "rows_new": len(new),
        "rows_published": len(old),
        "columns_compared": len(shared),
        "cells_compared": len(shared) * len(old),
        "mismatches": mismatches,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--membership", type=Path, default=Path("configs/statistical_family_membership.json"))
    parser.add_argument("--families", default="mandatory_bleu,mandatory_chrf_pp",
                        help="Comma-separated hypothesis families to test and correct.")
    parser.add_argument("--references-dir", type=Path, required=True)
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--compare-to", type=Path,
                        help="Optional published results/evaluation folder to diff against.")
    parser.add_argument("--tolerance", type=float, default=1e-9)
    args = parser.parse_args(argv)

    config = ev.load_config(args.config)
    membership = json.loads(args.membership.read_text(encoding="utf-8"))
    families = [f.strip() for f in args.families.split(",") if f.strip()]

    if args.output_dir.exists():
        parser.error("--output-dir must not exist yet.")
    (args.output_dir / "quality").mkdir(parents=True)
    (args.output_dir / "statistics").mkdir()

    manifest = {
        "config_sha256": ev.sha256_file(args.config),
        "membership_sha256": ev.sha256_file(args.membership),
        "assemble_script_sha256": ev.sha256_file(Path(__file__)),
        "evaluate_script_sha256": ev.sha256_file(Path(ev.__file__)),
        "references": {},
        "predictions": {},
        "families": families,
    }

    aligned = {}
    metrics_rows = []
    for system in SYSTEM_ORDER:
        if system not in config["systems"]:
            continue
        for direction in ev.DIRECTIONS:
            for split in SPLIT_ORDER:
                expected = int(config["splits"][split])
                ref_path = args.references_dir / f"test_{split}.csv"
                pred_path = args.predictions_dir / f"{system}_{direction}_{split}.csv"
                manifest["references"][ref_path.name] = ev.sha256_file(ref_path)
                manifest["predictions"][pred_path.name] = ev.sha256_file(pred_path)
                references = ev.load_reference_csv(ref_path, expected)
                predictions = ev.load_prediction_csv(pred_path, system, direction, expected)
                frame = ev.align_predictions(predictions, references, system, direction, expected)
                aligned[(system, direction, split)] = frame
                scores = ev.calculate_corpus_metrics(frame, direction, config)
                metrics_rows.append({"system": system, "direction": direction, "split": split, **scores})
                print(f"scored {system} {direction} {split}: BLEU {scores['bleu']:.2f} chrF++ {scores['chrf_pp']:.2f}", flush=True)

    metrics_path = args.output_dir / "quality" / "four_system_automatic_metrics.csv"
    pd.DataFrame(metrics_rows).to_csv(metrics_path, index=False)

    settings = config["statistics"]
    prepared = {}

    def stats_for(system, direction, split, metric):
        key = (system, direction, split, metric)
        if key not in prepared:
            prepared[key] = ev.prepare_metric_statistics(aligned[(system, direction, split)], metric, direction, config)
        return prepared[key]

    rows = []
    for family in families:
        for hypothesis_id in membership["family_membership"][family]:
            h = parse_hypothesis(hypothesis_id)
            first = stats_for(h["first_system"], h["direction"], h["split"], h["metric"])
            second = stats_for(h["second_system"], h["direction"], h["split"], h["metric"])
            boot = ev.paired_bootstrap(first, second, iterations=settings["bootstrap_iterations"],
                                       seed=config["seed"], confidence_level=settings["confidence_level"])
            rand = ev.paired_approximate_randomization(first, second, iterations=settings["randomization_iterations"],
                                                      seed=config["seed"])
            row = dict(boot)
            row.update({k: rand[k] for k in ("p_value", "extreme_count", "alternative", "p_value_correction")})
            row.update(h)
            row["p_value_raw"] = rand["p_value"]
            rows.append(row)
            print(f"tested {hypothesis_id}: diff {boot['observed_difference']:+.2f} p {rand['p_value']:.4f}", flush=True)

    corrected = ev.apply_strict_holm_correction(pd.DataFrame(rows), membership, p_column="p_value_raw")
    results_path = args.output_dir / "statistics" / "four_system_primary_statistical_results.csv"
    corrected.to_csv(results_path, index=False)

    summary = []
    for family in families:
        part = corrected[corrected["family"] == family]
        summary.append({
            "metric": family.split("_", 1)[1],
            "hypotheses": len(part),
            "raw_significant": int((part["p_value_raw"] < membership.get("alpha", 0.05)).sum()),
            "holm_significant": int(part["reject_holm"].astype(bool).sum()),
            "holm_nonsignificant": int((~part["reject_holm"].astype(bool)).sum()),
        })
    summary_path = args.output_dir / "statistics" / "four_system_statistical_family_summary.csv"
    pd.DataFrame(summary).to_csv(summary_path, index=False)

    (args.output_dir / "input_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    if args.compare_to:
        report = {
            "automatic_metrics": compare_tables(
                metrics_path, args.compare_to / "quality" / "four_system_automatic_metrics.csv",
                ("system", "direction", "split"), args.tolerance),
            "primary_statistics": compare_tables(
                results_path, args.compare_to / "statistics" / "four_system_primary_statistical_results.csv",
                ("hypothesis_id",), args.tolerance),
            "family_summary": compare_tables(
                summary_path, args.compare_to / "statistics" / "four_system_statistical_family_summary.csv",
                ("metric",), args.tolerance),
            "tolerance": args.tolerance,
        }
        (args.output_dir / "comparison_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        for name, part in report.items():
            if isinstance(part, dict):
                print(f"{name}: {part.get('cells_compared', 0)} cells compared, {len(part['mismatches'])} mismatches", flush=True)
                for line in part["mismatches"][:10]:
                    print("   ", line)
        if any(part["mismatches"] for part in report.values() if isinstance(part, dict)):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
