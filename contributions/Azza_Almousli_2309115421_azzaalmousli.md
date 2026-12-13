# Azza Almousli — fine-tuning implementation and Person 5 review work

- **Student ID:** `2309115421`
- **GitHub:** `azzaalmousli`
  

## Contributions

### Initial fine-tuning implementation

- Implemented the initial bidirectional LoRA fine-tuning workflow for Persian–Korean translation.
- Added training and prediction scripts, supporting notebooks, project documentation, and CPU smoke checks.
- Documented the initial implementation in PR #22.

### Reviewer workflow and coordination

- Prepared the Person 5 reviewer workflow, including instructions for independent English glosses, blinded A/B comparisons, reference concerns, and private return of completed forms. The workflow documentation is in PR #23.
- Coordinated private review of a fixed sample of 50 underlying sentence pairs: 25 in-domain, 8 WikiMatrix cross-domain, and 17 FLORES devtest pairs.
- Preserved both translation directions, producing 100 directional review items. Review forms retained their original IDs and rows.
- Kept the B1/B2 system mapping separate from the reviewer materials so candidate choices remained blinded.
- Collected 100 English source glosses and 100 blinded A/B decisions. The completed forms were transferred privately for aggregate analysis.
- Retained all six items where candidates were identical; each received a TIE decision.

### Reference checks

- Transferred 100 reciprocal reference English glosses using the coordinator’s pair links. Exact pairing was verified.
- These glosses are transferred from opposite-direction source reviews; they are not independently elicited translations of the references. Exact matching verifies the transfer, not the linguistic correctness of each reference.
- Preserved the reference classifications: 74 VALID, 26 UNCERTAIN, and none DEFECTIVE. The 26 uncertain items comprise 13 directional items per translation direction.
- Prepared separate clarification sheets for the uncertain Persian and Korean references. The sheets preserve the original review IDs and do not include the hidden system mapping.

### Qualitative error analysis

- Reviewed all 100 target-comparison notes and prepared four illustrative examples covering a named-entity or location issue, an omission, a meaning reversal, and a concept shift.
- Used the examples to describe possible linguistic error types, not to estimate their frequency or claim that one system is generally better.
- Kept the analysis within the B1/B2 human-review sample. The reviewer comparison does not evaluate E1 or E2.
- Did not calculate category frequencies: the structured candidate error-category fields were blank, and the four examples are illustrative rather than a systematic error-rate sample.

### Privacy and scope

- Kept private reviewer files, source sentences, references, candidate translations, reviewer identities, and the A/B system mapping out of the public repository.
- Shared completed forms and reference concerns only through the approved private project process.
- The human-review results are descriptive and limited to the fixed calibration sample; reference uncertainty and the limits of reciprocal English glosses remain part of their interpretation.
