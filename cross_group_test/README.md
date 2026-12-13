# Cross-group translation check: numbers and names

A small offline tool for screening translations for **possible** number and name changes. It works with any language pair, requires Python 3.9+ and uses only the standard library. It flags items for human review; it does not decide whether a translation is correct or calculate an overall translation-quality score.

## 1. Try the demo

From the folder containing `cross_group_test`, run:

```bash
python cross_group_test/check_translations.py --pairs cross_group_test/examples/pairs.csv --names cross_group_test/examples/names.csv --output-dir cross_group_demo_results
```

The example is artificial. It produces four checked rows and two flagged rows: a changed decimal and a missing annotated name. The name written in Korean in one example demonstrates an accepted alternate spelling. No real translations are included.

## 2. Prepare your own input

Create a UTF-8 CSV with these column headers:

| sample_id | source | prediction |
|---|---|---|
| item_001 | The source sentence | The translated sentence |

Use one row per source sentence and its translation. IDs must be unique and nonempty, and source text cannot be empty. Blank predictions are kept and flagged. Use proper CSV quoting for commas, quotation marks or line breaks; a spreadsheet can export UTF-8 CSV. Do not use the illustrative example as real evaluation data.

Run the number check alone:

```bash
python cross_group_test/check_translations.py --pairs my_translations.csv --output-dir private_number_results
```

To screen **two systems on the same inputs**, create a second CSV with the same columns and IDs, and add `--compare-pairs second_system.csv`. The tool joins by ID, permits a different row order, and stops if IDs or source text differ; no records are silently dropped. Review flags in each system. Do not interpret differences in flag counts as an automatic quality ranking.

```bash
python cross_group_test/check_translations.py --pairs direct.csv --compare-pairs pivot.csv --output-dir private_comparison_results
```

Use a different new or empty output folder each time. The tool refuses to overwrite existing files.

## 3. Optional: annotate names

Without annotations, **no names are checked**. To check a name, prepare a second UTF-8 CSV with the columns `sample_id`, `source_name`, `accepted_targets`. Each row identifies one name in the source and a JSON array of acceptable target-language spellings. See `examples/names.csv` for valid CSV quoting. A multilingual reviewer should supply aliases appropriate to the sentence; a missing alias can cause a false flag.

```bash
python cross_group_test/check_translations.py --pairs my_translations.csv --names my_names.csv --output-dir private_name_results
```

You may combine `--names` and `--compare-pairs`. Both systems then use the same annotated source names and acceptable spellings. Each annotation must refer to an existing ID. If the source name cannot be found, the tool flags the annotation instead of assuming the model omitted the name. Name matching is a normalized substring check, so a matching substring can also produce a false negative for a real problem.

## 4. Review and share carefully

`summary.json` contains aggregate counts. `diagnostics_PRIVATE.json` contains item IDs, extracted numbers and annotated names; a two-system run also creates `diagnostics_b_PRIVATE.json`. These can reveal sensitive or restricted data even though the original sentences are not copied into the reports. Keep the input and diagnostics private. Exchange the tool and optionally **permitted aggregate results**, not sentences, names or identifiers, unless your group has permission.

A useful exchange records language pair and direction, systems, sample selection and size, how many items were flagged, and what a qualified reviewer found in the flagged items. Human-check a sample of *unflagged* items too: otherwise you cannot estimate what the test missed. Match source items and document the same rules before comparing systems.

## Limitations

- Detects numeric expressions containing Unicode decimal digits; it normalizes digit scripts (for example, Persian `۱۲` and ASCII `12`) and preserves multiplicity. It does **not** understand spelled-out numbers, Chinese numerals, numeric meaning, negation or units.
- It preserves signs and punctuation. Valid alternatives such as `1,000` versus `1000`, `3.0` versus `3`, decimal separators, dates and local formatting may be flagged. Minus signs or separators may be interpreted differently across contexts. Conversely, identical numbers can be attached to the wrong entities and go unflagged.
- Name checking only covers human-annotated names and the target aliases supplied. It does not extract names, transliterate automatically, evaluate references, or detect a different name replacing one when a listed alias also appears.
- Repeated numbers are counted, but this is a surface-form screen. Correct names and numbers do not prove a translation is accurate. Flag rates are not error rates or confidence intervals.

Run the included checks from the folder containing `cross_group_test`:

```bash
python -m unittest discover -s tests -p "test_cross_group_test.py" -v
```
