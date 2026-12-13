# Person 5 evidence and handoff checklist

Use `NOT STARTED`, `IN PROGRESS`, `BLOCKED`, `READY FOR REVIEW`, or `VERIFIED`. For each item record owner, date and a permitted evidence location. VERIFIED means the specified evidence was inspected; it does not imply a grade guarantee. Never put private file contents, model mapping or reviewer identity in this public tracker.

## Current known status

| Item | Status | Evidence / next action |
| --- | --- | --- |
| Course rules | IN PROGRESS | Recording audit and professor-reported screenshot; inspect source if ambiguous |
| Fixed calibration sample | VERIFIED for supplied packet structure | 50 unique pairs, split 25/8/17, 100 directional rows; sample-selection procedure and separate team approval were not independently audited |
| Reviewer packet alignment | VERIFIED for supplied ZIP snapshot | All reviewer IDs/fields align with coordinator forms; 50 glosses and 50 judgments per reviewer; six identical A/B rows retained. Candidate-to-model mapping was not rechecked. |
| Human/LLM sharing permissions | BLOCKED | Confirm by dataset, output type and channel |
| Reviewer availability and consent | BLOCKED | Not confirmed. Confirm through the approved channel; record only anonymous role, consent and broad relevant proficiency if offered |
| English glosses and reference status | NOT STARTED | All gloss/reference response fields are blank in the supplied packets |
| Human A/B responses | DONE | B1 vs B2, 50 pairs per direction; native Korean and native Persian readers judged in their own language. Aggregates in [results/evaluation](../../results/evaluation/README.md) |
| B1/B2 automatic diagnostics | IN PROGRESS | Separate selected generation-limit candidates from sampled comparisons |
| E1/E2 linguistic comparison | NOT DONE | E1/E2 were not included in human or LLM judging; reported as a limitation |
| AI judging / kappa | DONE (exploratory) | Saleh's three-round protocol, run by Raneem with Claude and Jev on 17 FLORES pairs per direction; kappa in [results/evaluation](../../results/evaluation/README.md) |
| Presentation and release | IN PROGRESS | Evidence-bounded outline and claims/limitations checklist prepared in [presentation_notes.md](presentation_notes.md). Final metrics, reviewer results, approved examples and team sign-off remain pending. |

## Ready-to-execute checklist

- [ ] Confirm the professor's requirements and team role switch; primary direction, use case and class registration verified by team.
- [x] Receive the current private coordinator ZIP and separate Persian/Korean reviewer ZIPs. The hidden B1/B2 mapping remains with Saleh; it is not in reviewer packets.
- [x] Run the aggregate-only packet audit: 50 unique pairs, 25/8/17 split counts, 100 directional rows, reviewer ID/field parity, six identical A/B rows retained, reviewer response columns blank and coordinator reference fields blank. This does not verify sampling methodology, baseline model mapping, rights or translation quality. Keep inputs private.
- [ ] Verify terms and actual authorization for private reviewer sharing and separately for each AI provider and public example. Record uncertainties, licenses, links and limits.
- [ ] Preserve the supplied fixed sample as-is; ask Saleh to confirm provenance/exclusion details and any prior exposure before reporting sampling validity. Do not resample or replace items.
- [ ] Confirm Persian–English and Korean–English reviewer availability and proficiency with consent; no identifying details requested in data files.
- [ ] Have reviewers independently provide English meanings without AI/MT; compare glosses, document rationale and uncertainty. Do not use generated pivot English as a gold gloss.
- [ ] Obtain independently blinded target-language A/B/TIE/REVIEW decisions, retain six identical-output cases and all originally selected rows. Log incomplete and uncertain cases.
- [ ] Return original-structure source and target forms and IDs to Saleh privately; agree reference validity and exclusions. Never disclose model identities to reviewers.
- [ ] Saleh documents the exact three-round judging, predeclared selected comparison round, swap mapping, review/tie handling, denominators, confusion matrices, percent agreement and per-direction Cohen's kappa; sample size and undefined results are visible. AI-only alternative is labeled unvalidated by humans.
- [ ] Produce a separate MQM-inspired error analysis with taxonomy, sample design, uncertainty and domain/direction-specific denominators. Distinguish targeted diagnostic examples from the sampled set and source/reference evidence from fluency.
- [ ] E1/E2 predictions are reported complete; request approved private access and align IDs before any additional comparison. Do not reinterpret B1/B2 human judgments as if they evaluated E1/E2.
- [x] Prepare a concise, sourced contribution outline and limitations for presentation in [presentation_notes.md](presentation_notes.md). Finalize it only after Saleh signs off final results; obtain permission for any sentence-level example before showing it.

## Issue review log template

| Field | Record |
| --- | --- |
| Work reviewed and owner | |
| Date and reviewer | |
| Version, commit, hashes | |
| Inputs and source | |
| Checks actually run | |
| Result and limitations | |
| Issues / owner / next action | |
| Status and evidence path | |
