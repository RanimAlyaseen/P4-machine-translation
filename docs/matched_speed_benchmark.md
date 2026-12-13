# Matched speed benchmark

The historical B1/B2 and E1/E2 prediction logs used different hardware, precision and batch sizes. Do not directly compare their recorded latencies. This benchmark runs B1 (direct base), B2 (base through English), E1 and E2 on the same machine with the same model revision, FP32, decoding parameters and sampled inputs. Adapter weights are loaded simultaneously into one PEFT wrapper; the base runs with adapters disabled and fine-tuned runs use the unmerged adapter. Model loading and adapter switching are excluded from timing.

For each of the three frozen test sets, sample 48 pairs uniformly without replacement using documented deterministic seeds. Use the identical sample and order for both directions and all four systems. Run three repeat blocks with deterministic shuffled system order; warm up once per system, direction and split. Use batch size 4, beam 4, maximum input 512, maximum new tokens 128, no sampling and length penalty 1.0. CUDA synchronization brackets generation timing, and end-to-end timing includes input tokenization, transfer, output decoding and, for B2, both translation legs and the intermediate English text. End-to-end does not include one-time model loading or adapter switching.

Report each direction and split separately. Compare within the same repeat and report all repeats or a suitable summary with variability. Tokenized output lengths, CPU work, GPU load and device temperature influence throughput; these measurements are a fixed-sample operational comparison, not model quality, universal deployment latency or a substitute for rigorous statistical inference. Only three repeats on one laptop and a subset of data are measured. The benchmark does not save generated translations. Sample IDs, input hashes and per-run details are private; release only permitted aggregates. Source-rights and sharing restrictions remain applicable.

Run only with a private corrected RC3 data root, local pinned model, and locally retained E1/E2 adapters. Provide a fresh private output directory outside the public repository. The script records input and adapter hashes but does not independently enforce the pinned base revision or a privacy boundary; verify inputs and output paths before running. See `python scripts/matched_speed_benchmark.py --help` for arguments. A one-sentence GPU smoke test exercised all 24 model/direction/split combinations before the full run. A complete run writes `benchmark_summary.json`; `partial_records_PRIVATE.json` and `sample_manifest_PRIVATE.json` are not evidence of a finished benchmark and must not be made public. Record the exact commit and code hash with results.

## Completed laptop run

On 13 December 2026, all 72 measurement blocks finished without a reported error. Three test splits contributed 48 fixed pairs each. The table aggregates all three splits for each direction: values are seconds per 144 source sentences, averaged over the three repeats.

| System | fa→ko mean (repeat range) | ko→fa mean (repeat range) |
|---|---:|---:|
| B1 direct | 30.59 (29.90–30.94) | 29.17 (28.85–29.72) |
| B2 via English | 54.88 (52.17–57.17) | 54.93 (54.23–56.14) |
| E1 direct | 44.11 (40.02–51.42) | 38.04 (35.38–42.48) |
| E2 direct | 34.03 (33.67–34.39) | 34.97 (34.34–35.45) |

All direct routes were faster than B2 on this sample, but E1 varied substantially across repeats. The repeat ordering was shuffled, not fully counterbalanced; an additional CPU test process ran briefly during the initial measurement period, and generation warnings were emitted during timed calls. Background activity, thermal state, output lengths and the unmerged PEFT wrapper may affect these results. This is a descriptive measurement with three repeats on one laptop, not statistical proof of a general speed advantage. Use the private per-split, per-repeat records for the detailed comparison.

Audit: the saved run code hash matches `scripts/matched_speed_benchmark.py` as executed on Windows; the 72 unique system/direction/split/repeat combinations, sample membership and input and adapter hashes were verified. On four in-domain sentences in each direction, the adapter-disabled wrapper matched the independently loaded base output, and E1/E2 matched their corresponding archived FP32 predictions. This small check verifies the tested cases, not every output. The sample manifest remains private.
