# Evaluation Methodology and Reproducibility

## Publication scope

This contribution contains the evaluation engine,
regression tests, planned statistical family membership
and a standalone synthetic methodology notebook.

Aggregate evaluation results and figures are published in
[`results/evaluation`](../results/evaluation/README.md). Checkpoints,
sentence-level data, reviewer responses and private provenance
evidence are maintained separately.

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

The evaluation tests and synthetic demonstration were
verified in a Windows Python 3.13.17 environment.

Install the verified evaluation-specific packages:

```bash
python -m pip install numpy==2.4.6 pandas==2.2.3 sacrebleu==2.5.1 scipy==1.18.1 statsmodels==0.15.0 nbformat==5.11.1 ipython==9.19.1
```

These versions describe the verified evaluation environment,
not a replacement for the shared repository requirements.txt.

The shared project requirements may specify different versions.
In particular, the verified Windows evaluation environment
used SciPy 1.18.1 rather than the shared SciPy 1.16.3 pin.

Use a separate virtual environment when reproducing this
evaluation-specific setup.

Check installed dependency consistency with:

```bash
python -m pip check
```

An appropriate Jupyter frontend is additionally required
for interactive notebook execution.

Semantic embedding inference requires additional model
dependencies, including PyTorch and sentence-transformers,
and is not executed by the synthetic demonstration.

The regression tests and synthetic notebook were verified
in the existing evaluation environment. A fresh installation
of this exact dependency command has not been independently
verified.

On 13 December 2026 a separate clean Windows Python 3.11 environment
installed the repository `requirements.txt`; `pip check` passed and
`python -m unittest discover -s tests` ran 213 tests with one skipped
Windows symlink test. The 79 evaluation tests also passed. The environment
resolved PyTorch 2.15.0+cpu, so this is a CPU install and test check, not a
fresh CUDA installation, GPU training run, or full experiment reproduction.
This is distinct from the Python 3.13 evaluation-specific command above.


## Regression tests

From the repository root:

```bash
python -m unittest discover -s tests -p "test_evaluate.py" -v
```

## Reproducing a lexical score with authorized private inputs

The committed engine provides `score` and `compare` subcommands. For
example, from PowerShell, with the private frozen in-domain reference and
E1 Persian-to-Korean prediction CSV available locally:

```powershell
$reference = 'PATH_TO_PRIVATE/test_in_domain.csv'
$prediction = 'PATH_TO_PRIVATE/E1_fa_ko_in_domain.csv'
$refHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $reference).Hash
$predHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $prediction).Hash
python scripts/evaluate.py score --config configs/evaluation_rc3_reproduction.json --references $reference --predictions $prediction --system E1 --direction fa_ko --split in_domain --reference-sha256 $refHash --prediction-sha256 $predHash --output 'PATH_TO_PRIVATE/new_e1_score.json'
```

The output must not already exist. The tool checks input fingerprints and
aligns rows by sample ID. It retains empty model outputs. The output is an
aggregate JSON, but keep it private until its contents are reviewed. On
13 December this command reproduced E1 in-domain fa→ko BLEU 40.9102876642
and chrF++ 34.7150811367 from local private files, consistent with the
published aggregate. The reference and prediction hashes calculated above
verify the selected local files have not changed during evaluation; they do
not by themselves establish historical inference-time provenance.

Repeat with each system, direction and split to score other conditions;
consult `python scripts/evaluate.py score --help` and `compare --help`.
## Rebuilding the lexical results tables

`scripts/assemble_evaluation.py` rebuilds the lexical tables in one run from
the frozen references and the 24 saved prediction files, using only the
functions in `scripts/evaluate.py` and the settings in
`configs/evaluation_rc3_reproduction.json`:

```powershell
python scripts/assemble_evaluation.py --config configs/evaluation_rc3_reproduction.json --references-dir PATH_TO_PRIVATE/processed/standard --predictions-dir PATH_TO_PRIVATE/predictions --output-dir PATH_TO_PRIVATE/new_run --compare-to results/evaluation
```

It writes `quality/four_system_automatic_metrics.csv`,
`statistics/four_system_primary_statistical_results.csv` (both Holm families
of 36, with strict membership validation),
`statistics/four_system_statistical_family_summary.csv` and an input hash
manifest. With `--compare-to` it diffs every shared cell against the
published tables and exits with status 1 on any difference. The output
folder must not already exist and should stay outside the repository.

On 14 December 2026 the script was run in a clean Python 3.11 environment
with the pinned numpy 2.4.6, pandas 2.2.3, scipy 1.16.3 and sacrebleu 2.5.1.
All 24 metric rows, all 72 hypothesis rows and the family summary matched
the published files: 2,312 values compared, 0 differences (tolerance 1e-9).
The inputs were the restricted RC3 test files, the B1/B2 prediction package
and the saved E1/E2 predictions; their hashes are kept in the private run
record.

This script was written after the evaluation, to make the published tables
regenerable; it is not the original private code used to assemble them. It
does not cover LaBSE semantic metrics, the sensitivity analysis, the speed
tables, the reviewer-preference tables or the figures, which remain as
published. `tests/test_assemble_evaluation.py` checks it on invented data.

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
