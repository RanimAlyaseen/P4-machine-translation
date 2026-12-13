# Verify private reviewer files without publishing them

## Current three-ZIP reviewer packet check

The current handoff uses one coordinator ZIP and separate Persian and Korean reviewer ZIPs. Run the packet audit locally on an approved device; it reads files in memory and prints only aggregate counts and pass/fail checks. It does not print sentence text, review IDs, candidate outputs, names, answers or the system mapping.

```powershell
python scripts/person5_packet_audit.py `
  --coordinator-zip C:/private/AZZA_COORDINATOR_SALEH_SAMPLE_PRIVATE.zip `
  --persian-zip C:/private/Persian_reviewer_SALEH_SAMPLE_PRIVATE.zip `
  --korean-zip C:/private/Korean_reviewer_SALEH_SAMPLE_PRIVATE.zip
```

This checks archive structure, 50 unique pairs, 25/8/17 split counts, the 100 directional IDs, reverse-pair links, exact field parity between canonical and reviewer forms, blank response fields, empty candidates, six identical A/B rows, and absence of system/mapping columns in reviewer packets. It cannot establish sampling validity, permissions, reviewer consent, reference validity or translation quality. Do not commit the ZIPs or output containing sentence-level data.

The earlier `person5_calibration_audit.py` is for the separate canonical-CSV plus private-mapping/baseline-prediction audit. Use it only when those files are supplied by their custodian and permission allows. Its mapping and prediction inputs must stay private.

## Synthetic tests

Run the existing synthetic unit tests from the repository root:

```sh
python -m unittest discover -s tests -p 'test_person5*.py' -v
```
