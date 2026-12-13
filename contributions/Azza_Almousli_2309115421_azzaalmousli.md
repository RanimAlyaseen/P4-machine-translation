# Azza Almousli — fine-tuning implementation and Person 5 review work

- **Student ID:** `2309115421`
- **GitHub:** `azzaalmousli`
- **Status:** Updated 13 December 2026 from repository records and Azza's current task updates. The reviewer round is complete; see Remaining work for what is still open.

## Completed and documented

- Implemented the initial bidirectional LoRA fine-tuning workflow, including training and prediction scripts, notebooks, documentation and CPU smoke checks. This work was merged in [PR #22](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/22). Raneem later took responsibility for the full GPU E1/E2 runs and predictions; those are a separate contribution.
- Prepared the Person 5 reviewer workflow, reference-check and MQM-inspired error-analysis guidance, research notes, and evidence-bounded presentation outline in [PR #23](https://github.com/tasneemzouhair-coder/P4-machine-translation/pull/23).
- Ran an aggregate-only structural audit on the supplied private reviewer packets: 50 unique pairs, 100 directional items, the expected 25/8/17 split, reviewer/coordinator field alignment, and six identical A/B items retained. The audit did not assess sentence meaning, reference validity, sample-selection validity, reviewer qualifications, or completed judgments. No private sentence-level data or mapping was added to the repository.
- Azza confirmed in chat that permission for the planned private reviewer sentence sharing is allowed. This is scoped to the reviewer task and is not broad public redistribution clearance; see the project's [RC3 access and permissions record](../docs/rc3/ACCESS_AND_PERMISSIONS.md).

## Remaining work

- Coordinated the reviewers: Persian–English and Korean–English readers wrote the English glosses, and native Persian and native Korean readers made the blinded A/B choices in their own language. The completed forms were returned privately to Saleh.
- Filled the 100 reference-gloss fields by linking each item to the opposite-direction reviewer's source gloss, and prepared clarification sheets for the 26 references marked uncertain.
- Complete the sample-based linguistic error analysis only after authorized access to the necessary outputs and reviewer evidence. Finalize presentation findings after Saleh signs off the automated evaluation and the human-review results are available.

The [Person 5 handoff documentation](../docs/person5/README.md) and [checklist](../docs/person5/handoff_checklist.md) track the current work. The contribution record should be updated again when the reviewer and analysis tasks are complete.
