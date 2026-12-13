# RC3 bidirectional LoRA training run

E1 and E2 were trained on 12–13 December 2026 and their predictions generated locally. This is an aggregate execution record, not a final test evaluation. Sentence-level inputs, predictions, per-item IDs, reviewer data and model checkpoints are private and must not be committed.

## Configuration and provenance

- Base: `facebook/nllb-200-distilled-600M`, pinned revision `f8d333a098d19b4fd9a8b18f94170487ad3f821d`. A locally cached weight file was checked against the model's LFS SHA-256 before training. Both experiments initialized independently from this base.
- Training checkout: `2ad3d97`, with a locally verified RC3 manifest and frozen evaluation files. This manifest was independently checked locally but was not represented as a separate team-approved manifest. Tasneem's reconciliation retained three training-side template cases; two corresponding test items are subject to a separate sensitivity analysis, while the full frozen test remains primary.
- E1 and E2 each used 5,000 sentence pairs (3,000 CCMatrix, 2,000 MultiCCAligned), expanded into 10,000 directional examples. E1 has no semantic threshold; E2 uses the prepared ≥0.70 threshold. Equal sentence counts do not imply equal token counts or identical samples.
- Both used seed 42, three epochs, LoRA on q/v projections (rank 8, alpha 16, dropout 0.05), learning rate 2e-5, batch size 2, accumulation 8, gradient checkpointing, FP16, and 128-token training source and target limits. Hardware: NVIDIA GeForce RTX 5070 Laptop GPU. PyTorch `2.9.1+cu128`, transformers `5.24.1`, PEFT `0.22.0`, sacreBLEU `2.5.1`.
- Selection: the highest arithmetic mean of both directional validation corpus chrF++ scores, using unrounded values; keep the earlier epoch for an exact tie. Saleh confirmed this while E1 was running. Test data did not select checkpoints.

## Validation and training status

| Experiment | Epoch | fa→ko chrF++ | ko→fa chrF++ | Macro chrF++ | Selection |
|---|---:|---:|---:|---:|---|
| E1 | 1 | 34.30 | 44.66 | 39.48 | selected |
| E1 | 2 | 34.16 | 44.27 | 39.21 | |
| E1 | 3 | 34.28 | 44.31 | 39.30 | |
| E2 | 1 | 34.40 | 44.56 | 39.48 | |
| E2 | 2 | 34.40 | 44.50 | 39.45 | |
| E2 | 3 | 34.56 | 44.59 | 39.57 | selected |

All numbers in this table are rounded *validation* scores. Both jobs exited successfully after three epochs, and each reported changed trainable-parameter probes. Training time recorded by the scripts was about 126 minutes for E1 and 107 minutes for E2; these values include per-epoch validation and do not establish inference speed. Neither condition was replicated across multiple random seeds. E3 was not run.

## Predictions and limitations

For each experiment, predictions cover both directions on the 1,551-pair in-domain set, the 500-pair WikiMatrix set, and the 1,012-pair FLORES devtest set. All 12 files passed expected-ID coverage and duplicate checks against B1 and B2; no prediction execution failures were reported. The model generated 11 whitespace-only outputs in E1 and 3 in E2. These remain in the prediction files and must be included as model outputs in primary metrics. E1's original reports checked zero-length output only and missed these; a separate private audit records them. The reporting condition was corrected before E2, without changing decoding. Generation-limit flags indicate reaching the configured budget, not proof of truncation.

Prediction settings included beam 4, max input 512 and max new tokens 128. The fine-tuned predictions ran on RTX 5070 in FP32 with batch size 4; historical B1/B2 predictions used T4 FP16 with batch size 16. Therefore the recorded latencies are not a controlled speed comparison, and differing precision is also a limitation for interpreting quality comparisons. A separate matched-hardware, matched-precision and matched-batch measurement including both pivot legs has since been completed on a subset; see [the benchmark record](matched_speed_benchmark.md) and its limitations.

E1/E2 test metrics, paired uncertainty and Holm-corrected comparisons are now in [results/evaluation](../results/evaluation/README.md). LLM judging and human calibration cover B1 vs B2 only. Do not infer test performance or global superiority from validation scores. The locally recorded academic research decision is conditional: source-rights clearance and redistribution or external-service permissions remain unresolved, and no dataset or checkpoint license clearance is asserted by this run.
