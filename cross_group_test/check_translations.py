#!/usr/bin/env python3
"""Flag possible number and annotated-name changes in paired translations.

Runs entirely offline using the Python standard library. Flags require review;
they are not automatic judgments of translation correctness.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import unicodedata

NUMBER = re.compile(r'[+-]?\d+(?:[.,٬٫]\d+)*')


def normalise(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def numbers(text):
    """Normalize Unicode decimal digits, but preserve punctuation and signs."""
    chars = []
    for ch in unicodedata.normalize('NFKC', text):
        try:
            chars.append(str(unicodedata.decimal(ch)))
        except (TypeError, ValueError):
            chars.append('-' if ch == '\N{MINUS SIGN}' else ch)
    return Counter(NUMBER.findall(''.join(chars)))


def read_csv(path, fields):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not fields.issubset(reader.fieldnames):
            raise ValueError(f'{Path(path).name}: required columns: {", ".join(sorted(fields))}')
        return list(reader)


def check(pairs, annotations):
    if not pairs:
        raise ValueError('Pairs file is empty')
    ids = [row['sample_id'].strip() for row in pairs]
    if any(not x for x in ids) or len(ids) != len(set(ids)):
        raise ValueError('Pairs require unique, non-empty sample_id values')
    if any(not row['source'].strip() for row in pairs):
        raise ValueError('Every source must contain text')
    index = set(ids)
    names = defaultdict(list)
    for ann in annotations:
        sample_id = ann['sample_id'].strip()
        source_name = ann['source_name'].strip()
        if sample_id not in index or not source_name:
            raise ValueError('Every name annotation needs an existing sample_id and source_name')
        try:
            aliases = json.loads(ann['accepted_targets'])
        except json.JSONDecodeError as exc:
            raise ValueError('accepted_targets must be a JSON array of non-empty strings') from exc
        if not isinstance(aliases, list) or not aliases or any(not isinstance(x, str) or not x.strip() for x in aliases):
            raise ValueError('accepted_targets must be a JSON array of non-empty strings')
        names[sample_id].append((source_name, aliases))
    results = []
    for row, sample_id in zip(pairs, ids):
        src, tgt = row['source'], row['prediction']
        source_numbers, target_numbers = numbers(src), numbers(tgt)
        flags = []
        if not tgt.strip():
            flags.append('EMPTY_TRANSLATION')
        if source_numbers != target_numbers:
            flags.append('NUMBER_MISMATCH')
        name_details = []
        for source_name, aliases in names[sample_id]:
            source_found = normalise(source_name) in normalise(src)
            target_found = any(normalise(alias) in normalise(tgt) for alias in aliases)
            if not source_found:
                flags.append('ANNOTATION_SOURCE_NOT_FOUND')
            elif not target_found:
                flags.append('NAME_ALIAS_NOT_FOUND')
            name_details.append({'source_name': source_name, 'source_found': source_found,
                                 'accepted_target_found': target_found})
        results.append({'sample_id': sample_id, 'flags': sorted(set(flags)),
                        'source_numbers': dict(source_numbers), 'target_numbers': dict(target_numbers),
                        'name_checks': name_details})
    return results


def summarize(results, annotations):
    counts = Counter(flag for row in results for flag in row['flags'])
    return {'rows_checked': len(results), 'rows_flagged': sum(bool(x['flags']) for x in results),
            'flag_counts': dict(sorted(counts.items())), 'annotations_provided': len(annotations),
            'important': 'Flags indicate possible issues requiring human review, not proven errors.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pairs', required=True, help='CSV with sample_id, source, prediction')
    p.add_argument('--compare-pairs', help='Optional second system CSV; IDs and source texts must match')
    p.add_argument('--names', help='Optional CSV with sample_id, source_name, accepted_targets (JSON array)')
    p.add_argument('--output-dir', required=True, help='New or empty PRIVATE directory for diagnostics')
    args = p.parse_args()
    pairs = read_csv(args.pairs, {'sample_id', 'source', 'prediction'})
    annotations = read_csv(args.names, {'sample_id', 'source_name', 'accepted_targets'}) if args.names else []
    results = check(pairs, annotations)
    other_results = None
    if args.compare_pairs:
        other = read_csv(args.compare_pairs, {'sample_id', 'source', 'prediction'})
        # Validate both systems independently before joining. Never silently drop rows.
        check(other, annotations)
        other_by_id = {row['sample_id'].strip(): row for row in other}
        if set(other_by_id) != {row['sample_id'].strip() for row in pairs}:
            raise ValueError('Comparison files must have exactly the same sample IDs')
        other = [other_by_id[row['sample_id'].strip()] for row in pairs]
        if any(a['source'] != b['source'] for a, b in zip(pairs, other)):
            raise ValueError('Comparison files must have identical source text for each sample ID')
        other_results = check(other, annotations)
    output = Path(args.output_dir)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError('Output directory must be new or empty; existing files are never overwritten')
    output.mkdir(parents=True, exist_ok=True)
    summary = summarize(results, annotations)
    if other_results is not None:
        summary = {'matched_inputs': True, 'system_a': summary,
                   'system_b': summarize(other_results, annotations),
                   'important': 'Flag counts are screening signals, not translation quality scores.'}
    (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (output / 'diagnostics_PRIVATE.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if other_results is not None:
        (output / 'diagnostics_b_PRIVATE.json').write_text(json.dumps(other_results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
