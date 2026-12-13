import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from cross_group_test.check_translations import check, numbers


class CrossGroupTests(unittest.TestCase):
    def test_unicode_digits_and_repetitions(self):
        self.assertEqual(numbers('۱۲ و ١٢ and 12'), {'12': 3})
        rows = [{'sample_id': 'x', 'source': '۱۲ and 12', 'prediction': '12'}]
        self.assertIn('NUMBER_MISMATCH', check(rows, [])[0]['flags'])

    def test_decimal_punctuation_is_not_assumed_equivalent(self):
        self.assertNotEqual(numbers('1,234'), numbers('1.234'))
        self.assertIn('NUMBER_MISMATCH', check([{'sample_id': 'x', 'source': '1,234', 'prediction': '1234'}], [])[0]['flags'])

    def test_name_alias_and_source_annotation_validation(self):
        rows = [{'sample_id': 'x', 'source': 'Zhang has 5', 'prediction': '장 has 5'}]
        ann = [{'sample_id': 'x', 'source_name': 'Zhang', 'accepted_targets': json.dumps(['장'])}]
        self.assertEqual(check(rows, ann)[0]['flags'], [])
        ann[0]['source_name'] = 'Someone else'
        self.assertEqual(check(rows, ann)[0]['flags'], ['ANNOTATION_SOURCE_NOT_FOUND'])
        ann[0]['source_name'] = 'Zhang'; ann[0]['accepted_targets'] = json.dumps(['different'])
        self.assertEqual(check(rows, ann)[0]['flags'], ['NAME_ALIAS_NOT_FOUND'])

    def test_empty_and_no_automatic_name_inference(self):
        rows = [{'sample_id': 'x', 'source': 'Mina', 'prediction': ''}]
        self.assertEqual(check(rows, [])[0]['flags'], ['EMPTY_TRANSLATION'])
        self.assertEqual(check(rows, [])[0]['name_checks'], [])

    def test_invalid_inputs_fail(self):
        row = {'sample_id': 'x', 'source': 'hello', 'prediction': 'world'}
        with self.assertRaises(ValueError): check([row, row], [])
        with self.assertRaises(ValueError): check([row], [{'sample_id': 'y', 'source_name': 'a', 'accepted_targets': '["a"]'}])
        with self.assertRaises(ValueError): check([row], [{'sample_id': 'x', 'source_name': 'a', 'accepted_targets': 'a'}])

    def test_cli_demo_and_no_overwriting(self):
        root = Path(__file__).resolve().parents[1] / 'cross_group_test'
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'out'
            cmd = [sys.executable, str(root / 'check_translations.py'), '--pairs', str(root / 'examples' / 'pairs.csv'), '--names', str(root / 'examples' / 'names.csv'), '--output-dir', str(output)]
            first = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(first.returncode, 0, first.stderr)
            summary = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
            self.assertEqual(summary['rows_checked'], 4)
            self.assertEqual(summary['flag_counts'], {'NAME_ALIAS_NOT_FOUND': 1, 'NUMBER_MISMATCH': 1})
            before = (output / 'summary.json').read_bytes()
            second = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual((output / 'summary.json').read_bytes(), before)

    def test_comparison_matches_by_id_and_rejects_different_sources(self):
        root = Path(__file__).resolve().parents[1] / 'cross_group_test'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            source = root / 'examples' / 'pairs.csv'
            with source.open(encoding='utf-8', newline='') as f:
                rows = list(csv.DictReader(f))
            other = path / 'other.csv'
            def save():
                with other.open('w', encoding='utf-8', newline='') as f:
                    w = csv.DictWriter(f, fieldnames=['sample_id', 'source', 'prediction'])
                    w.writeheader(); w.writerows(reversed(rows))
            save()
            cmd = [sys.executable, str(root / 'check_translations.py'), '--pairs', str(source), '--compare-pairs', str(other), '--output-dir', str(path / 'out')]
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads((path / 'out' / 'summary.json').read_text(encoding='utf-8'))['matched_inputs'])
            rows[0]['source'] = 'changed source'; save()
            cmd[-1] = str(path / 'mismatch')
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((path / 'mismatch').exists())


if __name__ == '__main__':
    unittest.main()
