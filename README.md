# Persian ↔ Korean Machine Translation

Direct, English-pivot and LoRA fine-tuned neural machine translation between Persian and Korean, built on NLLB-200 and evaluated with significance testing, a speed benchmark and native-reader judgments.

**Fine-tuning the direct model on 5,000 Persian–Korean pairs beats the English pivot on web text in both directions, and runs about 1.6× faster. On the professionally translated FLORES benchmark, the pivot still has the higher score.**

| | |
|---|---|
| **Base model** | `facebook/nllb-200-distilled-600M` (615M parameters), beam 4 |
| **Fine-tuning** | LoRA rank 8 on attention q/v, 1.18M trainable parameters (0.19%), one bidirectional adapter per system |
| **Test sets** | In-domain web text (1,551 pairs), WikiMatrix (500), FLORES-200 devtest (1,012) |
| **Evaluation** | sacreBLEU, chrF++, LaBSE; paired bootstrap + approximate randomization, Holm-corrected; human A/B; LLM-judge pilot |
| **Status** | Complete for B1, B2, E1, E2. E3 (stricter filter) was not trained. |

---

## Contents

1. [Why this language pair](#why-this-language-pair)
2. [Systems](#systems)
3. [Results](#results)
4. [Findings](#findings)
5. [Quick start](#quick-start)
6. [Data](#data)
7. [Evaluation method](#evaluation-method)
8. [Reproducibility](#reproducibility)
9. [Limitations](#limitations)
10. [Repository layout](#repository-layout)
11. [Data access and licensing](#data-access-and-licensing)
12. [Team](#team)

---

## Why this language pair

Persian is spoken in Iran, Afghanistan (as Dari) and Tajikistan (as Tajik); Korean in South and North Korea. The two meet in trade, in study and work abroad, and in media: Korean television dramas have large audiences in Iran. Yet there are few Persian–Korean translators and little directly aligned text, so most translation systems go through English. Each English step can lose information that one language marks and the other needs, such as Korean politeness levels, Persian formal and informal address, or names and numbers.

The project asks one question: **can a small, quality-aware direct fine-tune match or beat English-pivot translation while keeping the speed advantage of translating directly?**

## Systems

| ID | System | How it translates |
|---|---|---|
| **B1** | Direct baseline | Pretrained NLLB, Persian ↔ Korean in one step |
| **B2** | English pivot | Pretrained NLLB, Persian → English → Korean (and back) |
| **E1** | Direct fine-tune | NLLB + LoRA, 5,000 structurally filtered pairs, no semantic filter |
| **E2** | Direct fine-tune + filter | NLLB + LoRA, 5,000 pairs with LaBSE similarity ≥ 0.70 |
| E3 | Stricter filter (≥ 0.80) | Data prepared; not trained |

E1 and E2 share every training setting: learning rate 2e-5, 3 epochs, seed 42, alpha 16, dropout 0.05, base revision `f8d333a0`. Each pair is used in both directions, giving 10,000 directional examples. The checkpoint was selected on validation chrF++, without looking at test data: epoch 1 for E1 and epoch 3 for E2.

## Results

Korean BLEU uses character tokenization and Persian BLEU the international tokenizer, so compare scores **within a direction only**. All values, with 95% confidence intervals, are in [`results/evaluation`](results/evaluation/README.md).

### BLEU

| Direction | Test set | B1 direct | B2 pivot | E1 LoRA | E2 LoRA + filter |
|---|---|---:|---:|---:|---:|
| fa→ko | In-domain | 35.44 | 33.94 | 40.91 | **41.41** |
| fa→ko | WikiMatrix | 39.85 | 35.02 | **41.55** | 41.46 |
| fa→ko | FLORES | 31.38 | **31.89** | 31.24 | 31.39 |
| ko→fa | In-domain | 20.71 | 19.61 | 23.39 | **23.96** |
| ko→fa | WikiMatrix | 15.98 | 13.55 | **16.33** | 16.26 |
| ko→fa | FLORES | 11.79 | **13.14** | 12.57 | 12.62 |

### Differences from the direct baseline (BLEU)

\* = significant after Holm correction (paired bootstrap and approximate randomization, 10,000 iterations, seed 42).

| Comparison | Direction | In-domain | WikiMatrix | FLORES |
|---|---|---:|---:|---:|
| E1 − B1 | fa→ko | +5.47\* | +1.69 | −0.13 |
| E2 − B1 | fa→ko | +5.96\* | +1.61\* | +0.01 |
| B2 − B1 | fa→ko | −1.50\* | −4.83\* | +0.51 |
| E1 − B1 | ko→fa | +2.68\* | +0.36 | +0.78\* |
| E2 − B1 | ko→fa | +3.24\* | +0.29 | +0.83\* |
| B2 − B1 | ko→fa | −1.11 | −2.43\* | +1.36\* |

### Fine-tuned systems vs the English pivot (BLEU)

| Comparison | Direction | In-domain | WikiMatrix | FLORES |
|---|---|---:|---:|---:|
| E1 − B2 | fa→ko | +6.97\* | +6.53\* | −0.65 |
| E2 − B2 | fa→ko | +7.46\* | +6.44\* | −0.50 |
| E1 − B2 | ko→fa | +3.78\* | +2.79\* | −0.57 |
| E2 − B2 | ko→fa | +4.35\* | +2.72\* | −0.53 |

chrF++ gives the same significance pattern with two exceptions: B2 − B1 in-domain ko→fa is significant for chrF++ (−1.99) but not for BLEU, and E2 − B1 WikiMatrix fa→ko is significant for BLEU (+1.61) but not for chrF++ (+1.13). None of the 12 E2 − E1 tests is significant. Full table: [72 hypotheses, two Holm families of 36](results/evaluation/statistics/four_system_primary_statistical_results.csv).

### Speed

Matched benchmark on one laptop: RTX 5070, FP32, batch 4, the same 864 sentences per system ([method](docs/matched_speed_benchmark.md)).

| System | ms / sentence |
|---|---:|
| B1 direct | 208 |
| E2 LoRA + filter | 240 |
| E1 LoRA | 285 |
| B2 pivot | 381 |

E2 takes 37.2% less time than the pivot (about 1.59× the throughput). The E1/E2 timing gap was not isolated (adapter overhead, run-to-run variation, background load), so it is not attributed to filtering.

### Human and LLM judgments (B1 vs B2 only)

- **Native readers**, one per target language, compared B1 and B2 on a 70-item primary subset (B1 / B2 / tie):
  - Persian → Korean, judged by the Korean reader: 12 / 19 / 3, preferring B2.
  - Korean → Persian, judged by the Persian reader: 18 / 14 / 4, preferring B1.
  - Neither preference is significant (exact sign test, ties excluded: p = 0.28 and p = 0.60).
- **LLM-judge pilot**, 17 FLORES pairs per direction, agreement with the human choices on eligible items:

  | Judge | fa→ko | ko→fa |
  |---|---|---|
  | Claude | 11/13 (κ = 0.737) | 10/14 (κ = 0.563) |
  | Jev | 7/13 (κ = 0.124) | 7/14 (κ = 0.155) |

- **Local judge, all 50 human-labelled pairs per direction:** Qwen2.5-7B-Instruct, run offline so the in-domain pairs never left the machine, with the same three rounds. It agreed with the readers on 8/34 (κ = 0.073) fa→ko and 6/36 (κ = 0.046) ko→fa eligible items, so it fails calibration and is not used as a judge ([details](results/evaluation/README.md#local-judge-on-all-50-pairs)).

- E1 and E2 were not judged by humans or LLMs.

Details, protocol and caveats: [`results/evaluation`](results/evaluation/README.md).

## Findings

- **Fine-tuning helps most where the training data came from.**
  - E1/E2 beat B1 significantly on in-domain text in both directions: +5.5 to +6.0 BLEU for fa→ko, +2.7 to +3.2 for ko→fa.
  - On FLORES the gains are small: about +0.8 BLEU for ko→fa (significant), and none for fa→ko.
  - This shows fine-tuning improves the model on text like its training data. It does not show the model generalizes beyond that domain.
- **Direct fine-tuning beats the pivot on web text.**
  - E1/E2 beat B2 in all 16 in-domain and WikiMatrix comparisons (both directions, BLEU and chrF++).
  - On FLORES, B2 scores higher in all 8 comparisons, but none survives correction. That does not mean the systems are equivalent.
- **Direct vs pivot depends on the test set.**
  - B1 beats B2 on web-mined text in 7 of 8 comparisons.
  - On FLORES, B2 is better: significantly for ko→fa (+1.36 BLEU), not significantly for fa→ko (+0.51).
  - A post-hoc, exploratory test points to FLORES's English origin: the pivot's FLORES advantage is concentrated in the third of sentences where its English intermediate is closest to the FLORES English original (+2.8 BLEU fa→ko, +2.4 ko→fa), and is absent or negative in the worst-recovered third. This is consistent with, but does not prove, the explanation ([analysis](results/evaluation/pivot_analysis/README.md)).
- **The value of semantic filtering is not established.** No E2 − E1 difference is significant. With one seed per system, and E1 and E2 trained on different sentences, the study can show neither a benefit nor equivalence.
- **Error types were not quantified.** Reviewer notes give illustrative examples only: meaning shifts, named entities, omissions and register. See [the error analysis](docs/person5_error_analysis.md).

## Quick start

Requirements: Python 3.11+ (the original runs used 3.13), and PyTorch installed for your hardware first. A CUDA GPU is recommended for semantic scoring, training and full inference.

```powershell
git clone https://github.com/tasneemzouhair-coder/P4-machine-translation.git
cd P4-machine-translation
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover -s tests
```

A clean Windows Python 3.11 install ran 213 tests: all passed, and one symlink test was skipped.

**1. Build the dataset.** Downloads the active OPUS corpora, then filters, deduplicates, decontaminates against FLORES and splits by group:

```powershell
python scripts/download_data.py --config configs/persian_korean_config.json
python scripts/prepare_data.py --config configs/persian_korean_config.json --mode smoke --device cpu --data-root data
python scripts/prepare_data.py --config configs/persian_korean_config.json --mode standard --device cuda --data-root data
```

Smoke mode is a quick run that produces 50 pairs per condition; standard mode produces the full 5,000. To check the output, compare it with the reference [standard manifest](docs/dataset/persian_korean/dataset_manifest.json). The experiments used the corrected RC3 release: see the [RC3 handover](docs/rc3/TRAINING_HANDOVER.md).

**2. Train an adapter.** Settings come from [`configs/training.json`](configs/training.json). A smoke run:

```powershell
python scripts/fine_tune_bidirectional.py --experiment E1 --mode smoke --training-size 50 --smoke-pairs 8 --epochs 1 --batch-size 2
```

Standard-mode training also needs the private data manifest and the frozen-input checks described in [the training preflight](docs/standard_training_preflight.md).

**3. Translate.** Run the test sets with a trained adapter:

```powershell
python scripts/predict.py --checkpoint PATH_TO_ADAPTER/best --mode standard --experiment E2 --direction both --splits test_in_domain,test_cross_domain,test_flores_devtest --num-beams 4 --batch-size 4 --max-new-tokens 128
```

The script reads `data/processed/<mode>/<split>.csv`. For each split it writes predictions and an integrity report: truncation flags, empty outputs and wrong-script outputs.

**4. Score.** Scores one system on one test set, checking input hashes and aligning rows by sample ID:

```powershell
python scripts/evaluate.py score --config configs/evaluation_rc3_reproduction.json --references REFERENCE.csv --predictions PREDICTIONS.csv --system E2 --direction fa_ko --split in_domain --reference-sha256 HASH --prediction-sha256 HASH --output score.json
```

Paired comparisons use `evaluate.py compare`. A worked, verified example is in [the evaluation methodology](docs/evaluation_methodology.md). To rebuild the full metric and significance tables in one run and diff them against the published ones, use `scripts/assemble_evaluation.py` ([usage](docs/evaluation_methodology.md#rebuilding-the-lexical-results-tables)).

**5. Benchmark speed.** Times all routes on the same sampled inputs:

```powershell
python scripts/matched_speed_benchmark.py --base-model PATH --e1-adapter PATH --e2-adapter PATH --data-root PATH --output-dir PATH
```

The baseline systems (B1/B2) are run from [`configs/baselines.json`](configs/baselines.json) and [`notebooks/05_Baseline_Models.ipynb`](notebooks/05_Baseline_Models.ipynb). They are documented in [`results/baselines`](results/baselines/README.md).

## Data

| Corpus | Raw pairs | Role |
|---|---:|---|
| CCMatrix v1 | 1,561,939 | Training, validation, in-domain test |
| MultiCCAligned v1.1 | 909,664 | Training, validation, in-domain test |
| WikiMatrix v1 | 26,573 | Cross-domain test only |
| FLORES-200 | — | Threshold calibration (dev), final evaluation (devtest); never trained on |
| TED2020, KDE4 | — | Inspected, excluded |

**Pipeline:** archive checksums → aligned loading → normalization → structural filtering → exact deduplication → protected evaluation indexing → FLORES exact-match decontamination → LaBSE scoring → token-length checks → group-aware split → matched subsets → independent verification.

- **Split sizes:** 15,921 training pool (15,928 before the RC3 correction), 1,542 validation, 1,551 in-domain test, 500 WikiMatrix test. E1, E2 and E3 each get 5,000 pairs at the same 60/40 CCMatrix/MultiCCAligned ratio.
- **Semantic threshold:** LaBSE ≥ 0.70 was calibrated on 997 FLORES dev pairs against random and hard negatives (ROC-AUC 0.9985, F1 97.8%, false-positive rate 1.05%).
- **Leakage:** all six pairwise split comparisons show zero exact overlap of sample IDs, sources, targets or pairs. The FLORES dev/devtest exact-overlap checks also passed. Near-duplicates and document-level overlap are not checked.
- **Release history:** RC3 fixed four E1 and two E2 pairs that overlapped evaluation data. The test sets are unchanged from RC2 ([RC3 record](docs/rc3/README.md)).

The full dataset engineering record is in [`docs/dataset`](docs/dataset/persian_korean/dataset_preparation_summary.md) and [`docs/PROJECT_HISTORY.md`](docs/PROJECT_HISTORY.md).

## Evaluation method

- **Metrics:** sacreBLEU 2.5.1 (character tokenizer for Korean, international tokenizer for Persian), chrF++ (character order 6, word order 2), and LaBSE cosine similarity to the source and the reference. Empty outputs are kept and scored.
- **Statistics:**
  - Paired percentile bootstrap 95% CIs and two-sided paired approximate randomization, 10,000 iterations each, seed 42.
  - Holm correction within two families of 36 hypotheses, one for BLEU and one for chrF++.
  - CIs are pointwise. A non-significant result is never read as equivalence.
- **Robustness:** sensitivity analyses are in [`results/evaluation/sensitivity`](results/evaluation/).
- **Human evaluation:**
  - Blind A/B between B1 and B2, with a native reader of the target language for each direction.
  - References were checked by comparing English glosses. 74 references were classified VALID and 26 UNCERTAIN.
  - Both readers confirmed in writing that they made their choices without AI or machine-translation tools.
- **LLM judges:**
  - Claude and Jev, in three rounds with position swaps, on 17 FLORES pairs per direction.
  - Claude ran each round in a fresh chat. Whether Jev's provider sessions were independent is not verified.
  - The results are exploratory agreement measures only ([prompt](docs/claude_judge_prompt.md)).

## Reproducibility

| Check | Result |
|---|---|
| Clean install + full test suite (CPU) | 213 passed, 1 skipped |
| Independent audit of published aggregates | 46 artifacts byte-identical; 48 headline hypotheses, 192 rounding and 336 decision checks passed |
| Lexical results tables rebuilt from saved predictions ([`assemble_evaluation.py`](docs/evaluation_methodology.md#rebuilding-the-lexical-results-tables)) | 24 metric rows and all 72 hypotheses identical (2,312 values, 0 differences) |
| FLORES lexical rescoring | All 16 BLEU and chrF++ values reproduced |
| GPU re-inference of E1/E2 (hashed adapters, FP32, beam 4) | All 12,252 outputs identical to the saved predictions; model hashes unchanged |
| Smoke dataset across GPU and CPU | 7/7 CSV files byte-identical |
| Full standard-mode dataset rebuild in a fresh runtime | Not done |

Run records for all 24 system × direction × test-set conditions, covering settings, diagnostics, scores and significance, are in [`results/experiment_records`](results/experiment_records/README.md). Saved outputs were cleared from the notebooks in `notebooks/` because they contain restricted sentences. The one executed, redacted copy is [`results/baselines/05_Baseline_Models_executed_redacted.ipynb`](results/baselines/05_Baseline_Models_executed_redacted.ipynb).

## Limitations

The main ones:

- **Single seed, unequal content.** E1 and E2 differ in which sentences they were trained on as well as in the filter, so filtering effects cannot be isolated.
- **Domain.** The test sets other than FLORES come from the same LaBSE-filtered web-mined sources as training, and LaBSE is also used as an evaluation metric.
- **Human evaluation.**
  - It covers only B1 vs B2, with one reader per direction.
  - The reference glosses are reciprocal source glosses, not independent translations. Ten gloss pairs are word-for-word identical, and this is unexplained.
  - The 26 UNCERTAIN references are unresolved.
- **Provenance.** Weight hashes were not recorded at the time of the original inference, so the GPU re-inference proves current reproducibility, not which weights produced the original run.
- **Leakage checks are exact-match only.** Contamination of the pretrained model cannot be ruled out.
- **Licensing.** Formal clearance for the mined web corpora is unresolved, so no sentence-level data or checkpoints are released.

All 23 tracked limitations, with their status, are in the [limitations register](results/evaluation/limitations_register.csv).

## Repository layout

```text
configs/            dataset, training, baseline and evaluation settings
scripts/            pipeline: download_data, prepare_data, fine_tune_bidirectional,
                    predict, evaluate, matched_speed_benchmark, audits
  dataset/          loading, normalization, filtering, dedup, LaBSE, leakage, splitting
tests/              unit and regression tests (11 modules)
notebooks/          feasibility, dataset, baselines, fine-tuning, evaluation (outputs cleared)
results/
  evaluation/       final scores, statistics, sensitivity, speed, reviewer preferences
  experiment_records/  one record per system × direction × test set
  baselines/        B1/B2 run record and redacted executed notebook
  dataset/, feasibility/  aggregate dataset statistics
docs/               methodology, RC3 release, training, benchmark, provenance, history
figures/            dataset, feasibility and fine-tuning figures
cross_group_test/   offline number/name screening tool used in a cross-team exchange
contributions/      individual contribution statements
```

Raw corpora, processed sentence-level data, predictions and checkpoints are kept out of version control.

## Data access and licensing

The code is released under the [MIT License](LICENSE). Data and models are a different matter:

- **Allowed uses:** CCMatrix and MultiCCAligned are used under a conditional academic-research decision, because the rights to the underlying web sources are unresolved.
- **Model terms:** NLLB-200 is licensed for non-commercial research. LaBSE is Apache 2.0.
- **Not redistributed:** raw corpora, processed datasets, FLORES sentences, predictions and fine-tuned checkpoints. Access to the restricted team package needs the applicable permissions ([access policy](docs/rc3/ACCESS_AND_PERMISSIONS.md)).
- **Not for production:** the models are research artifacts, not for commercial deployment.

See the [research usage decision](docs/dataset/persian_korean/research_usage_decision.json) for the recorded scope.

## Team

| Area | Owner |
|---|---|
| Dataset engineering and quality assurance | Tasnim Alibraheem |
| Baseline systems (B1, B2) | Muhammet Çelik |
| Fine-tuning, inference, speed benchmark, LLM-judge runs | Raneem Alyaseen |
| Evaluation, statistics and judging protocol | Saleh Almasaadi |
| Initial LoRA implementation, reviewer coordination, reference checks, linguistic analysis | Azza Almousli |

Individual statements are in [`contributions/`](contributions/README.md).

---

Developed for COE025 Natural Language Processing, İstinye University, December 2026. The earlier Scottish Gaelic–Irish implementation is archived on branch `archive/gaelic-irish` (tag `v0.1.0-gaelic-irish`).
