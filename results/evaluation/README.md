# Final evaluation results (aggregate only)

This folder contains the aggregate outputs of the final four-system evaluation (B1, B2, E1, E2) prepared by Person 4. It holds **no source sentences, translations, references, review IDs or private mappings**: only corpus-level scores, paired-test statistics, timing summaries and counts.

- **Systems:** B1 = NLLB-200 distilled 600M, direct. B2 = the same checkpoint through English (stage 2 uses the generated English). E1 = LoRA fine-tune on 5,000 unfiltered pairs. E2 = LoRA fine-tune on 5,000 pairs with LaBSE ≥ 0.70. E3 was not trained.
- **Test sets:** in-domain (CCMatrix + MultiCCAligned, 1,551 pairs), WikiMatrix cross-domain (500 pairs) and FLORES-200 devtest (1,012 pairs). Both directions were evaluated.
- **Metrics:** sacreBLEU 2.5.1 (`char` tokenizer for Korean, `intl` for Persian), chrF++, LaBSE (secondary; LaBSE was also used to select the evaluation pairs).
- **Statistics:** paired bootstrap 95% CIs and paired approximate randomization (10,000 iterations, seed 42), with Holm correction over two families of 36 hypotheses (one per lexical metric). CIs are pointwise. All 24 BLEU/chrF++ conditions were independently reproduced from predictions (maximum difference 2.1e-14).

## Headline: fine-tuned vs the untouched direct model (E − B1)

Source: [`headline_finetuned_vs_B1.csv`](headline_finetuned_vs_B1.csv). ✔ = significant after Holm.

| Comparison, BLEU | In-domain | WikiMatrix | FLORES |
|---|---|---|---|
| E1 − B1, fa→ko | **+5.47** ✔ | +1.69 | −0.13 |
| E2 − B1, fa→ko | **+5.96** ✔ | **+1.61** ✔ | +0.01 |
| E1 − B1, ko→fa | **+2.68** ✔ | +0.36 | **+0.78** ✔ |
| E2 − B1, ko→fa | **+3.24** ✔ | +0.29 | **+0.83** ✔ |

chrF++ shows the same pattern: in-domain +5.0 to +5.4 (fa→ko) and +2.2 to +2.5 (ko→fa), both significant. FLORES ko→fa is +0.7 (significant). WikiMatrix and FLORES fa→ko changes are not significant.

**Interpretation:**
- Fine-tuning on 5,000 in-domain pairs gives a large, significant gain on the in-domain test, which comes from the same web-mined corpora as the training data.
- The gain mostly does not transfer to WikiMatrix.
- It does not transfer to human-translated FLORES in Persian→Korean, and is small (+0.8 BLEU) in Korean→Persian.

## Direct vs English pivot

- **On web-mined references, B1 already beats B2** (in-domain and WikiMatrix; 7 of the 8 tests are Holm-significant, the exception being in-domain ko→fa BLEU). E1/E2 also beat B2 there, but most of that margin is inherited from B1.
- **On FLORES (professional human translations), B2 is the best observed system in both directions:**
  - fa→ko BLEU: B2 31.89 vs B1 31.38 / E1 31.24 / E2 31.39;
  - ko→fa BLEU: B2 13.14 vs B1 11.79 / E1 12.57 / E2 12.62 (B2 − B1 significant).
- Direct translation therefore wins where references are mined, and possibly English-aligned (MultiCCAligned). On the human benchmark, pivot is equal or better.

## Quality filtering (E2 vs E1)

- In-domain differences are +0.5 BLEU / +0.4 to +0.5 chrF++, and close to zero elsewhere. **0 of 12 E2−E1 tests survive Holm.** No filtering effect is detectable at this data size and with one training seed.
- Non-significance is not equivalence. E1 and E2 also differ in which sentences were selected, not only in filtering.

## Speed

`speed/`: RTX 5070 laptop, FP32, batch 4, beam 4, 48 items per split, three repeats. Mean seconds per 48-sentence block: **B1 9.96, E2 11.50, E1 13.69, B2 18.30**.

Pivot is slower because it decodes twice. B1, E1 and E2 have the same architecture. E1/E2 were timed as unmerged LoRA adapters, so their extra time is adapter overhead and run-to-run variance, not an effect of filtering.

## Human preference judgments and reference checks (`reviewer_preferences/`)

These counts compare B1 vs B2 only, on a 50-pair sample in both directions (100 directional items, 50 underlying pairs).

- **A/B preferences:** target-language readers judged each pair in their own language against the reference. The Korean reader chose between two Korean candidates (fa→ko); the Persian reader chose between two Persian candidates (ko→fa). No AI was used for the choices. There is one reader per direction, so no inter-annotator agreement is available.
- **Reference check:** each reader glossed their language into English, and the two glosses were compared to mark each reference VALID (74) or UNCERTAIN (26). Only VALID items enter the primary subset. This check is mediated through English, not a direct Persian–Korean judgment.

| Primary eligible subset | B1 | B2 | TIE |
|---|---:|---:|---:|
| fa→ko | 12 | 19 | 3 |
| ko→fa | 18 | 14 | 4 |

On the 17 FLORES pairs also judged by LLMs (round 3, with reference), the human–Claude agreement was 11/13 (84.6%, κ = 0.737) for fa→ko and 10/14 (71.4%, κ = 0.563) for ko→fa. Human–Jev agreement was 7/13 (53.8%, κ = 0.124) and 7/14 (50.0%, κ = 0.155). Both judges are scored on the same eligible items (VALID references, REVIEW excluded, ties kept), with labels decoded to B1/B2/TIE; Saleh independently verified these figures. These figures are exploratory, given the small sample and the single human rater. E1 and E2 were not included in any human or LLM judging.

## Other contents

| Folder or file | Contents |
|---|---|
| `quality/` | BLEU, chrF++ and LaBSE per system × direction × split, with sacreBLEU signatures and baseline regression checks |
| `statistics/` | All 72 primary hypotheses: differences, CIs, raw and Holm p-values; Holm verification; pending E3 hypotheses |
| `sensitivity/` | Secondary analysis removing two flagged in-domain references (no significance changes) |
| `speed/` | Matched-speed conditions, pooled effects, variability and provenance |
| `figures/` | BLEU, chrF++, LaBSE, CI forest plot, sensitivity and speed figures |
| `limitations_register.csv` | Open and qualified limitations (L01–L21) |

## Limitations

- One training seed.
- No validation score for the untrained model (epoch 0).
- B1/B2 test predictions were generated FP16 on a T4, and E1/E2 FP32 on an RTX 5070. This is unlikely to explain the in-domain gains, but it matters for the small FLORES differences.
- Checkpoint weights were not hashed at inference time.
- The hypothesis family was amended after the baseline results were seen, so the analysis is not preregistered.
- No Persian orthographic normalization was applied before scoring.
- The three-round LLM judge has not been applied to E1/E2.

See `limitations_register.csv`.
