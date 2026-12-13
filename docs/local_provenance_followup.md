# Scoped local provenance follow-up

The following checks were performed locally against the existing private training and prediction records. They do not expose sentence-level material, checkpoint files or private reviewer IDs.

- The local FLORES-200 archive's SHA-256 matched the release checksum in the project configuration. The local 1,012-row prediction input CSV matched the extracted Persian and Korean devtest files exactly, line by line, with the expected order and unique sample IDs. A second local preflight CSV was byte-identical. The E1/E2 FLORES prediction reports record the same input hash as those local files. This verifies the local prediction input against the local release; the distinct file used as reference by the historical evaluation has not been independently identified and compared.
- As a further independent numerical check, all eight FLORES conditions (B1, B2, E1 and E2 in both directions) were rescored with the committed evaluation CLI against the verified local reference. All 16 BLEU and chrF++ values matched the published aggregate within 5.4e-15. This is numerical agreement, not proof that the evaluator's original file had the same bytes or contents; LaBSE and the statistical tests were not rerun in this check.
- E1 epoch 1 and E2 epoch 3 are the maxima of their recorded unrounded bidirectional mean validation chrF++ scores. All six prediction reports per condition name that condition's `best` checkpoint directory. The five current files in each directory match the later private provenance record. This is consistent with the selected checkpoints but is not proof of the weights loaded during the original inference: inference-time weight hashes were not recorded.
- The twelve prediction reports' code fingerprints match the recorded E1 and E2 revisions after accounting for line endings. The corresponding `scripts/predict.py` diff changes whether whitespace-only outputs are counted in a diagnostic list; it does not change generation or prediction text. E1's whitespace-only outputs were retained in the evaluation despite the earlier reporting condition.

The numerical evaluation itself remains reconciled within its documented scope. These checks do not establish a full fresh-runtime reproduction, historical inference-time hashes or complete source-rights clearance.

## Subsequent GPU inference verification

The selected E1 epoch-1 and E2 epoch-3 adapters were loaded in a new process in the existing CUDA environment on the RTX 5070 laptop. Base-model, adapter and tokenizer files were hashed before loading; adapter hashes matched the later saved provenance record, and all hashed model files were unchanged after inference. The run used FP32, batch 4, beam 4, source limit 512 and generation limit 128, matching the original E1/E2 prediction settings.

For each frozen split, 12 complete original four-item batch groups were sampled with seed 42, preserving their membership and order. Both directions and both adapters were checked: 48 outputs per condition, 576 total. Every regenerated output exactly matched its saved prediction by sample ID, including whitespace. Private run records retain file hashes, the sample manifest and per-item comparisons. This established current GPU inference reproducibility on those sampled batches.

### Full rerun

A second run, on 14 December 2026, regenerated all 12,252 E1/E2 outputs: both adapters, both directions and all three frozen splits, in the original ordered batch groups, with the same environment and settings. All 12,252 matched the saved predictions exactly by sample ID, including whitespace. Base-model and adapter file hashes were unchanged after inference. It does not reproduce training or retroactively record the original inference-time weight hashes. The verified GPU environment was separate from the clean CPU installation.
