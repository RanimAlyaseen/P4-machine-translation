# RC3 training and evaluation handoff

**Status: E1/E2 training and predictions completed.** Owner of E1/E2 training and prediction: Raneem. Owner of quantitative evaluation, LLM judging and agreement: Saleh. Azza coordinates reviewers and linguistic analysis. The private checkpoints and predictions exist; test-set metrics and a matched timing comparison remain pending. See [the RC3 run record](rc3_training_run_results.md) for the actual execution and limitations. No positive result is assumed.

The steps below were prepared before execution and remain useful for reproducing a future run. The original E1/E2 training was executed from commit `2ad3d97`; subsequent prediction diagnostics changed. Record the exact checkout and environment for every future run. Private paths below are examples on Raneem's computer, not shared locations.

## Reproduction decisions and checks before training

1. Reconcile the three earlier source-near training candidates with Tasneem's private RC3 decisions. Record the outcome; preserve frozen test and validation data. A similarity flag is not proof of a duplicate.
2. Confirm permitted use and storage under the team and institution's process. RC3 documentation says formal redistribution clearance is unresolved; it does not by itself decide every internal training use. Do not upload sentence-level data, IDs, predictions, mapping, checkpoints or private reports to GitHub.
3. Review RC3 files and their hashes against Tasneem's release, including E1/E2 corrections and unchanged evaluation files. Re-run the preflight described below on the agreed final version. The local exploratory manifest named `NOT_TEAM_APPROVED` is not a sign-off.
4. Use the checkpoint rule confirmed by Saleh: highest **macro-average of the two direction-specific validation corpus chrF++ scores** at each epoch; earliest epoch wins an exact tie. This is a single shared bidirectional checkpoint selected using validation only. Keep the exact same rule for E1 and E2. Do not tune on test sets.
5. Agree method and settings for E1/E2: same pinned NLLB base revision `f8d333a098d19b4fd9a8b18f94170487ad3f821d`; independently initialized LoRA q/v projections, rank 8, alpha 16, dropout 0.05; seed 42; 5,000 pairs each, 3,000 CCMatrix / 2,000 MultiCCAligned, both directions; epochs 3, batch 2, accumulation 8, learning rate 2e-5, 128-token train source/target limits, gradient checkpointing and FP16 on CUDA, unless a documented team decision changes them consistently. Equal pair counts do not equal equal token budgets or identical samples.
6. Make an approved, private configuration copy. The current checked-in `configs/training.json` still calls the release `RC2-corrected-team-approved` and has pending status fields; update the release label to RC3 and record real decisions in that private copy only after they occur. Never mark `agreement_status`, `legal_clearance_status`, or `checkpoint_selection.agreement_status` approved as a way to bypass unresolved decisions. Preserve the configuration and evidence with run metadata.
7. Confirm the pinned base/tokenizer can be loaded in the execution environment, storage is sufficient and the GPU has adequate free memory. The 120–121-token synthetic FP16 test and the subsequent E1/E2 full runs completed on the RTX 5070; other settings or environments may behave differently. Standard resume is disabled; an interrupted run must restart in a fresh directory unless a separately reviewed resume fix is implemented.

## Private inputs and setup

The approved `DATA_ROOT` must contain the seven RC3 training/validation/in-domain/WikiMatrix CSVs at `processed/standard/` and the derived `test_flores_devtest.csv` whose IDs and texts match Person 2's original FLORES archive. Provide the reviewed manifest in the format in `docs/standard_training_preflight.md`, the original `baselines_predictions_PRIVATE.zip`, the original `flores200_dataset.tar.gz`, and the tracked B1/B2 metadata. The reviewed manifest must reflect an independently confirmed release; matching self-declared hashes alone is not approval.

The PowerShell examples use placeholders that must be replaced by actual **private, approved** paths. Run from the root of the reviewed checkout. Verify each command's result and `$LASTEXITCODE`; never overwrite a previous run. The checked-in `configs/persian_korean_config.json` is the prediction configuration; verify its decode fields and base-model revision before use. Model/tokenizer downloads and a compatible CUDA PyTorch environment are required.

