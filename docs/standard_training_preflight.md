# Standard E1/E2 training preflight

The preflight does not itself approve data, checkpoint selection or legal clearance. Standard training requires a documented decision. The run owner can explicitly record conditional private academic use with unresolved source rights and a locally selected validation rule without claiming formal clearance or teammate approval; this does not grant distribution or external-processing rights. The original pending settings remain blocked. Do not change the frozen evaluation sets or upload private data, manifests or prediction files.

## Required private inputs

Place the team-reviewed files under `DATA_ROOT/processed/standard/`:

- `train.csv` (the corrected parent pool)
- `train_unfiltered_5000.csv` and `train_quality_070_5000.csv`
- `validation.csv`, `test_in_domain.csv`, `test_cross_domain.csv`, `test_flores_devtest.csv`
- For E3 only, `train_quality_080_5000.csv` is also required.

The FLORES CSV must use the same item IDs, source and reference texts as Person 2's evaluation. Supply the original `flores200_dataset.tar.gz` archive as well. The team must supply and review the corrected version and its change log. Each CSV needs `sample_id`, `source`, `target`, `corpus` and `pair_id` columns. Data permissions remain a team decision.

Provide a private team-reviewed JSON manifest and the original private B1/B2 predictions ZIP. The manifest format below uses placeholders: replace each value with the independently verified full lowercase SHA-256. Include the E3 entry only when running E3. Do not invent a hash or mark approval merely because the file matches a self-created hash.

```json
{
  "files": {
    "train.csv": "<sha256>",
    "train_unfiltered_5000.csv": "<sha256>",
    "train_quality_070_5000.csv": "<sha256>",
    "validation.csv": "<sha256>",
    "test_in_domain.csv": "<sha256>",
    "test_cross_domain.csv": "<sha256>",
    "test_flores_devtest.csv": "<sha256>"
  },
  "baseline_predictions_sha256": "<sha256>"
}
```

## Standalone check

This command checks data without approving or running training:

```powershell
python scripts/training_preflight.py --config configs/training.json `
  --data-root C:/private/data `
  --data-manifest C:/private/reviewed_manifest.json `
  --baseline-predictions C:/private/baselines_predictions_PRIVATE.zip `
  --flores-archive C:/private/flores200_dataset.tar.gz `
  --experiment E1
```

The check verifies hashes, nonempty required text, unique IDs, exact E1/E2 pair counts and corpus quotas, parent-row content, duplicate normalized training pairs, training-to-validation/test ID and normalized-pair overlap, and exact B1/B2 baseline ID coverage and model/direction labels for all 12 files. It compares the two RC2 test CSV hashes and the FLORES archive hash against both baseline metadata files, and matches every FLORES CSV ID and text to the archive. It prints only aggregate file hashes/counts. The metadata are expected at `results/baselines/B1_metadata.json` and `B2_metadata.json`; the standalone checker accepts explicit metadata paths. It does **not** establish the manifest's authorization, semantic-filter threshold, translation/reference correctness, near-duplicate absence, pretrained-model contamination, licenses or rights to share. Complete those reviews separately. E3 is checked in addition to E1/E2 only when `--experiment E3` is selected.

`scripts/audit_training_overlap.py --mode standard` now exits nonzero for missing mandatory inputs, invalid sizes, normalized duplicate training pairs or normalized pair overlap for E1/E2. Its output JSON contains per-item IDs and must remain private. It is a complementary audit, not a replacement for this preflight; E3 is optional and its status must be reviewed explicitly.

## Training after documenting the run decisions

Pass the same private paths to `scripts/fine_tune_bidirectional.py` using `--data-manifest`, `--baseline-predictions` and `--flores-archive`. Both E1 and E2 preflights run before either standard experiment loads the model. Record hashes and the actual outputs. For E3 add its hash and file, and choose E3 explicitly.

Standard resume is intentionally disabled: the current checkpoint code does not verify a full run fingerprint or restore all random generator states. Restart interrupted standard runs from the base model until resume is implemented and tested. Smoke mode is unaffected and is not evidence of a completed standard run. Run `python -m unittest discover -s tests -p 'test_training_preflight.py' -v` for synthetic preflight tests.
