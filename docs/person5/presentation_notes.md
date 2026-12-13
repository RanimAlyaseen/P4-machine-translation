# Person 5 presentation notes

This is an evidence-bounded outline for the project presentation. Replace the pending sections only after Saleh signs off the final evaluation and the reviewer process is complete. Keep sentence-level examples and all reviewer materials private unless their specific sharing is authorized.

## Suggested 5–7 minute contribution

### 1. Question and comparison (about 30 seconds)

We study Persian↔Korean translation with two approaches: direct translation and a two-step English pivot. The project also fine-tunes direct models under two training-data conditions. Treat direct-versus-pivot and fine-tuning comparisons as separate experiments; the existing B1/B2 reviewer forms assess the baseline pair only.

### 2. Data and release correction (about 45 seconds)

The RC3 release is the frozen corrected release used for the completed E1/E2 runs. Its public record reports seven confirmed leakage removals from the training pool; E1 had four replacements, E2 had two, and E3 was unchanged. The evaluation files were not modified. This is a bounded audit result, not proof that every form of semantic leakage or pretraining exposure is absent. The three evaluation sets are in-domain, WikiMatrix cross-domain, and FLORES devtest; older TED2020 notes are stale.

### 3. Training and checkpoint selection (about 45 seconds)

E1 and E2 each trained for three epochs with the same documented run settings and one seed. Checkpoints were selected using the equal-weight macro of the two directional validation chrF++ scores: E1 epoch 1 and E2 epoch 3. These are validation-based selection results, not final test-quality conclusions. E3 was not trained.

### 4. What is complete and pending (about 45 seconds)

The E1/E2 predictions are complete and cover both directions on the three frozen test sets. Final test metrics, uncertainty/significance analysis and human/LLM evaluation are still pending in the public run record. Therefore the presentation should not claim that a fine-tuned system beats a baseline or that one approach is the overall winner.

### 5. Operational speed result (about 60 seconds)

The matched laptop benchmark measured B1, B2, E1 and E2 on the same sampled inputs and setup. Averaged over three repeats and all three test splits, times per 144 source sentences were:

| System | Persian→Korean | Korean→Persian |
| --- | ---: | ---: |
| B1 direct | 30.59 s | 29.17 s |
| B2 via English | 54.88 s | 54.93 s |
| E1 direct | 44.11 s | 38.04 s |
| E2 direct | 34.03 s | 34.97 s |

On this sample, each direct route was faster than B2. This is a descriptive operational measurement from 48 pairs per split, three repeats and one laptop—not a universal latency claim or a statistical quality result. E1 had more repeat variability; background activity and generation warnings were recorded as limitations.

### 6. Human review and linguistic analysis (pending) (about 60 seconds)

The supplied blinded forms contain 50 pairs and 100 directional items. The packet audit confirms structure and field alignment, but all response fields are blank. Reviewer availability and permission to share the sentence material are unresolved. Until those are confirmed and review is completed, describe human preference, reference quality and linguistic error findings as pending. Once authorized evidence exists, report the sample, direction, domain, denominators, uncertain cases and reference concerns; keep targeted diagnostic examples separate from the calibration sample.

### 7. Limitations and next steps (about 30 seconds)

One seed per trained condition, a small number of validation epochs, finite test domains, unresolved source-rights/sharing clearance and pending human calibration limit the conclusions. Next: complete final per-direction/per-domain metrics with Saleh, resolve review permissions and reviewer availability, finish the blind review and reference checks, then add only supported aggregate findings and cleared examples.

## Public claims supported now

- E1 and E2 training and predictions were completed; E3 was not run.
- The selected checkpoints are E1 epoch 1 and E2 epoch 3 based on the documented validation rule.
- The RC3 record reports seven confirmed overlap removals and preserves the frozen evaluation files.
- The matched benchmark's direct systems were faster than B2 on the measured sample, with the stated operational limits.
- Reviewer packet structure was audited; no reviewer answers have been collected in the supplied forms.

## Claims to hold until evidence is available

- Any winner, improvement, equivalence, or final model-quality claim.
- Statistical significance or a generalizable performance difference.
- Human validation, reviewer agreement, reference corrections, or language-specific error rates.
- Any assertion that the Persian–Korean pair has never been studied.
- Public sentence examples, reviewer content, or distribution of corpus-derived text.

## Sources for slide footnotes

- [RC3 training run record](../rc3_training_run_results.md)
- [RC3 release summary](../rc3/README.md)
- [RC3 access and permissions](../rc3/ACCESS_AND_PERMISSIONS.md)
- [Matched speed benchmark](../matched_speed_benchmark.md)
- [Research references and methodological caveats](requirements_and_research.md)
- [Linguistic error analysis protocol](error_analysis.md)

## Fill-in block after evaluation is signed off

| Result | Direction | Split/domain | n and denominator | Estimate/uncertainty | Source |
| --- | --- | --- | --- | --- | --- |
| Final automated quality comparison | | | | | |
| Corrected paired test | | | | | |
| Blind human preference / ties / review | | | | | |
| Reference concerns and disposition | | | | | |
| Confirmed linguistic error patterns | | | | | |