```powershell
$p4Python = 'C:/PRIVATE/path/to/gpu-env/Scripts/python.exe'
$p4Data = 'C:/PRIVATE/path/to/rc3-data-root'
$p4Manifest = 'C:/PRIVATE/path/to/reviewed-rc3-hash-manifest.json'
$p4Baselines = 'C:/PRIVATE/path/to/baselines_predictions_PRIVATE.zip'
$p4Flores = 'C:/PRIVATE/path/to/flores200_dataset.tar.gz'
$p4TrainConfig = 'C:/PRIVATE/path/to/reviewed-rc3-training-config.json'
$p4PredictConfig = 'configs/persian_korean_config.json'
$p4RunRoot = 'C:/PRIVATE/path/to/NEW-rc3-run-folder'

# Do not proceed if any prerequisite is missing or the run folder already exists.
foreach ($p4Path in @($p4Python, $p4Data, $p4Manifest, $p4Baselines, $p4Flores, $p4TrainConfig, $p4PredictConfig)) {
    if (-not (Test-Path -LiteralPath $p4Path)) { throw "Missing prerequisite: $p4Path" }
}
if (Test-Path -LiteralPath $p4RunRoot) { throw 'Choose a fresh private run folder.' }
New-Item -ItemType Directory -Path $p4RunRoot | Out-Null
git rev-parse HEAD
git status --short
& $p4Python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Environment dependency check failed.' }
& $p4Python -c "import torch; assert torch.cuda.is_available(), 'CUDA is unavailable'; print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0))"
if ($LASTEXITCODE -ne 0) { throw 'GPU check failed; do not silently train on CPU.' }
& $p4Python scripts/training_preflight.py --config $p4TrainConfig --data-root $p4Data `
  --data-manifest $p4Manifest --baseline-predictions $p4Baselines `
  --flores-archive $p4Flores --experiment E1 2>&1 | Tee-Object -FilePath (Join-Path $p4RunRoot 'preflight.log')
if ($LASTEXITCODE -ne 0) { throw 'Preflight failed; do not train.' }
```

Keep the preflight report, exact file hashes, source code and environment details privately. The checker validates both E1 and E2, frozen test file hashes, FLORES IDs/text against the original archive and 12 baseline ID sets. It does not establish the meaning of references, every near duplicate, data permissions or manifest authorization. Its aggregate output should be saved alongside a separate dated decision record; source/ID-level audit details remain private.

## Training commands after all gates are satisfied

Use one new output root, unchanged settings and separate runs initialized from the base. The script checks both conditions again before each standard run. The following commands do not resume checkpoints:

