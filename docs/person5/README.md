# Person 5 handover: reference checks and error analysis

**Owner:** Azza (after the team switched responsibilities); Raneem is now responsible for fine-tuning. Person 4 (Saleh) owns automatic metric evaluation, LLM judging, sample/mapping alignment, kappa and statistical analysis. This handover starts work; it is not evidence of completed human review. Confirm the switch with the team and update the issue assignment if appropriate.

## First actions in priority order

1. The current private coordinator ZIP and separate Persian/Korean reviewer ZIPs have been supplied. Read the coordinator README first and keep all archives and extracted CSVs in approved private storage. No sentence-level material, review IDs, outputs, forms or mapping belongs in this public repository.
2. Record whether corpus and output terms permit sharing each split with the two reviewers, and separately with each external AI service. Until checked, prepare the process without distributing text. Record approver, source terms, scope and date; an AI subscription does not establish permission.
3. Use the supplied 50-pair sample without resampling. Confirm the sampling provenance and the two pre-selection conflicting-ID exclusions with Saleh; these exclusions do not modify the frozen automatic test set or the separate sensitivity analysis. Keep the hidden B1/B2 mapping with Saleh and do not reveal it to reviewers.
4. Confirm a Persian–English and a Korean–English reviewer can participate, without asking them to disclose identity. Record only the language proficiency and task-relevant capability they agree to share, availability, consent, and an anonymous role ID. Avoid claiming formal qualifications without evidence.
5. Once sharing is permitted and the procedure agreed, collect independent glosses and blind A/B preferences as described in the workflow. Keep Saleh's original IDs and forms intact; return completed originals to him privately. Track missing and uncertain items; don't invent answers or report a completed study early.
6. Analyze B1/B2 first, then consider the completed E1/E2 predictions only after Saleh provides authorized private access and IDs are aligned. Use [error_analysis.md](error_analysis.md), keep targeted examples separate from the sampled calibration set, and request language-reader support for meaning claims.
7. Record evidence and outstanding work in [handoff_checklist.md](handoff_checklist.md). Deliver a concise report and permitted presentation examples. Coordinate results and denominators with Saleh before making claims.
8. Use [presentation_notes.md](presentation_notes.md) as the evidence-bounded outline. Replace its pending sections only after Saleh signs off the final evaluation and the reviewer process is complete.

## Current evidence and boundaries

- The current blinded forms compare B1 direct vs B2 pivot, not E1/E2. The supplied Saleh-verified sample has 50 pairs (25 in-domain, 8 WikiMatrix, 17 FLORES devtest) and 100 directional items. The aggregate-only packet audit confirms unique IDs, split counts and exact reviewer/coordinator field parity. That check does not independently validate the sampling procedure or approval.
- The new reviewer packets cover the coordinator IDs exactly and preserve all six identical A/B rows; no system/mapping fields appear in reviewer columns; the hidden mapping file is not in either reviewer ZIP. This is a structural check only. It does not revalidate candidate-to-baseline mapping, legal permission, reviewer competence, reference validity or completed judgments. Identical outputs may be judged TIE; do not drop or replace them.
- All reviewer response fields in the supplied packets are blank. Reviewer availability, consent and language proficiency have not been confirmed. The [RC3 access record](../rc3/ACCESS_AND_PERMISSIONS.md) says redistribution clearance remains unresolved; do not share the packets until scope-specific permission is confirmed.
- The [public RC3 run record](../rc3_training_run_results.md) says E1/E2 training and test predictions are complete; final test quality evaluation and statistical comparisons are now in [results/evaluation](../../results/evaluation/README.md). Do not infer improvements from training or validation scores. The cross-domain test is WikiMatrix; older TED2020 references are stale. A ready-to-use, sourced talk outline is in [presentation_notes.md](presentation_notes.md); it contains aggregate evidence only and clearly marks reviewer-dependent results as pending.
- The lecture audit is based on supplied slides, inspected frames and machine transcripts, which may contain errors. The lecturer's follow-up on separate reviewers and 30–50 pairs is a user-supplied screenshot; record it as such rather than claiming independent email verification. See [requirements_and_research.md](requirements_and_research.md).

## Files to request, not publish

| Private item | Custodian / purpose |
| --- | --- |
| Coordinator ZIP with source/target forms, manifest and pair links | Saleh: canonical forms and private pair-direction linkage; restricted to coordinators |
| Persian reviewer ZIP | Persian–English role only; send only after permission and availability are confirmed |
| Korean reviewer ZIP | Korean–English role only; send only after permission and availability are confirmed |
| `calibration_hidden_mapping_PRIVATE.csv` | Saleh: identity mapping; keep hidden from reviewers and from anyone performing blinded decisions |
| B1/B2 predictions and pivot English | Person 2/Saleh: private diagnostics; not needed to begin reviewer coordination |
| E1/E2 predictions and manifest | Public run record reports these complete; Saleh has the private predictions. Additional analysis requires approved access and ID alignment |
| Person 5 private initial diagnostic notes | Raneem: exploratory leads with model identities, not reviewer forms |

No personal reviewer contact details are required for the repository. If a language reviewer cannot be found, use the professor-reported AI-council fallback only after coordinating with Saleh; state explicitly that no human calibration exists for the affected direction and that the screenshot warns of fewer points.

## Handoff priority and outputs

Must-have: sample/provenance decision and permission status; private completed forms or documented blocker; reference-check results; blind B1/B2 decisions; handoff to Person 4; qualitative error analysis with clear uncertainty; report/presentation limitations. Optional if time permits: an independently designed E2/B2 human comparison, additional AI judges, E3 analysis, or additional diagnostic samples. Ask Person 4 before expanding; the existing B1/B2 labels do not evaluate E2.

Public artifacts may contain procedure, scripts, aggregate counts, and evidence links only if permitted. Do not commit per-item IDs, sentences, references, glosses, reviewer decisions, model mappings, names, raw data, intermediate English, individual outputs or model weights. Consult [requirements and research](requirements_and_research.md) and [error taxonomy](error_analysis.md).
