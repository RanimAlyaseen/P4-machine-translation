# Prediction generation-limit tracking

`scripts/predict.py` records input truncation and output-token-budget candidates per sample in its private JSON reports. It ignores the initial decoder-start token, uses the first generated EOS to identify the actual output end, and does not count batch padding as generated content. EOS at the last available token position counts as reaching the budget. An output that reaches the budget is a **diagnostic candidate**, not proof of truncation: it may have ended naturally or have had EOS forced at the boundary. Repetition is a separate observation.

Reports contain `input_truncated_ids`, `generation_limit_hit_ids`, their counts and failed IDs; the lists contain sensitive sample identifiers and must remain in approved private storage. Failed retries have no inferred truncation/limit flag. Individual outputs and reports must not be committed to the public repository. This change applies only to predictions generated using this version of the script. It cannot reconstruct historical token flags from Person 2's baseline files.

Synthetic tests cover early EOS in a padded batch, EOS at the budget, missing EOS, EOS equal to pad, multiple EOS IDs, invalid settings, retry failure and per-item alignment. Run:

```sh
python -m unittest discover -s tests -p 'test_prediction_limits.py' -v
```

The implementation assumes the project's NLLB encoder-decoder generation uses a one-token decoder start. If the model architecture or decoding prefix changes, revalidate that assumption. Existing batch timing uses a different configuration from Person 2's FP16 batch-16 baseline; do not interpret it as a controlled latency comparison without a separate matched benchmark.
