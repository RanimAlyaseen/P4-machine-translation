# Raneem Alyaseen — fine-tuning, reproducibility and speed

- **Student ID:** `2309115360`
- **GitHub:** `RanimAlyaseen`

## Fine-tuning and predictions

After Azza and I exchanged responsibilities, I ran the E1 and E2 bidirectional LoRA fine-tuning experiments on the corrected RC3 datasets with the NLLB-200 distilled 600M base. Each condition used 5,000 sentence pairs expanded into both directions. I applied the shared validation checkpoint rule: the highest equal-weight mean of directional validation chrF++, with the earlier epoch selected on an exact tie. E1 selected epoch 1 and E2 selected epoch 3. These are validation results; the final test-set comparisons are in [results/evaluation](../results/evaluation/README.md).

I generated private predictions for both systems, both directions and the three frozen test sets. I checked their IDs against the baseline files and documented 11 E1 and three E2 whitespace-only outputs, retaining them in the evaluation. The training and prediction safeguards and the aggregate run record are in [PR #25](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/25) and [the training record](../docs/rc3_training_run_results.md).

## Matched speed and cross-group test

I ran the matched B1/B2/E1/E2 speed benchmark on one RTX 5070 laptop using the same sampled inputs, FP32, batch size and decoding settings, including both pivot legs. It consists of three repeats for 48 pairs per test split and direction. The findings and limitations, including E1 variability and brief concurrent CPU activity, are in the [benchmark record](../docs/matched_speed_benchmark.md). These timings do not establish translation quality or universal deployment speed.

I also prepared the offline, synthetic-example [cross-group screening test](../cross_group_test/README.md), merged in [PR #26](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/26). The tool flags possible number and annotated-name changes. The exchange with group DSU (Simplified Chinese–Turkish) is complete. DSU ran our test on their Chinese → Turkish FLORES+ devtest outputs (1,012 sentences): M2M100 direct had 78 possible number mismatches and NLLB direct had 91. We ran DSU's test (empty outputs, unchanged source copies, unusual length ratios, system differences) on our B1 vs B2 and E1 vs E2 outputs: 12 comparisons in both directions across all three test sets. It detected the already known E1/E2 whitespace-only outputs. The aggregate record is in [results/cross_group_exchange](../results/cross_group_exchange/README.md), merged in [PR #31](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/31). Flags from both tests are screening signals, not confirmed translation errors; human review of them was not done.

## LLM judge runs

Using Saleh's blinded review forms and his three-round protocol, I wrote the Jev runner (`jev_test.py`, kept private). I then ran Claude and Jev (`jev-1.13-free` via OpenCode, the bonus judge) on the 17 FLORES-200 pairs of the 50-pair sample, in both directions, for B1 vs B2. The three rounds were: original order; swapped order in a new session; original order with the reference. Only FLORES items (CC BY-SA 4.0) were sent to external services. In-domain CCMatrix and MultiCCAligned items were excluded because their redistribution rights are unconfirmed.

Agreement with the human target-language preferences (round 3, eligible items): Claude 11/13 (κ = 0.737) for fa→ko and 10/14 (κ = 0.563) for ko→fa; Jev 7/13 (κ = 0.124) and 7/14 (κ = 0.155). Both judges are scored on the same eligible items (VALID references, REVIEW excluded, ties kept), with labels decoded to B1/B2/TIE; Saleh independently verified these figures. Position consistency after the A/B swap, counting substantive decisions only: Claude 16/17 (fa→ko) and 13/17 (ko→fa), with all 34 items comparable; Jev 8/16 and 7/8, with 24 of 34 items comparable (REVIEW is not a preference). Saleh verified these figures. They are exploratory, given the small sample and one human rater per direction. Claude ran in claude.ai incognito chats, one fresh chat per round, judging the items of a round in batches; the interface showed "Opus 5.5 High" and the backend version is not available. Jev received one request per item with simplified structured instructions, and provider-side session independence could not be verified. E1/E2 were not judged.

## Review and documentation

I reviewed the baseline handoff, created private reviewer packets and instructions based on the agreed 50-pair sample, and updated the main README to distinguish completed work from pending results in [PR #27](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/27). Reviewer judgments were made by the target-language readers, not by me.
