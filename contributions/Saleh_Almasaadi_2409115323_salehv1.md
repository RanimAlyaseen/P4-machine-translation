# Saleh Almasaadi — Evaluation and Statistics

- **Student ID:** `2409115323`
- **GitHub:** `salehv1`
- **Role:** Person 4 — Evaluation and Statistics

**Status:** Completed. The mandatory four-system evaluation, statistical analysis, computational performance analysis, scientific reporting and scoped repository verification are complete. The public evaluation implementation was merged in PR #30, and the final aggregate evaluation results were merged in PR #32.

## Responsibilities

Person 4: automatic and semantic evaluation, statistical analysis, computational performance analysis, human–LLM agreement methodology, scientific reporting, reproducibility and final evaluation verification.

## Completed contributions

### 1. Automatic translation evaluation

- Evaluated B1, B2, E1 and E2 in both Persian-to-Korean and Korean-to-Persian directions.
- Evaluated all four systems across in-domain, WikiMatrix cross-domain and FLORES-200 devtest datasets.
- Completed evaluation of 24 experimental conditions covering 24,504 predictions.
- Implemented corpus BLEU and chrF++ evaluation with direction-appropriate tokenization and reference alignment.
- Verified prediction membership, sample alignment and preservation of empty or whitespace-only predictions.
- Confirmed that all 14 whitespace-only predictions were retained in the evaluation.
- Reproduced previously calculated baseline metrics.
- Independently reconciled the final lexical evaluation scores.

### 2. Semantic evaluation

- Implemented LaBSE-based prediction-reference and prediction-source semantic similarity.
- Evaluated all four mandatory systems across both directions and all three test sets.
- Calculated 49,008 semantic similarity values.
- Performed numerical reproducibility checks using frozen baseline predictions.
- Documented semantic similarity as a proxy rather than a replacement for human judgment.
- Retained the methodological limitations associated with semantic filtering and evaluation.

### 3. Statistical analysis

- Implemented paired bootstrap confidence intervals using 10,000 iterations.
- Implemented paired approximate randomization significance testing using 10,000 iterations.
- Applied Holm multiple-comparison correction using explicitly defined hypothesis families.
- Completed all 72 mandatory primary statistical hypotheses, organized into two families of 36 hypotheses, one per lexical metric.
- Completed 24 separate in-domain sensitivity hypotheses without modifying the frozen primary evaluation sets.
- Verified the consistency of the 48 published headline hypotheses with the full primary statistical results.
- Completed 192 numerical rounding checks and 336 statistical decision checks without discrepancies.
- Distinguished statistical nonsignificance from evidence of equivalence.
- Documented the limitations of single-seed experiments and causal attribution to semantic filtering.

### 4. Computational performance analysis

- Analyzed the matched speed benchmark executed and delivered by Raneem.
- Reconciled 72 repetition-level timing blocks covering 3,456 timed prediction executions.
- Compared latency, throughput and repetition variability across all four systems.
- Verified that E2 required approximately 37.17% less time than B2, corresponding to approximately 1.59 times the throughput under the matched benchmark conditions.
- Examined translation quality and computational performance trade-offs.
- Retained the benchmark's hardware, sampling, adapter and measurement limitations.
- Distinguished matched speed measurements from historical quality prediction environments.

### 5. Human evaluation and LLM agreement analysis

- Prepared stratified, blinded B1/B2 calibration materials covering 50 bilingual pairs and 100 directional evaluation items.
- Developed the proposed three-round LLM judging protocol.
- Defined human–LLM agreement reporting procedures and privacy safeguards.
- Coordinated evaluation requirements with the reviewer workstream.
- Independently verified the frozen human evaluation eligibility criteria.
- Reconciled the 74 VALID and 26 UNCERTAIN reference classifications and the resulting 70-item primary human preference subset.
- Independently verified the FLORES LLM judging records delivered by Raneem.
- Reconciled 204 LLM judgments across Claude and Jev.
- Standardized human–LLM agreement calculations using identical eligible items and decoded system-level labels.
- Verified the following exploratory Cohen's kappa results:

| Judge | Persian → Korean | Korean → Persian |
|---|---:|---:|
| Claude | 0.737 | 0.563 |
| Jev | 0.124 | 0.155 |

- Conducted position-consistency, reference-conditioned agreement and matched-subset sensitivity analyses.
- Documented judging coverage, protocol deviations and methodological limitations.

Human preference judgments and external LLM judging were conducted by the corresponding reviewers and Raneem. Person 4's contribution concerns preparation, methodology, independent verification, statistical analysis and reporting.

### 6. Scientific reporting and reproducibility

- Prepared consolidated evaluation tables, statistical summaries and scientific figures.
- Prepared a full scientific evaluation notebook and private recovery packages.
- Developed a separate synthetic-only methodology notebook for public reproducibility.
- Validated the evaluation engine through 79 regression tests.
- Verified the synthetic notebook in both Colab and Windows.
- Defined and documented statistical family membership.
- Separated restricted research artifacts from the public implementation.
- Prepared authenticated aggregate handover packages with SHA-256 manifests.
- Delivered final evaluation evidence and scientific documentation recommendations to the team.

### 7. Final repository and experiment-record verification

- Independently reconciled all 46 mapped published evaluation artifacts against the authenticated evaluation handover, confirming byte-identical content.
- Verified all 24 published experiment records against the underlying evaluation evidence.
- Completed the following experiment-record checks:

