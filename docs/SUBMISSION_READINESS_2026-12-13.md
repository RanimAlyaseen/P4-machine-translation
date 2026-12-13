# Submission readiness audit — 13 December 2026

This is a point-in-time check, not an independent reproduction of every project result or a claim that the final submission is complete.

**Historical snapshot:** The pending tasks listed below describe the earlier checkout at `4008752`. Several were completed later, including final E1/E2 evaluation, the cross-group exchange and the reviewer handoff. For current results and outstanding qualifications, use the [main README](../README.md) and [final evaluation record](../results/evaluation/README.md).

**Later clean-install check:** On Windows with Python 3.11, the repository's pinned requirements installed into a separate virtual environment, `pip check` passed, and 213 tests ran successfully with one symlink test skipped. The resolved PyTorch build was CPU-only. This does not establish fresh CUDA or full experiment reproducibility; see [evaluation methodology](evaluation_methodology.md).

## Repository and tests

- Cloned `main` into a separate fresh checkout at `4008752` for inspection. The public repository contains code, documentation, aggregate data and artificial cross-group examples. The restricted RC3 files, model checkpoints and sentence-level model predictions are not part of the tracked paths identified by this audit.
- The full unittest discovery ran **124 tests: 123 passed and one Windows symlink test was skipped** because symlink creation requires Developer Mode or elevated privileges. This used the existing GPU Python environment plus selected system-site packages (including scikit-learn, SciPy and Matplotlib). It was not a clean installation of the exact pinned requirements, and it did not independently reproduce model training or final evaluation.
- A full test-discovery attempt in the GPU environment alone produced import errors because its dataset-test dependencies were not installed. This does not establish that a proper fresh environment installed from the requirements will fail, and the combined-environment run does not establish that it will succeed. A clean pinned-environment installation and independent final evaluation remain unverified.
- Removed a duplicate `safetensors` entry without changing its pinned version, and corrected the README dependency count. The pinned dependency set itself was not changed or newly validated.

## Privacy and reproducibility

- Checked tracked paths and CSV headers for common private/prediction/checkpoint names and sentence-level data columns. The cross-group examples are synthetic; the two corpus-inventory CSVs with `source` and `target` columns contain language codes. A limited pattern scan of tracked text-like files (under 5 MB) found no matches for common GitHub, OpenAI, AWS and private-key patterns. This is not a comprehensive privacy, secret or licensing audit.
- Added ignore patterns for conventionally labeled private files and folders. Git ignore rules do not protect all sensitive material or prevent forced additions. Review every staged file before committing.
- The README distinguishes completed RC3/B1/B2/E1/E2 work and the matched speed benchmark from preliminary results. It records the quality-comparison precision difference, single-laptop speed limitations, source-rights uncertainty and historical test-set exposure.

## Still needed for the final project submission

- Obtain and verify final E1/E2 quality metrics, the comparison family and Holm-adjusted results, and the evaluation code and figures. Retain the full frozen sets for primary results and label the two-item sensitivity analysis separately.
- Complete and document the three-round LLM judge and independent human calibration, or explicitly report the professor-approved fallback and its limitations. Check reference issues, actual reviewer participation, exclusions and per-direction denominators.
- Finish the review and linguistic error analysis and update the individual contribution entries with verified work. The Person 5 handoff PR #23 was open when this audit began.
- If available, complete the cross-group exchange; the tool exists, but the exchange itself is not claimed as completed.
- Confirm dataset and sentence-level sharing permissions. Do not publish or upload restricted data, per-item outputs, reviewer information or checkpoints without applicable permission.
- Verify the class sheet, exact project-brief record format if available, and final artifacts before the deadline. Blackboard displayed one submission per group due 14 December 2026 at 09:00 UTC+3, with no late submission; it instructs the team to put the repository URL first followed by the PPTX.

The working experiment-record tables are kept separately until final scores and human results are available. No grade or world-best result is claimed.
