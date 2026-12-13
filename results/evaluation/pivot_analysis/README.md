# Why does the English pivot score higher on FLORES? (exploratory)

The main results show a flip: the direct baseline B1 beats the English pivot B2 on the two web-mined test sets, while B2 scores higher on FLORES-200 (significantly for Korean → Persian, +1.36 BLEU). This folder tests one explanation for that flip.

> **Status: post-hoc and exploratory.** These tests were designed on 14 December 2026, after the main results were known. They are not part of the 72 planned hypotheses. Holm correction is applied within this analysis only (12 tests). Treat the results as evidence about a mechanism, not as confirmatory findings.

## Hypothesis

FLORES-200 was built by translating English source sentences into each language. The Persian and Korean FLORES sentences are therefore two translations of the same English original. A pivot system that first translates into English may approximately reconstruct that original and then translate from it, which would help B2 against FLORES references specifically. Web-mined references were not produced that way.

## Tests and results

Script: [`scripts/pivot_analysis.py`](../../../scripts/pivot_analysis.py). Inputs: the frozen test sets, the saved B1/B2 predictions (including B2's saved English intermediate) and the original FLORES-200 English devtest. FLORES line alignment was checked against the Persian and Korean FLORES files: 1,012 of 1,012 matched. Paired bootstrap with 10,000 iterations, seed 42.

### 1. How much of the English original does the pivot recover?

[`pivot_english_recovery.csv`](pivot_english_recovery.csv): B2's English intermediate scored against the FLORES English original.

| Direction | chrF++ | BLEU |
|---|---:|---:|
| Persian → English (fa→ko pivot) | 58.72 | 34.52 |
| Korean → English (ko→fa pivot) | 52.42 | 26.17 |

The pivot recovers a substantial part of the original wording, more from Persian than from Korean. This is descriptive and has no comparison point by itself.

### 2. Does B2's advantage follow how well the English was recovered?

The 1,012 FLORES sentences were split into thirds by how closely each pivot English sentence matches the original ([`flores_recovery_terciles.csv`](flores_recovery_terciles.csv)). B2 − B1 BLEU (95% CI):

| Direction | Low recovery | Middle | High recovery |
|---|---:|---:|---:|
| fa→ko | −1.45 [−2.56, −0.38] | +0.10 [−0.86, 1.13] | **+2.78** [1.66, 3.88] |
| ko→fa | +0.47 [−0.47, 1.40] | +1.06 [0.09, 1.95] | **+2.40** [1.25, 3.52] |

chrF++ shows the same pattern. The pivot's FLORES advantage is concentrated in the sentences where its English is closest to the original. Where the English recovery is poor, B2 is no better than B1, and for fa→ko it is worse.

[`flores_recovery_interaction.csv`](flores_recovery_interaction.csv), all significant after Holm correction within the analysis:

| Test | fa→ko | ko→fa |
|---|---:|---:|
| High − low third, B2 − B1 BLEU | +4.23 [2.70, 5.78] | +1.93 [0.43, 3.40] |
| High − low third, B2 − B1 chrF++ | +2.90 [1.67, 4.18] | +2.14 [0.96, 3.32] |
| Spearman ρ, recovery vs sentence chrF++ gain | 0.147 | 0.145 |
| Same, controlling for sentence difficulty | 0.144 | 0.131 |

The difficulty control partials out the mean B1/B2 sentence chrF++, so the association is not explained by easy sentences scoring well for both systems. The correlations are modest: recovery explains only part of the sentence-level variation.

### 3. Does the same pattern appear on web text?

MultiCCAligned pairs were aligned through English; CCMatrix pairs were mined directly. On the in-domain test set ([`indomain_by_corpus.csv`](indomain_by_corpus.csv)), B2 − B1:

| Direction | Metric | CCMatrix | MultiCCAligned | Difference |
|---|---|---:|---:|---:|
| fa→ko | BLEU | −1.77 | −1.17 | +0.60 [−1.13, 2.31] |
| fa→ko | chrF++ | −1.47 | −0.88 | +0.59 [−0.83, 2.04] |
| ko→fa | BLEU | −1.75 | −0.27 | +1.48 [−0.76, 3.54] |
| ko→fa | chrF++ | −3.14 | −0.51 | **+2.63** [0.81, 4.49] |

In all four comparisons the pivot is penalised less on the English-aligned pairs, but only ko→fa chrF++ survives correction. This is weaker, consistent evidence, not a demonstration.

## Interpretation

The results are consistent with the English-origin explanation. The pivot's FLORES advantage sits almost entirely in the sentences where its English step lands close to the original English, and on web text the pivot does relatively better on the English-aligned subset.

They do not prove it. Test 2 cannot fully separate "the pivot reconstructs the English original" from the more general "a pivot does better when its first step is good". The recovery score is computed from B2's own intermediate, and only one difficulty control was applied. Test 3 is mostly not significant. A cleaner test would compare against a test set that did not originate in English, which this project does not have.

**Suggested wording:** the pivot's FLORES advantage is concentrated in sentences where its English intermediate is close to FLORES's English original (exploratory, post-hoc), which is consistent with, but does not prove, FLORES's English origin favouring the pivot.

Only aggregate scores are published here. No sentences, translations or English intermediates are included.
