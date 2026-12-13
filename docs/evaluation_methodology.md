# Evaluation Methodology and Reproducibility

## Publication scope

This contribution contains the evaluation engine,
regression tests, planned statistical family membership
and a standalone synthetic methodology notebook.

Actual evaluation records, experimental results,
figures, checkpoints, reviewer responses, internal
audit findings and private provenance fingerprints
are maintained separately.

## Implementation

- `scripts/evaluate.py`: evaluation engine.
- `tests/test_evaluate.py`: regression tests.
- `configs/evaluation_synthetic_demo.json`: synthetic settings.
- `configs/statistical_family_membership.json`: planned hypothesis membership.
- `notebooks/06_Evaluation_and_Statistics.ipynb`: synthetic demonstration.

## Evaluation methodology

The research compares pretrained direct translation,
English-pivot translation, unfiltered direct fine-tuning
and quality-filtered direct fine-tuning.

The methodology includes corpus BLEU, chrF++, semantic
similarity, paired bootstrap confidence intervals,
paired approximate randomization, Holm correction,
sensitivity analysis and matched computational performance.

Human evaluation and external LLM judging require
separate review and authorization.

## Dependencies

Use a compatible Python environment and the relevant
dependencies from the repository requirements.txt.

The evaluation-specific dependencies include:

- numpy
- pandas
- scipy
- sacrebleu
- statsmodels
- nbformat

The previously verified Windows evaluation environment
used Python 3.13, SacreBLEU 2.5.1, pandas 2.2.3,
NumPy 2.4.6 and statsmodels 0.15.0.

Semantic embedding inference requires additional model
dependencies and is not executed by the synthetic demo.

## Regression tests

From the repository root:

```bash
python -m unittest discover -s tests -p "test_evaluate.py" -v
```

## Synthetic notebook

Execute the notebook cells in order.

All demonstration examples are invented. The synthetic
demonstration uses 200 resampling iterations, rather
than the 10,000 iterations specified for the actual
experimental procedures.

No translation model or semantic embedding model is
downloaded by the demonstration.

## Research integrity

The statistical family membership describes planned
comparisons, not current experiment completion status.

Historical planning protocols and authenticated
experimental records are maintained separately.

This contribution does not establish that all
provenance, licensing and human evaluation requirements
have been resolved.

Nonsignificant differences do not establish equivalence.