```powershell
foreach ($p4Experiment in @('E1', 'E2')) {
    & $p4Python -u scripts/fine_tune_bidirectional.py --config $p4TrainConfig `
      --experiment $p4Experiment --mode standard --data-root $p4Data `
      --data-manifest $p4Manifest --baseline-predictions $p4Baselines `
      --flores-archive $p4Flores --output-dir (Join-Path $p4RunRoot 'checkpoints') 2>&1 |
      Tee-Object -FilePath (Join-Path $p4RunRoot "$p4Experiment-training.log")
    if ($LASTEXITCODE -ne 0) { throw "$p4Experiment failed; stop and preserve the logs." }
}
```

Capture console logs privately, including failures. For each experiment preserve `training_config.json`, `training_history.json`, `run_summary.json`, `best_epoch.json`, `checkpoint_manifest.json`, selected adapter/tokenizer under `best/`, software versions, GPU model, actual training duration and peak memory, number of optimizer updates, seed, data hashes and exact commit. `training_history.json` contains validation IDs and must remain private. The current training script logs validation loss and chrF++, not validation BLEU; do not claim a validation BLEU curve exists without producing it separately. The E1 and E2 selected checkpoints were loaded in fresh prediction processes to produce the test files. Keep these private records for reproducing and auditing the completed runs.

## Final prediction commands after training

The following produces six private files per model: three test sets, each in both directions. Input length 512 comes from the checked prediction config. Beam 4, max new tokens 128, no sampling and length penalty 1.0 match the baseline decode policy. This script currently uses FP32 and batch size 4; log these settings and treat timing separately.

```powershell
foreach ($p4Experiment in @('E1', 'E2')) {
    $p4Checkpoint = Join-Path $p4RunRoot "checkpoints/${p4Experiment}_standard_bidirectional/best"
    if (-not (Test-Path -LiteralPath $p4Checkpoint)) { throw "Missing checkpoint: $p4Checkpoint" }
    & $p4Python -u scripts/predict.py --checkpoint $p4Checkpoint --config $p4PredictConfig `
      --data-root $p4Data --mode standard --experiment $p4Experiment --direction both `
      --splits 'test_in_domain,test_cross_domain,test_flores_devtest' `
      --num-beams 4 --max-new-tokens 128 --batch-size 4 `
      --output-dir (Join-Path $p4RunRoot "predictions/$p4Experiment") 2>&1 |
      Tee-Object -FilePath (Join-Path $p4RunRoot "$p4Experiment-prediction.log")
    if ($LASTEXITCODE -ne 0) { throw "$p4Experiment prediction failed; stop and preserve the logs." }
}
```

For each model expect 1,551 in-domain, 500 WikiMatrix and 1,012 FLORES items **per direction**: 3,063 per direction and 6,126 predictions per model. Check exact matching IDs, duplicates, blanks, failures, input truncation and generation-limit candidate IDs from the private JSON reports before handing results over. A generation-limit flag is not proof of truncated output. Retry failures are recorded; do not discard or silently impute them. Save output-file SHA-256 values and compare against the manifest sent to Saleh. A successful process exit alone does not guarantee every item completed; inspect all reports.

## Private delivery to Saleh

- Six E1 and six E2 prediction CSVs, with `sample_id,model_id,direction,prediction,latency_ms`, and their corresponding private JSON reports. No pivot English is produced by direct E1/E2; Person 2's B2 archive contains its English intermediate.
- A private manifest listing filename, SHA-256, model, direction, split, row count, failure/empty count, code commit, checkpoint hash and RC3 evaluation input hash. Supply configuration, checkpoint selection, hardware, software versions and run logs/metadata; share checkpoint files only where permitted and needed.
- Confirm that E1/E2 are the same test IDs and target references as B1/B2, preserving failures. Person 4 evaluates BLEU, chrF++, semantic score, paired confidence intervals, paired significance tests and the predeclared Holm family by direction and test set. Include the two overlength WikiMatrix pairs and report actual input/generation-limit flags; the 128-token training cutoff is not automatically the 512-token inference cutoff.
- Person 4 should evaluate E1 vs E2; E1/E2 vs B1; E1/E2 vs B2; and B1 vs B2 on matched items, subject to the agreed statistical plan. Do not conclude equivalence from nonsignificance or infer a world-best system.

## Timing decision for Saleh

Person 2's original quality runs used a T4, FP16, batch 16 and CUDA-synchronized generation timing. The current E1/E2 prediction script uses FP32, batch 4, no warm-up and no explicit CUDA synchronization; its recorded `latency_ms` is amortized batch generation time and is **not directly comparable** to those baseline numbers. The B2 pivot needs both legs included. Do not present those historical and new numbers as a controlled speed comparison.

Proposed procedure: agree a separate benchmark using the same hardware, dtype, software, test items/order, batch size, warm-up, decoding and synchronization boundaries for B1, B2, E1 and E2; report generation-only time and end-to-end time separately, include both pivot legs, repeat where feasible and state variability. If this cannot be run consistently on the available hardware or time, report the measurements descriptively with their differences and do not infer a controlled speed advantage. A matched sampled-input benchmark has since been completed; see [its method and limitations](matched_speed_benchmark.md). Its results must not be mixed with the historical timing logs.
