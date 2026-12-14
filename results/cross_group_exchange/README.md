# Cross-group test exchange — working record

On 13 December 2026, Azza supplied an archive from the **DSU group**, labeled **DSU Cross-Group Check** and a separate aggregate `summary.json` matching the format of our [number and name screening tool](../../cross_group_test/README.md). We ran the supplied DSU tool locally on our Persian↔Korean project. The archived tool itself is not republished here; permission to redistribute another group's code has not been established.

## Our run of the received test

The DSU tool screens for empty translations, unchanged source copies, extreme character-length ratios and differences in length between paired systems. We ran B1 vs B2 and E1 vs E2 in each direction on the frozen in-domain (1,551 pairs), WikiMatrix (500) and FLORES-200 devtest (1,012) sets. Source IDs and text were matched within each comparison. The baseline prediction files were checked against their recorded SHA-256 hashes.

All 12 comparisons completed. As an example of the screen's output, for Persian → Korean in-domain, it flagged 21 B1 items and 26 B2 items. It also counted the known 11 E1 and 3 E2 whitespace-only outputs across the full sets. Full aggregate counts by comparison are in [summary.json](summary.json).

**Interpretation:** flags are candidates for review, not confirmed translation errors. Character-length ratios across Persian and Korean scripts are particularly difficult to interpret. Do not rank system quality by these counts. The FLORES flags were later reviewed by an LLM judge (below); a human review of flagged and unflagged items remains pending; per-item diagnostics and sentence-level files remain private.

## LLM review of the FLORES flags

On 14 December 2026 we reviewed every flag the DSU screen raised on the FLORES-200 devtest outputs (26 flags across B1, B2, E1 and E2, both directions) with an LLM judge (Claude, Opus 5.5), comparing each flagged output with its source and reference. Only FLORES was reviewed, because in-domain and WikiMatrix sentences may not be sent to external services; the other 152 flags remain unreviewed.

| System | Flags | Real errors | False alarms | Error types |
|---|---:|---:|---:|---|
| B1 direct | 4 | 4 | 0 | 2 omissions, 2 repetition loops |
| B2 pivot | 8 | 7 | 1 | 7 omissions (dropped clauses or sentences) |
| E1 LoRA | 7 | 6 | 1 | 3 truncated, 2 empty, 1 repetition loop |
| E2 LoRA + filter | 7 | 6 | 1 | 3 truncated, 3 repetition loops |
| **Total** | **26** | **23** | **3** | |

The three false alarms are complete translations that are long for their source; one of them (E2) mistranslates a news-agency name, an error the length screen was not designed to catch. The truncated and empty E1/E2 outputs are the known whitespace-padded outputs. One FLORES item produced a repetition loop in B1, E1 and E2.

**Limits:** a single unblinded LLM pass with system names visible, on 26 selected items; it is not a human check and gives no error rate for unflagged outputs. Item-level verdicts are kept privately.

## DSU project context

According to the class-sheet screenshot supplied by our team, DSU’s project evaluates Simplified Chinese–Turkish translation using FLORES+ dev and devtest and team-authored diagnostic sentences. It lists NLLB and M2M100 direct and pivot systems and an OPUS pivot system. DSU subsequently confirmed the specific run described below.

## Summary received for our test

DSU confirmed that they ran our test on their **Chinese → Turkish** outputs for the **1,012 FLORES+ devtest sentences**. Their system A (their B1) was **M2M100 direct, beam 4**; their system B (their B2) was **NLLB direct, beam 4**. These B1/B2 labels refer to DSU’s systems, not our Persian–Korean systems. The received summary reports 78 and 91 possible number mismatches for A and B respectively. It reports **zero name annotations**, so no name-check results are established by this file. Run context comes from DSU’s confirmation; the JSON itself does not record it. The summary alone does not prove the cause or correctness of any flag.

DSU confirmed the received summary’s run context. Human review of flagged and unflagged examples remains pending. The professor determines bonus eligibility and marks. Do not publish sentence-level examples, IDs or another group's code without applicable permission.
