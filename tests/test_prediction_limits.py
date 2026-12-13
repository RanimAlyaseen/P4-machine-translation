import unittest
from unittest.mock import patch

from scripts.predict import generate_with_retry, generation_limit_flags, is_empty_translation


class GenerationLimitTests(unittest.TestCase):
    def test_whitespace_only_outputs_are_distinct_from_failed_generation(self):
        self.assertTrue(is_empty_translation(''))
        self.assertTrue(is_empty_translation('  \t\n'))
        self.assertFalse(is_empty_translation(' translation '))
        self.assertFalse(is_empty_translation(None))

    def test_padded_batch_counts_each_sequence_not_batch_width(self):
        # Decoder start is EOS=2; ignore it. The first sequence ends early.
        sequences = [[2, 10, 2, 1, 1], [2, 10, 11, 12, 2]]
        self.assertEqual(generation_limit_flags(sequences, 4, 2, 1), [False, True])

    def test_budget_without_eos_and_early_stop_without_eos(self):
        self.assertEqual(generation_limit_flags([[2, 10, 11, 12], [2, 10, 1, 1]], 3, 2, 1), [True, False])

    def test_eos_can_equal_padding_and_can_be_multiple_tokens(self):
        sequences = [[2, 10, 2, 2, 2], [2, 10, 11, 12, 3]]
        self.assertEqual(generation_limit_flags(sequences, 4, [2, 3], 2), [False, True])

    def test_too_short_and_bad_configuration(self):
        self.assertEqual(generation_limit_flags([[2], [2, 2]], 4, 2, 1), [False, False])
        with self.assertRaises(ValueError):
            generation_limit_flags([[2]], 0, 2, 1)
        with self.assertRaises(ValueError):
            generation_limit_flags([[2]], 4, None, 1)

    def test_retry_keeps_flags_aligned_and_does_not_flag_failure(self):
        outcomes = [RuntimeError("batch"), (["first"], [True], [False], 2.0),
                    RuntimeError("item"), (["third"], [False], [True], 3.0)]
        with patch("scripts.predict.generate_batch", side_effect=outcomes):
            outputs, truncated, hits, elapsed, errors, retries = generate_with_retry(
                None, None, ["a", "b", "c"], "cpu", "target", 10, 4, 2)
        self.assertEqual(outputs, ["first", None, "third"])
        self.assertEqual(truncated, [True, None, False])
        self.assertEqual(hits, [False, None, True])
        self.assertEqual(elapsed, 5.0)
        self.assertEqual(errors[0][0], 1)
        self.assertEqual(retries, 1)

    def test_batch_length_mismatch_falls_back_to_individual_calls(self):
        outcomes = [(["only one"], [False], [False], 1.0),
                    (["a"], [False], [False], 1.0), (["b"], [False], [True], 1.0)]
        with patch("scripts.predict.generate_batch", side_effect=outcomes):
            outputs, _, hits, _, errors, retries = generate_with_retry(
                None, None, ["a", "b"], "cpu", "target", 10, 4, 2)
        self.assertEqual(outputs, ["a", "b"])
        self.assertEqual(hits, [False, True])
        self.assertEqual(errors, [])
        self.assertEqual(retries, 1)


if __name__ == "__main__":
    unittest.main()
