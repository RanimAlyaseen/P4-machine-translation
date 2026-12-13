# Final evaluation results (aggregate only)

This folder contains the aggregate outputs of the final four-system evaluation (B1, B2, E1, E2) prepared by Person 4. On 13 December 2026 Person 4 reconciled this folder against the authenticated evaluation handover: all 46 mapped artifacts are byte-identical, all 48 headline hypotheses match the full primary statistics, and all rounding and decision checks passed. Prediction provenance and fresh-install reproducibility remain open (see the limitations register). It holds **no source sentences, translations, references, review IDs or private mappings**: only corpus-level scores, paired-test statistics, timing summaries and counts.

- **Systems:** B1 = NLLB-200 distilled 600M, direct. B2 = the same checkpoint through English (stage 2 uses the generated English). E1 = LoRA fine-tune on 5,000 unfiltered pairs. E2 = LoRA fine-tune on 5,000 pairs with LaBSE ≥ 0.70. E3 was not trained.
- **Test sets:** in-domain (CCMatrix + MultiCCAligned, 1,551 pairs), WikiMatrix cross-domain (500 pairs) and FLORES-200 devtest (1,012 pairs). Both directions were evaluated.
- **Metrics:** sacreBLEU 2.5.1 (`char` tokenizer for Korean, `intl` for Persian), chrF++, LaBSE (secondary). The in-domain and WikiMatrix test pairs were selected from LaBSE-filtered web-mined data; FLORES devtest is a fixed professional benchmark that was not selected with that threshold.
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

- **On web-mined references, B1 already beats B2** (in-domain and WikiMatrix; 7 of the 8 tests are Holm-significant, the exception being in-domain ko→fa BLEU). E1 and E2 also beat B2 there, significantly in all 16 comparisons (E − B2 in-domain BLEU: +6.97 / +7.46 fa→ko, +3.78 / +4.35 ko→fa; WikiMatrix +6.44 to +6.53 fa→ko, +2.72 / +2.79 ko→fa). These comparisons are in `statistics/four_system_primary_statistical_results.csv`; the headline CSV covers E − B1, B2 − B1 and E2 − E1 only.
- **On FLORES (professional human translations), B2 has the best observed BLEU and chrF++ in both directions:**
  - fa→ko BLEU: B2 31.89 vs B1 31.38 / E1 31.24 / E2 31.39;
  - ko→fa BLEU: B2 13.14 vs B1 11.79 / E1 12.57 / E2 12.62 (B2 − B1 significant);
  - B2 is higher than E1 and E2 in all eight FLORES comparisons (−0.31 to −0.65), but none survives Holm correction.
- The direct-vs-pivot ranking therefore differs between web-mined and human-translated test sets. Non-significant differences do not show equivalence, and the planned analysis did not test the reason. A later exploratory test ([pivot_analysis](pivot_analysis/README.md)) finds the pivot's FLORES advantage concentrated in sentences where its English intermediate is closest to the FLORES English original, consistent with FLORES's English origin favouring the pivot.

## Quality filtering (E2 vs E1)

- In-domain differences are +0.5 BLEU / +0.4 to +0.5 chrF++, and close to zero elsewhere. **0 of 12 E2−E1 tests survive Holm.** A filtering benefit cannot be established at this data size and with one training seed.
- Non-significance is not equivalence. E1 and E2 also differ in which sentences were selected, not only in filtering.

## Speed

`speed/`: RTX 5070 laptop, FP32, batch 4, beam 4, 48 items per split, three repeats. Mean seconds per 48-sentence block: **B1 9.96, E2 11.50, E1 13.69, B2 18.30**.

Pivot is slower because it decodes twice. E2 takes 37.2% less time than B2 (about 1.59× the throughput). B1, E1 and E2 share the same base network; E1/E2 were timed as unmerged LoRA adapters. The separate effects of adapter overhead, run-to-run variability and concurrent activity were not isolated, so the E1/E2 timing difference is reported as observed and not attributed to filtering. The effect of the different hardware and precision used for the baseline (T4, FP16) and fine-tuned (RTX 5070, FP32) quality predictions was not isolated either.

