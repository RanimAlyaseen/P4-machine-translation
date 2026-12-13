# Project 4 — experiment-record tables

**Status (13 December 2026):** Final. All test scores, intervals and significance results are filled from [`results/evaluation`](../evaluation/README.md); Person 4 completed the numerical reconciliation on 13 December 2026 (no discrepancies); the `PROVISIONAL_PENDING_RECONCILIATION` value left in the quality CSV's provenance column predates that check. Prediction provenance remains an open limitation. The exact project-brief table template was not found in the course materials, so these tables follow the announcement and the W12 reproducibility checklist.

## 1. Task, data and required routes

| Item | Record |
|---|---|
| Task | Persian ↔ Korean machine translation; direct versus English pivot and two direct fine-tuned conditions |
| Language tags | Persian `pes_Arab`, Korean `kor_Hang`, English pivot `eng_Latn` |
| Base model | `facebook/nllb-200-distilled-600M`; revision `f8d333a098d19b4fd9a8b18f94170487ad3f821d` |
| RC3 training | E1 and E2: 5,000 pairs each; 3,000 CCMatrix + 2,000 MultiCCAligned; two directions yield 10,000 examples per condition |
| Validation | 1,542 bilingual pairs; two directions; checkpoint selection on validation only |
| Frozen test sets | In-domain 1,551 pairs; WikiMatrix cross-domain 500; FLORES-200 devtest 1,012. Run each in both directions |
| Frozen set continuity | RC3 in-domain and WikiMatrix test files match RC2 baseline hashes; derived FLORES texts and IDs checked against original archive |
| Class-sheet entry / pair exclusivity | CONFIRMED on the P4 tab: Ultron lists Persian, Korean (bidirectional), and CCMatrix/MultiCCAligned/WikiMatrix/FLORES-200. No other visible P4 row lists the same pair as of this check. |
| Data source rights | Restricted research use; no sentences or predictions are published. FLORES-200 and WikiMatrix (CC BY-SA 4.0) were cleared for external LLM evaluation with attribution; CCMatrix and MultiCCAligned stay excluded from any external service. |

## 2. Systems and inference settings

| System | Method and language path | Prediction environment |
|---|---|---|
| B1 | Base model direct: fa→ko and ko→fa | Tesla T4; FP16; batch 16 |
| B2 | Base model fa→English→ko and ko→English→fa; both legs included, intermediate English saved privately | Tesla T4; FP16; batch 16 |
| E1 | Direct, bidirectionally fine-tuned LoRA; training data without semantic threshold; selected epoch 1 | RTX 5070 Laptop; FP32; batch 4 |
| E2 | Direct, bidirectionally fine-tuned LoRA; prepared data threshold ≥0.70; selected epoch 3 | RTX 5070 Laptop; FP32; batch 4 |

Baseline run metadata records seed 42, and E1/E2 training used seed 42. The E1/E2 prediction script did not explicitly set an inference seed; beam search used `do_sample=false`, which should not be presented as a guarantee of bitwise determinism. All systems used beam 4, max input 512, max generated tokens 128 per leg, no sampling and length penalty 1.0. Source tags and forced target tags follow the recorded path. Baseline metadata dates: B1 `2026-12-10T19:28:39Z`, B2 `2026-12-10T19:39:25Z`. Its `9ca2aea` entry is the pre-notebook checkout, not the notebook commit; see baseline README for the separately recorded historical notebook hash. E1/E2 training used checkout `2ad3d97`; the private provenance records the later prediction code hashes.

The companion [`model_test_runs.csv`](model_test_runs.csv) contains 24 rows: four systems × two directions × three datasets. It records expected/completed counts, output diagnostics, BLEU, chrF++, LaBSE (prediction–reference mean), the paired 95% interval of each difference from B1 and its Holm-corrected p-value. Baseline and fine-tuned predictions used different precision and hardware (T4 FP16 vs RTX 5070 FP32); the effect of this on quality scores was not isolated.

## 3. Fine-tuning and checkpoint record

| Field | E1 | E2 |
|---|---|---|
| Data condition | No semantic threshold | Minimum semantic similarity 0.70 |
| Epochs / seed | 3 / 42 | 3 / 42 |
| LoRA | q_proj and v_proj; rank 8, alpha 16, dropout 0.05 | Same |
| Training setup | FP16; batch 2, accumulation 8; learning rate 2e-5; max source/target 128; gradient checkpointing | Same |
| Selected checkpoint | Epoch 1 | Epoch 3 |
| Training runtime including validation | 7553.03 sec | 6422.66 sec |

Selection uses the arithmetic mean of directional validation corpus chrF++ with equal weights; earliest epoch wins an exact unrounded tie. Saleh confirmed the rule. These validation values are not test scores.

| System | Epoch | fa→ko validation chrF++ | ko→fa validation chrF++ | Macro validation chrF++ |
|---|---:|---:|---:|---:|
| E1 | 1 | 34.30 | 44.66 | 39.48 |
| E1 | 2 | 34.16 | 44.27 | 39.21 |
| E1 | 3 | 34.28 | 44.31 | 39.30 |
| E2 | 1 | 34.40 | 44.56 | 39.48 |
| E2 | 2 | 34.40 | 44.50 | 39.45 |
| E2 | 3 | 34.56 | 44.59 | 39.57 |

