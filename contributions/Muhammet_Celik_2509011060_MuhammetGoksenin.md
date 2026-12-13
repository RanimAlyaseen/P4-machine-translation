# Muhammet Çelik — baseline models

- **Student ID:** `2509011060`
- **GitHub:** `MuhammetGoksenin`
**Status:** Draft assembled from repository evidence; please review.

## Documented work

- Implemented and ran the NLLB-200 distilled 600M baseline routes in both Persian → Korean and Korean → Persian: B1 direct and B2 through English. The English intermediate is preserved privately for pivot diagnostics.
- Produced predictions for the frozen in-domain, WikiMatrix and FLORES-200 devtest sets. The runs use the pinned model revision and record decoding settings, hardware and per-run diagnostics. See [PR #19](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/19) and the [baseline record](../results/baselines/README.md).
- Addressed review points concerning test-free smoke checks, checkpoint reuse safeguards, historical checkout provenance and the status of recovered generation-limit identifiers.

## Limitations

The historical baseline predictions were generated on a T4 with FP16 and batch size 16; their raw timings must not be directly compared with fine-tuned prediction runs on another device and precision. The earlier test-set smoke exposure and the absence of a fresh unmodified T4 reproduction are documented in the baseline record. Recovered cap IDs are diagnostic candidates, not proven original IDs.