## Human preference judgments and reference checks (`reviewer_preferences/`)

These counts compare B1 vs B2 only, on a 50-pair sample in both directions (100 directional items, 50 underlying pairs).

- **A/B preferences:** target-language readers judged each pair in their own language against the reference. The Korean reader chose between two Korean candidates (fa→ko); the Persian reader chose between two Persian candidates (ko→fa). Both readers confirmed in writing (13 December 2026; statements kept privately) that they made the A/B choices themselves, without AI or machine-translation tools. The Korean reader also confirmed writing the English glosses without such tools; the Persian reader's glosses are not covered by a written statement. There is one reader per direction, so no inter-annotator agreement is available.
- **Reference check:** each reader glossed their source sentence into English. The reference gloss of an item is the source gloss from the opposite direction of the same pair (reciprocal source gloss), not an independently elicited translation of the reference. Comparing the two marked each item VALID (74) or UNCERTAIN (26; still unresolved). The primary subset contains 70 items after reference validity and substantive-preference eligibility. This check is mediated through English, not a direct Persian–Korean judgment.

| Primary eligible subset | B1 | B2 | TIE |
|---|---:|---:|---:|
| fa→ko | 12 | 19 | 3 |
| ko→fa | 18 | 14 | 4 |

A two-sided exact sign test on the decisive items (ties excluded, p = 0.5 under no preference) gives p = 0.28 for fa→ko (19 B2 vs 12 B1) and p = 0.60 for ko→fa (18 B1 vs 14 B2). Neither reader's preference is statistically significant; the directions lean opposite ways, but with 31–32 decisive items and one reader each, this is a lean rather than evidence of a real preference. The test was added on 14 December 2026, after the main analysis, and uses only the counts above.

On the 17 FLORES pairs also judged by LLMs (round 3, with reference), the human–Claude agreement was 11/13 (84.6%, κ = 0.737) for fa→ko and 10/14 (71.4%, κ = 0.563) for ko→fa. Human–Jev agreement was 7/13 (53.8%, κ = 0.124) and 7/14 (50.0%, κ = 0.155). Both judges are scored on the same eligible items (VALID references, REVIEW excluded, ties kept), with labels decoded to B1/B2/TIE; Saleh independently verified these figures. These figures are exploratory, given the small sample and the single human rater. E1 and E2 were not included in any human or LLM judging.

**Position consistency (round 1 vs swapped round 2, substantive decisions only; REVIEW is not a preference):** Claude 16/17 (94.1%) fa→ko and 13/17 (76.5%) ko→fa, with all 34 items comparable. Jev 8/16 (50.0%) fa→ko and 7/8 (87.5%) ko→fa, with 24 of 34 items comparable.

**Exploratory two-judge consensus:** A post-hoc check of the existing round-3 decisions returns B1, B2 or TIE only if both judges agree; all other cases are REVIEW. On the same human-eligible subset, the judges agreed on 5/13 fa→ko and 6/14 ko→fa items. The unanimous decisions matched the human on 5/5 and 5/6 respectively; the rule abstained on 8 items in each direction. Inter-judge Cohen's κ on system labels was −0.072 and 0.138. These are small, selected samples and a retrospective rule, so they do not establish accuracy or improvement on new data. Two judges cannot give an unambiguous majority when they disagree, and this is not a completed multi-judge majority council. No new inputs were sent to any service for this check.

**LLM protocol as run:** Claude was used through claude.ai in incognito chats, one fresh chat per round (including a fresh round-3 session); items within a round were judged in batches in the same chat rather than one per session. The interface showed the label "Opus 5.5 High"; the backend model version is not available. The [prompt wording](../../docs/claude_judge_prompt.md) was recorded in private experiment notes; the original chat and backend snapshot are unavailable. Jev (`jev-1.13-free` via OpenCode) received one request per item from a runner with simplified, structured instructions rather than the full protocol prompt; independence of provider-side sessions could not be verified.

