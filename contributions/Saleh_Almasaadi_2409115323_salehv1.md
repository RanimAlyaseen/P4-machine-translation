# Saleh Almasaadi — evaluation and statistics
- **Student ID:** `2409115323`
- **GitHub:** `salehv1`

**Status:** Evaluation implementation and four-system experimental analysis completed locally. Public code submission is pending final review and authorization.

## Responsibilities

Person 4: evaluation, statistical analysis, computational performance analysis, scientific reporting and reproducibility.

## Completed contributions

### 1. Automatic translation evaluation

- Evaluated B1, B2, E1 and E2 in both Persian-to-Korean and Korean-to-Persian directions.
- Evaluated the systems across in-domain, cross-domain and FLORES-200 test sets.
- Implemented corpus BLEU and chrF++ evaluation with direction-appropriate reference alignment.
- Verified prediction membership, sample alignment and preservation of empty or whitespace-only predictions.
- Reproduced previously calculated baseline metrics.

### 2. Semantic evaluation

- Implemented LaBSE-based prediction-reference and prediction-source semantic similarity.
- Evaluated all four mandatory systems.
- Performed numerical reproducibility checks using the frozen baseline predictions.
- Documented semantic similarity as a proxy rather than a replacement for human judgment.

### 3. Statistical analysis

- Implemented paired bootstrap confidence intervals.
- Implemented paired approximate randomization significance testing.
- Applied Holm multiple-comparison correction using explicitly defined hypothesis families.
- Completed the mandatory four-system primary statistical comparisons.
- Conducted a separate in-domain sensitivity analysis without modifying the frozen primary evaluation sets.
- Distinguished statistical nonsignificance from evidence of equivalence.

### 4. Computational performance analysis

- Analyzed the matched speed benchmark executed and delivered by Raneem.
- Reconciled repetition-level timings with aggregate benchmark summaries.
- Compared latency, throughput and repetition variability.
- Examined translation quality and computational performance trade-offs.
- Retained the benchmark's hardware, sampling and measurement limitations.

### 5. Human evaluation preparation

- Prepared stratified, blinded B1/B2 calibration materials.
- Developed a proposed three-round LLM judging protocol.
- Defined human-AI agreement reporting procedures and privacy safeguards.
- Coordinated evaluation requirements with the reviewer workstream.

Human reviewer responses and external LLM judging are not claimed as completed.

### 6. Scientific reporting and reproducibility

- Prepared consolidated evaluation tables, statistical summaries and scientific figures.
- Prepared a full scientific evaluation notebook and private recovery package.
- Developed a separate synthetic-only methodology notebook for public reproducibility.
- Validated the evaluation engine through 79 regression tests.
- Verified the synthetic notebook in both Colab and Windows.
- Separated restricted research artifacts from the public implementation candidate.

## Implementation artifacts

- [Evaluation engine](../scripts/evaluate.py)
- [Regression tests](../tests/test_evaluate.py)
- [Evaluation and statistics notebook](../notebooks/06_Evaluation_and_Statistics.ipynb)
- [Synthetic demonstration configuration](../configs/evaluation_synthetic_demo.json)
- [Statistical family membership](../configs/statistical_family_membership.json)
- [Evaluation methodology](../docs/evaluation_methodology.md)
- [Team matched speed benchmark](../docs/matched_speed_benchmark.md)

## Collaboration and attribution

The evaluation used dataset engineering and baseline prediction artifacts delivered by the corresponding team members.

E1/E2 fine-tuning and matched benchmark execution were completed by Raneem. The reviewer and linguistic error-analysis workstream is handled by Azza following the team responsibility exchange.

This contribution concerns evaluation implementation, analysis, verification and reporting rather than claiming ownership of those separate workstreams.

## Remaining limitations

- Human B1 vs B2 preferences are complete. Human–LLM agreement is exploratory: Raneem ran this protocol with Claude and Jev on 17 FLORES pairs per direction (see [results/evaluation](../results/evaluation/README.md)).
- In-domain items were not sent to external LLMs because their redistribution rights are unconfirmed.
- Optional E3 experiments are not included in the completed mandatory evaluation.
- Some checkpoint, inference and dataset provenance checks remain unresolved.
- Dataset licensing and publication permissions require confirmation.
- Experimental findings remain subject to these limitations.

## Publication and evidence

Actual translation records, sentence-level predictions, private provenance identifiers, reviewer responses, checkpoints and internal research artifacts are maintained separately.

Experimental reports and figures are available in the private research package, subject to applicable access permissions.

The public implementation candidate contains code, regression tests, planned statistical membership, methodology documentation and invented demonstration examples.

Local execution and regression checks have passed. Independent team review of the complete private experimental evidence remains outstanding.