| Verification category | Passed |
|---|---:|
| Quality score checks | 72/72 |
| Configuration checks | 252/252 |
| Generation diagnostic structural checks | 72/72 |
| Statistical value checks | 180/180 |
| Reference-system description checks | 12/12 |
| **Total** | **588/588** |

- Identified no numerical discrepancies within the defined reconciliation scope.
- Distinguished reported generation diagnostics from independently reproduced generation counts.
- Reviewed scientific interpretations and identified documentation corrections.
- Conducted targeted repository privacy screening across a pinned 286-file snapshot, combining previous screening evidence with incremental checks of 15 added or modified files.
- Found no matches against the screened private text, identifier and credential categories in the changed files.
- Prepared a final aggregate-only verification handover containing 17 authenticated payload files and a SHA-256 manifest.

The privacy screening was limited in scope and does not constitute comprehensive anonymization, historical Git clearance or dataset licensing authorization.

## Principal scientific findings

- E1 and E2 achieved statistically significant in-domain improvements over B1 in both translation directions.
- E1 and E2 outperformed B2 significantly across all 16 web-mined lexical comparisons.
- B2 achieved the highest observed BLEU and chrF++ scores on FLORES devtest in both directions.
- None of the eight FLORES lexical comparisons between the fine-tuned systems and B2 survived Holm correction.
- None of the 12 primary E2 versus E1 comparisons survived Holm correction.
- A causal benefit from semantic filtering was therefore not established.
- E2 demonstrated a favorable observed speed–quality trade-off relative to B2 on the web-mined evaluation sets.
- Human–LLM agreement results remain exploratory and apply only to B1 versus B2.

## Implementation and published artifacts

- [Evaluation engine](../scripts/evaluate.py)
- [Regression tests](../tests/test_evaluate.py)
- [Evaluation and statistics notebook](../notebooks/06_Evaluation_and_Statistics.ipynb)
- [Synthetic demonstration configuration](../configs/evaluation_synthetic_demo.json)
- [Statistical family membership](../configs/statistical_family_membership.json)
- [Evaluation methodology](../docs/evaluation_methodology.md)
- [Team matched speed benchmark](../docs/matched_speed_benchmark.md)
- [Final evaluation results](../results/evaluation/README.md)
- [Experiment records](../results/experiment_records/README.md)
- [Scientific limitations register](../results/evaluation/limitations_register.csv)

### Relevant merged pull requests

- [PR #30 — Evaluation implementation](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/30)
- [PR #32 — Final four-system evaluation aggregates](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/32)
- [PR #35 — Standardized human–LLM agreement](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/35)
- [PR #36 — Experiment records](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/36)

## Collaboration and attribution

The evaluation used dataset engineering and baseline prediction artifacts delivered by the corresponding team members.

- **Tasneem:** Dataset engineering, preparation and verification.
- **Muhammet Göksenin:** Baseline model execution and prediction artifacts.
- **Raneem:** E1/E2 fine-tuning, fine-tuned predictions, matched speed benchmark execution and external LLM judging.
- **Azza:** Reviewer coordination and linguistic error-analysis workstream following the team responsibility exchange.
- **Saleh:** Evaluation implementation, numerical and statistical analysis, agreement methodology and verification, computational performance analysis, scientific reporting, reproducibility and final evaluation reconciliation.

This contribution concerns evaluation implementation, analysis, verification and reporting rather than claiming ownership of separate team workstreams.

## Remaining limitations

- Human and LLM preference evaluation covers B1 versus B2 only.
- Human–LLM agreement is exploratory, based on 17 FLORES pairs per direction and one human target-language reader per direction.
- The 26 UNCERTAIN reference classifications remain unresolved.
- Reference English glosses were derived through reciprocal source glosses rather than independently elicited reference translations.
- In-domain items were excluded from external LLM judging because applicable sharing rights remain unconfirmed.
- WikiMatrix external evaluation clearance is conditional, and specific Jev/OpenCode provider data-processing terms remain unverified.
- Optional E3 experiments were not performed.
- E1 and E2 were trained using a single seed and differ in selected training content.
- Statistical nonsignificance does not establish equivalence.
- Historical baseline and fine-tuned predictions used different hardware and numerical precision; their effects were not independently isolated.
- Some checkpoint, inference-code and canonical dataset provenance checks remain unresolved.
- Generation-limit counts were structurally verified but not independently reproduced.
- Fresh-environment reproducibility has not been independently established.
- Comprehensive dataset licensing, historical repository privacy and publication clearance remain unresolved.
- The full primary hypothesis family was amended after baseline results were available and should not be described as preregistered.

## Publication and evidence

The public repository contains the merged evaluation implementation, regression tests, synthetic demonstration materials, methodology documentation, aggregate experimental results, statistical summaries and scientific figures.

Actual translation records, sentence-level predictions, private provenance identifiers, reviewer responses, checkpoints and restricted research artifacts are maintained separately under applicable access restrictions.

The final evaluation aggregates and experiment records have been independently reconciled within the documented verification scope, with no numerical discrepancies.

Local execution and regression checks passed in the tested environments. Independent review of the complete private experimental evidence and fresh-environment reproducibility remain outstanding.

**Final status: Person 4's mandatory technical evaluation, statistical analysis, scientific reporting and scoped verification responsibilities are complete.**