### Local judge on all 50 pairs

Claude and Jev could only see the 17 FLORES pairs, because the in-domain pairs may not leave the team's machines. To calibrate on every human-labelled pair, Qwen2.5-7B-Instruct (Ollama `qwen2.5:7b-instruct`) was run on the local loopback service only, on all 100 directional items (25 in-domain, 8 WikiMatrix and 17 FLORES pairs per direction), in the same three rounds: original order, swapped order, and original order with the reference. One request per item; temperature 0, seed 42, at most 16 output tokens; output other than A, B, TIE or REVIEW was scored as REVIEW (5 of 300 responses). No human choices or system mapping were shown to it. This run was added on 14 December 2026, after the main analysis, and is exploratory.

| Round 3 vs reader, eligible items | fa→ko | ko→fa |
|---|---|---|
| All 50 pairs | 8/34 (κ = 0.073) | 6/36 (κ = 0.046) |
| In-domain | 3/17 | 0/17 |
| WikiMatrix | 0/4 | 1/5 |
| FLORES | 5/13 | 5/14 |

It chose TIE or REVIEW for 72% (fa→ko) and 88% (ko→fa) of round-3 items, and kept the same substantive choice after the candidate swap on 8/19 and 8/14 comparable items. Agreement near chance and low position consistency mean this judge fails calibration; it is reported for completeness and is not used to judge any system. Re-running the 34 FLORES items reproduced an earlier local run on 100 of 102 decisions. Aggregates: [`local_judge/qwen25_all100_aggregate.json`](local_judge/qwen25_all100_aggregate.json); item-level decisions stay private because they carry review IDs.

## Other contents

| Folder or file | Contents |
|---|---|
| `quality/` | BLEU, chrF++ and LaBSE per system × direction × split, with sacreBLEU signatures and baseline regression checks |
| `statistics/` | All 72 primary hypotheses: differences, CIs, raw and Holm p-values; Holm verification; pending E3 hypotheses |
| `sensitivity/` | Secondary analysis removing two flagged in-domain references (no significance changes) |
| `speed/` | Matched-speed conditions, pooled effects, variability and provenance |
| `figures/` | BLEU, chrF++, LaBSE, CI forest plot, sensitivity and speed figures |
| `limitations_register.csv` | Open and qualified limitations (L01–L23) |
| `pivot_analysis/` | Exploratory, post-hoc test of why the pivot scores higher on FLORES |

## Limitations

- One training seed.
- No validation score for the untrained model (epoch 0).
- B1/B2 test predictions were generated FP16 on a T4, and E1/E2 FP32 on an RTX 5070. The effects of hardware and precision were not independently isolated.
- Checkpoint weights were not hashed at inference time.
- The hypothesis family was amended after the baseline results were seen, so the analysis is not preregistered.
- No Persian orthographic normalization was applied before scoring.
- The three-round LLM judge has not been applied to E1/E2.
- WikiMatrix sharing clearance is conditional and source rights remain unresolved. For the Jev/OpenCode run (17 FLORES pairs, blinded B1/B2 outputs and, in round 3, references), the provider terms were read on 14 December 2026, after the run rather than before it. OpenCode's [Console models page](https://opencode.ai/docs/console/models/) states that its providers follow a zero-retention policy and do not use data for model training, and lists named exceptions; `jev-1.13-free` is not among them. TypeSafe AI, Jev's developer, [states](https://help.typesafe.ai/articles/5974925716) that Jev is not trained on customer inputs or outputs, and that for standard direct use it publishes no fixed retention period (zero retention is opt-in). So neither provider claims to train on the submitted content; which retention terms applied on the OpenCode route was not confirmed with either provider. Institutional authorization was not established; do not describe external-use clearance as complete.

See `limitations_register.csv` and the [scoped local provenance follow-up](../../docs/local_provenance_followup.md).
