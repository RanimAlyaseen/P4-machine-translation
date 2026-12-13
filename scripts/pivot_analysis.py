"""Exploratory analysis: why does the English pivot (B2) score higher on FLORES?

Post-hoc tests, run after the main results were known. They are evidence for or
against one explanation, not confirmatory results.

Hypothesis: FLORES-200 Persian and Korean are both professional translations of
the same English original. Pivoting through English may reconstruct that
original, which favours B2 against FLORES references but not against web-mined
references.

Test 1  How closely B2's English intermediate matches the FLORES English original
        (corpus chrF++ and BLEU, both directions).
Test 2  Within FLORES, whether B2's advantage over B1 grows with how well the
        English was recovered: B2 - B1 per tercile of sentence-level recovery,
        the top-minus-bottom tercile interaction, and a Spearman correlation,
        raw and with the mean B1/B2 sentence chrF++ partialled out as a
        sentence-difficulty control.
Test 3  On in-domain web text, B2 - B1 separately for CCMatrix and for
        MultiCCAligned (English-aligned) pairs, and their difference.

Outputs (aggregate only, no sentences) go to --output-dir:
    pivot_english_recovery.csv, flores_recovery_terciles.csv,
    flores_recovery_interaction.csv, indomain_by_corpus.csv, run_manifest.json
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import evaluate as ev  # noqa: E402
from sacrebleu.metrics import BLEU, CHRF  # noqa: E402

DIRECTIONS = ("fa_ko", "ko_fa")
METRICS = ("BLEU", "chrF++")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def load_aligned(args, config, system, direction, split):
    expected = int(config["splits"][split])
    refs = ev.load_reference_csv(args.references_dir / f"test_{split}.csv", expected)
    preds = ev.load_prediction_csv(args.predictions_dir / f"{system}_{direction}_{split}.csv", system, direction, expected)
    return ev.align_predictions(preds, refs, system, direction, expected)


def group_stats(metric, frame, index):
    sub = frame.iloc[index]
    return ev.extract_metric_statistics(metric, sub["prediction"].tolist(), sub["reference"].tolist())


def paired_diff_ci(metric, a_stats, b_stats, rng, iterations):
    """Corpus score difference a - b with a paired percentile bootstrap CI."""
    n = len(a_stats)
    obs = ev.score_aggregated_statistics(metric, a_stats.sum(0)) - ev.score_aggregated_statistics(metric, b_stats.sum(0))
    diffs = np.empty(iterations)
    for i in range(iterations):
        w = np.bincount(rng.integers(0, n, n), minlength=n)
        diffs[i] = ev.score_aggregated_statistics(metric, w @ a_stats) - ev.score_aggregated_statistics(metric, w @ b_stats)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return obs, diffs, float(lo), float(hi)


def interaction(obs_hi, diffs_hi, obs_lo, diffs_lo):
    """Difference of two independent-group differences, bootstrap CI and two-sided p."""
    d = diffs_hi - diffs_lo
    lo, hi = np.percentile(d, [2.5, 97.5])
    p = min(1.0, 2 * min((np.sum(d <= 0) + 1) / (len(d) + 1), (np.sum(d >= 0) + 1) / (len(d) + 1)))
    return obs_hi - obs_lo, float(lo), float(hi), float(p)


def rank(x):
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    # average ties
    vals, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=r)
    return (sums / counts)[inv]


def spearman_perm(x, y, rng, iterations, control=None):
    rx, ry = rank(np.asarray(x, float)), rank(np.asarray(y, float))
    if control is not None:
        rc = rank(np.asarray(control, float))
        A = np.column_stack([np.ones_like(rc), rc])
        rx = rx - A @ np.linalg.lstsq(A, rx, rcond=None)[0]
        ry = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
    rx, ry = rx - rx.mean(), ry - ry.mean()
    denom = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    rho = float((rx * ry).sum() / denom)
    extreme = sum(abs((rx * ry[rng.permutation(len(ry))]).sum() / denom) >= abs(rho) for _ in range(iterations))
    return rho, (extreme + 1) / (iterations + 1)


def holm(pvals):
    order = np.argsort(pvals)
    adj = np.empty(len(pvals))
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, (len(pvals) - k) * pvals[i])
        adj[i] = min(1.0, running)
    return adj


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--references-dir", type=Path, required=True)
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--flores-english", type=Path, required=True, help="FLORES-200 eng_Latn.devtest")
    parser.add_argument("--flores-persian", type=Path, required=True, help="FLORES-200 pes_Arab.devtest (alignment check)")
    parser.add_argument("--flores-korean", type=Path, required=True, help="FLORES-200 kor_Hang.devtest (alignment check)")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--iterations", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        parser.error("--output-dir must not exist yet.")
    args.output_dir.mkdir(parents=True)
    config = ev.load_config(args.config)
    rng = np.random.default_rng(args.seed)

    english = args.flores_english.read_text(encoding="utf-8").splitlines()
    persian = args.flores_persian.read_text(encoding="utf-8").splitlines()
    korean = args.flores_korean.read_text(encoding="utf-8").splitlines()
    refs = ev.load_reference_csv(args.references_dir / "test_flores_devtest.csv", 1012)
    eng_by_id, mismatched = {}, 0
    for _, r in refs.iterrows():
        idx = int(r["sample_id"].rsplit("_", 1)[1])
        if persian[idx].strip() != r["source"].strip() or korean[idx].strip() != r["target"].strip():
            mismatched += 1
        eng_by_id[r["sample_id"]] = english[idx]
    if mismatched:
        raise SystemExit(f"FLORES line alignment failed for {mismatched} samples.")

    manifest = {"flores_alignment_checked": len(eng_by_id), "flores_alignment_mismatches": 0,
                "iterations": args.iterations, "seed": args.seed,
                "inputs_sha256": {p.name: ev.sha256_file(p) for p in (args.flores_english, args.flores_persian, args.flores_korean, args.references_dir / "test_flores_devtest.csv", args.references_dir / "test_in_domain.csv")},
                "script_sha256": ev.sha256_file(Path(__file__)), "evaluate_sha256": ev.sha256_file(Path(ev.__file__))}

    en_chrf, en_bleu = CHRF(word_order=2), BLEU()
    recovery_rows, tercile_rows, inter_rows, corpus_rows = [], [], [], []
    inter_p = []

    for direction in DIRECTIONS:
        b1 = load_aligned(args, config, "B1", direction, "flores_devtest")
        b2 = load_aligned(args, config, "B2", direction, "flores_devtest")
        assert list(b1["sample_id"]) == list(b2["sample_id"])
        pivots = b2["pivot_text"].tolist()
        originals = [eng_by_id[s] for s in b2["sample_id"]]

        # Test 1
        sent_rec = np.array([en_chrf.sentence_score(h, [r]).score for h, r in zip(pivots, originals)])
        recovery_rows.append({
            "direction": direction, "n": len(pivots),
            "pivot_english_chrf_pp": en_chrf.corpus_score(pivots, [originals]).score,
            "pivot_english_bleu": en_bleu.corpus_score(pivots, [originals]).score,
            "sentence_chrf_pp_p25": float(np.percentile(sent_rec, 25)),
            "sentence_chrf_pp_median": float(np.median(sent_rec)),
            "sentence_chrf_pp_p75": float(np.percentile(sent_rec, 75)),
            "bleu_signature": str(en_bleu.get_signature()), "chrf_signature": str(en_chrf.get_signature()),
        })

        # Test 2
        cuts = np.percentile(sent_rec, [100 / 3, 200 / 3])
        tercile = np.digitize(sent_rec, cuts)  # 0 low, 1 mid, 2 high
        tgt_chrf = ev.create_metric("chrF++", direction, config)
        s_b1 = np.array([tgt_chrf.sentence_score(h, [r]).score for h, r in zip(b1["prediction"], b1["reference"])])
        s_b2 = np.array([tgt_chrf.sentence_score(h, [r]).score for h, r in zip(b2["prediction"], b2["reference"])])
        for metric_name in METRICS:
            metric = ev.create_metric(metric_name, direction, config)
            store = {}
            for t, label in enumerate(("low", "middle", "high")):
                idx = np.where(tercile == t)[0]
                a, b = group_stats(metric, b2, idx), group_stats(metric, b1, idx)
                obs, diffs, lo, hi = paired_diff_ci(metric, a, b, rng, args.iterations)
                store[label] = (obs, diffs)
                tercile_rows.append({
                    "direction": direction, "metric": metric_name, "recovery_tercile": label, "n": len(idx),
                    "pivot_english_chrf_pp_range": f"{sent_rec[idx].min():.1f}-{sent_rec[idx].max():.1f}",
                    "B1_score": ev.score_aggregated_statistics(metric, b.sum(0)),
                    "B2_score": ev.score_aggregated_statistics(metric, a.sum(0)),
                    "B2_minus_B1": obs, "ci_lower": lo, "ci_upper": hi,
                })
            d, lo, hi, p = interaction(*store["high"], *store["low"])
            inter_rows.append({"test": "flores_high_minus_low_tercile", "direction": direction, "metric": metric_name,
                               "estimate": d, "ci_lower": lo, "ci_upper": hi, "p_value_raw": p})
            inter_p.append(p)
        diff = s_b2 - s_b1
        for label, control in (("spearman_recovery_vs_sentence_gain", None), ("spearman_partial_controlling_mean_sentence_chrf", (s_b1 + s_b2) / 2)):
            rho, p = spearman_perm(sent_rec, diff, rng, args.iterations, control)
            inter_rows.append({"test": label, "direction": direction, "metric": "sentence chrF++",
                               "estimate": rho, "ci_lower": "", "ci_upper": "", "p_value_raw": p})
            inter_p.append(p)

        # Test 3
        i1 = load_aligned(args, config, "B1", direction, "in_domain")
        i2 = load_aligned(args, config, "B2", direction, "in_domain")
        assert list(i1["sample_id"]) == list(i2["sample_id"])
        for metric_name in METRICS:
            metric = ev.create_metric(metric_name, direction, config)
            store = {}
            for corpus in ("CCMatrix", "MultiCCAligned"):
                idx = np.where(i2["corpus"].to_numpy() == corpus)[0]
                a, b = group_stats(metric, i2, idx), group_stats(metric, i1, idx)
                obs, diffs, lo, hi = paired_diff_ci(metric, a, b, rng, args.iterations)
                store[corpus] = (obs, diffs)
                corpus_rows.append({
                    "direction": direction, "metric": metric_name, "corpus": corpus, "n": len(idx),
                    "B1_score": ev.score_aggregated_statistics(metric, b.sum(0)),
                    "B2_score": ev.score_aggregated_statistics(metric, a.sum(0)),
                    "B2_minus_B1": obs, "ci_lower": lo, "ci_upper": hi,
                })
            d, lo, hi, p = interaction(*store["MultiCCAligned"], *store["CCMatrix"])
            inter_rows.append({"test": "indomain_multiccaligned_minus_ccmatrix", "direction": direction, "metric": metric_name,
                               "estimate": d, "ci_lower": lo, "ci_upper": hi, "p_value_raw": p})
            inter_p.append(p)

    adj = holm(np.array(inter_p))
    for row, a in zip(inter_rows, adj):
        row["p_value_holm_within_analysis"] = float(a)
        row["reject_holm"] = bool(a < 0.05)

    out = args.output_dir
    write_csv(out / "pivot_english_recovery.csv", recovery_rows)
    write_csv(out / "flores_recovery_terciles.csv", tercile_rows)
    write_csv(out / "flores_recovery_interaction.csv", inter_rows)
    write_csv(out / "indomain_by_corpus.csv", corpus_rows)
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for row in inter_rows:
        print(f"{row['test']} {row['direction']} {row['metric']}: {row['estimate']:+.3f} p={row['p_value_raw']:.4f} holm={row['p_value_holm_within_analysis']:.4f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
