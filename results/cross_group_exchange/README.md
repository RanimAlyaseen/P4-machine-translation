# Cross-group test exchange — working record

On 13 December 2026, Azza supplied an archive from the **DSU group**, labeled **DSU Cross-Group Check** and a separate aggregate `summary.json` matching the format of our [number and name screening tool](../../cross_group_test/README.md). We ran the supplied DSU tool locally on our Persian↔Korean project. The archived tool itself is not republished here; permission to redistribute another group's code has not been established.

## Our run of the received test

The DSU tool screens for empty translations, unchanged source copies, extreme character-length ratios and differences in length between paired systems. We ran B1 vs B2 and E1 vs E2 in each direction on the frozen in-domain (1,551 pairs), WikiMatrix (500) and FLORES-200 devtest (1,012) sets. Source IDs and text were matched within each comparison. The baseline prediction files were checked against their recorded SHA-256 hashes.

All 12 comparisons completed. As an example of the screen's output, for Persian → Korean in-domain, it flagged 21 B1 items and 26 B2 items. It also counted the known 11 E1 and 3 E2 whitespace-only outputs across the full sets. Full aggregate counts by comparison are in [summary.json](summary.json).

**Interpretation:** flags are candidates for review, not confirmed translation errors. Character-length ratios across Persian and Korean scripts are particularly difficult to interpret. Do not rank system quality by these counts. A review of a representative sample of flagged and unflagged items remains pending; per-item diagnostics and sentence-level files remain private.

## DSU project context

According to the class-sheet screenshot supplied by our team, DSU’s project evaluates Simplified Chinese–Turkish translation using FLORES+ dev and devtest and team-authored diagnostic sentences. It lists NLLB and M2M100 direct and pivot systems and an OPUS pivot system. DSU subsequently confirmed the specific run described below.

## Summary received for our test

DSU confirmed that they ran our test on their **Chinese → Turkish** outputs for the **1,012 FLORES+ devtest sentences**. Their system A (their B1) was **M2M100 direct, beam 4**; their system B (their B2) was **NLLB direct, beam 4**. These B1/B2 labels refer to DSU’s systems, not our Persian–Korean systems. The received summary reports 78 and 91 possible number mismatches for A and B respectively. It reports **zero name annotations**, so no name-check results are established by this file. Run context comes from DSU’s confirmation; the JSON itself does not record it. The summary alone does not prove the cause or correctness of any flag.

DSU confirmed the received summary’s run context. Human review of flagged and unflagged examples remains pending. The professor determines bonus eligibility and marks. Do not publish sentence-level examples, IDs or another group's code without applicable permission.