## 4. Output integrity and evaluation

- E1 has 11 whitespace-only outputs; E2 has 3. They are model outputs, retained in evaluation. The original E1 report missed whitespace-only strings; the separate private audit records them.
- Generation-limit flags are diagnostic and do not by themselves prove truncation or repetition. Historical B1/B2 per-ID limit membership was not recorded; recovered IDs are candidates only. The paired stage counts in the CSV are reported per stage and must not be added as unique affected sentences.
- The historical baseline work included a separate test-set smoke run (24 sentences per split) and some test output was viewed. Do not describe the test sets as completely unobserved; avoid further model tuning on them. The updated baseline notebook has not been independently reproduced unmodified in a fresh Colab T4 runtime.
- Frozen primary evaluation uses all items. The agreed exclusion of two in-domain items is a separate sensitivity analysis applied to the same items and systems in both directions.
- Metrics: corpus sacreBLEU (char tokenizer for Korean targets, intl for Persian targets), chrF++, and LaBSE similarity. Paired bootstrap and approximate randomization, 10,000 iterations, 95% intervals, Holm correction across the primary family. Final scores and tests: [`results/evaluation`](../evaluation/README.md) and the summary in the main README.
- Human calibration: 50 pairs (100 directional items); one native target-language reader per direction chose between B1 and B2 (both confirmed in writing that no AI or machine-translation tool was used for the choices; only the Korean reader's statement also covers the English glosses); reference status checked by comparing each item's source gloss with the reciprocal (opposite-direction) source gloss, not an independently elicited reference translation (74 VALID, 26 UNCERTAIN and unresolved; 70 items in the primary subset). LLM judge pilot: Claude and Jev, three rounds (blind, swapped, reference shown) on 17 FLORES pairs per direction. Agreement with humans on the same eligible items: Claude 11/13 (κ = 0.737) and 10/14 (κ = 0.563); Jev 7/13 (κ = 0.124) and 7/14 (κ = 0.155). E1/E2 were not judged.

## 5. Matched speed benchmark (not quality)

RTX 5070, FP32, batch 4, 48 sampled pairs per split, 3 repeats, beam 4, both pivot legs included, CUDA synchronized. Times below are mean end-to-end seconds for 144 source sentences per direction per repeat (48 from each of three splits).

| System | fa→ko mean (repeat range) | ko→fa mean (repeat range) |
|---|---:|---:|
| B1 | 30.59 (29.90–30.94) | 29.17 (28.85–29.72) |
| B2 | 54.88 (52.17–57.17) | 54.93 (54.23–56.14) |
| E1 | 44.11 (40.02–51.42) | 38.04 (35.38–42.48) |
| E2 | 34.03 (33.67–34.39) | 34.97 (34.34–35.45) |

These are descriptive results for a fixed sample and one laptop, not quality scores or universal latency. E1 varied across repeats; order was shuffled but not fully counterbalanced, a CPU test ran briefly during the initial period, and generation warnings were emitted during timed calls. See `docs/matched_speed_benchmark.md` in the repository and the private speed package for individual blocks and split results. Do not mix with the historical T4/FP16/batch-16 measurements.

## 6. Evidence and outstanding items

- B1/B2 metadata: repository `results/baselines/B1_metadata.json` and `B2_metadata.json`; historical notebook details: `results/baselines/README.md`.
- E1/E2 settings, selected epochs, private prediction reports and model hashes: the private training run records and Saleh handoff package.
- Speed run: the private speed package; aggregates in `results/evaluation/speed/`; aggregate method: repository `docs/matched_speed_benchmark.md`.
- Final evaluation, statistics and figures: merged in PR #32; human–LLM agreement standardized and independently verified by Saleh (PR #35).
- Submission: Blackboard, one submission per group, due 14 December 2026 at 09:00 UTC+3; GitHub repository URL first, followed by the PPTX.

## 7. Record audit

The 24 rows were cross-checked against baseline metadata, prediction archives, E1/E2 prediction reports and checkpoint records. Each row's completed item count matches the `n_samples` of its evaluation row, and every score is copied from `results/evaluation` without rounding beyond two decimals. Not covered: E3 (not trained), an untrained-model (epoch 0) validation score, and multiple seeds.

## 8. Live course check (13 December 2026)

- Class sheet: `NLP Datasets and Tasks`, tab `P4`, Ultron row. The pair and dataset fields are filled; no other visible row lists Persian–Korean or its reverse. The class-sheet entry can change later.
- Blackboard assignment: Project 4 Code and Presentation Submissions (One submission per group), due **14 December 2026, 09:00 UTC+3**. Blackboard says submissions and new attempts are not allowed after the deadline. Enter the GitHub repository URL at the top, followed by the PPTX file.
- Rubric shown on Blackboard: GitHub repository submission 50%; project presentation 50%.
- W12 study slide 43 lists reproducibility evidence; slide 44 contains an illustrative example record, explicitly identified as classroom data, not a real checkpoint log. A separate exact project-brief record-table template was not found in the linked course outline and folders. These working tables are not claimed to be that exact template.
