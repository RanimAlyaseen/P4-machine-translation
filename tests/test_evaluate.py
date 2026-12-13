
"""Automated tests for the reusable evaluation module.

All examples are synthetic.
No private evaluation datasets are required.
No GPU or model downloads are required.

Run from repository root:

    python -m unittest discover -s tests -v
"""

import copy
import importlib.util
import tempfile
import unittest

from pathlib import Path

import numpy as np
import pandas as pd

from statsmodels.stats.multitest import multipletests


ROOT = Path(__file__).resolve().parents[1]

SCRIPT_PATH = ROOT / "scripts" / "evaluate.py"

spec = importlib.util.spec_from_file_location(
    "p4_evaluate",
    SCRIPT_PATH
)

ev = importlib.util.module_from_spec(spec)

spec.loader.exec_module(ev)


class EvaluationTestCase(unittest.TestCase):

    def setUp(self):

        self.config = {
            "dataset_version": "synthetic-test",
            "seed": 42,

            "systems": {
                "B1": "Direct",
                "B2": "Pivot"
            },

            "directions": {
                "fa_ko": "Persian to Korean",
                "ko_fa": "Korean to Persian"
            },

            "splits": {
                "synthetic": 3
            },

            "bleu": {
                "fa_ko": "char",
                "ko_fa": "intl"
            },

            "chrf": {
                "char_order": 6,
                "word_order": 2,
                "beta": 2
            },

            "labse": {
                "max_seq_length": 256,
                "batch_size": 32,
                "normalize_embeddings": True
            }
        }

        self.references = pd.DataFrame({
            "sample_id": ["s1", "s2", "s3"],

            "source": [
                "امروز هوا بسیار خوب است",
                "من هر روز کتاب می خوانم",
                "این یک آزمایش ساده است"
            ],

            "target": [
                "오늘은 날씨가 매우 좋습니다",
                "저는 매일 책을 읽습니다",
                "이것은 간단한 테스트입니다"
            ],

            "corpus": ["synthetic"] * 3,

            "pair_id": ["p1", "p2", "p3"]
        })

        self.predictions = pd.DataFrame({
            "sample_id": ["s1", "s2", "s3"],
            "model_id": ["B1"] * 3,
            "direction": ["fa_ko"] * 3,

            "prediction":
                self.references["target"].tolist(),

            "latency_ms": [10.0, 20.0, 30.0]
        })

    def aligned(self):

        return ev.align_predictions(
            self.predictions,
            self.references,
            "B1",
            "fa_ko",
            expected_count=3
        )

    def prepared(self, metric_name="chrF++"):

        return ev.prepare_metric_statistics(
            self.aligned(),
            metric_name,
            "fa_ko",
            self.config
        )


# ==================================================
# Input validation and alignment
# ==================================================


class TestInputValidation(EvaluationTestCase):

    def test_valid_references(self):

        result = ev.validate_reference_dataframe(
            self.references,
            expected_count=3
        )

        self.assertEqual(
            result["n_samples"], 3
        )

    def test_missing_reference_column(self):

        invalid = self.references.drop(
            columns="target"
        )

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                invalid
            )

    def test_duplicate_sample_id(self):

        invalid = self.references.copy()

        invalid.loc[1, "sample_id"] = "s1"

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                invalid
            )

    def test_empty_sample_id(self):

        invalid = self.references.copy()

        invalid.loc[0, "sample_id"] = ""

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                invalid
            )

    def test_missing_sample_id(self):

        invalid = self.references.copy()

        invalid.loc[0, "sample_id"] = None

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                invalid
            )

    def test_empty_reference_text(self):

        invalid = self.references.copy()

        invalid.loc[0, "target"] = " "

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                invalid
            )

    def test_wrong_reference_count(self):

        with self.assertRaises(ValueError):

            ev.validate_reference_dataframe(
                self.references,
                expected_count=4
            )

    def test_duplicate_pair_id_allowed(self):

        data = self.references.copy()

        data.loc[1, "pair_id"] = "p1"

        result = ev.validate_reference_dataframe(
            data
        )

        self.assertEqual(
            result["n_samples"], 3
        )

    def test_valid_predictions(self):

        result = ev.validate_prediction_dataframe(
            self.predictions,
            "B1",
            "fa_ko",
            expected_count=3
        )

        self.assertEqual(
            result["empty_predictions"], 0
        )

    def test_wrong_system_label(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "model_id"] = "B2"

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B1",
                "fa_ko"
            )

    def test_wrong_direction_label(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "direction"] = "ko_fa"

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B1",
                "fa_ko"
            )

    def test_negative_latency(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "latency_ms"] = -1

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B1",
                "fa_ko"
            )

    def test_nonfinite_latency(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "latency_ms"] = np.inf

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B1",
                "fa_ko"
            )

    def test_empty_prediction_retained(self):

        data = self.predictions.copy()

        data.loc[0, "prediction"] = ""

        result = ev.validate_prediction_dataframe(
            data,
            "B1",
            "fa_ko"
        )

        self.assertEqual(
            result["n_samples"], 3
        )

        self.assertEqual(
            result["empty_predictions"], 1
        )

    def test_missing_prediction_rejected(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "prediction"] = None

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B1",
                "fa_ko"
            )

    def test_missing_pivot_column(self):

        invalid = self.predictions.copy()

        invalid["model_id"] = "B2"

        with self.assertRaises(ValueError):

            ev.validate_prediction_dataframe(
                invalid,
                "B2",
                "fa_ko"
            )

    def test_shuffled_prediction_alignment(self):

        shuffled = self.predictions.sample(
            frac=1,
            random_state=42
        )

        aligned = ev.align_predictions(
            shuffled,
            self.references,
            "B1",
            "fa_ko"
        )

        self.assertEqual(
            aligned["sample_id"].tolist(),
            ["s1", "s2", "s3"]
        )

        self.assertEqual(
            aligned["prediction"].tolist(),
            aligned["reference"].tolist()
        )

    def test_mismatched_sample_ids(self):

        invalid = self.predictions.copy()

        invalid.loc[0, "sample_id"] = "unknown"

        with self.assertRaises(ValueError):

            ev.align_predictions(
                invalid,
                self.references,
                "B1",
                "fa_ko"
            )

    def test_persian_to_korean_orientation(self):

        aligned = self.aligned()

        self.assertEqual(
            aligned["input_text"].tolist(),
            self.references["source"].tolist()
        )

        self.assertEqual(
            aligned["reference"].tolist(),
            self.references["target"].tolist()
        )

    def test_korean_to_persian_orientation(self):

        predictions = self.predictions.copy()

        predictions["direction"] = "ko_fa"

        predictions["prediction"] = (
            self.references["source"]
        )

        aligned = ev.align_predictions(
            predictions,
            self.references,
            "B1",
            "ko_fa"
        )

        self.assertEqual(
            aligned["input_text"].tolist(),
            self.references["target"].tolist()
        )

        self.assertEqual(
            aligned["reference"].tolist(),
            self.references["source"].tolist()
        )


# ==================================================
# Corpus metrics
# ==================================================


class TestCorpusMetrics(EvaluationTestCase):

    def test_perfect_bleu(self):

        result = ev.calculate_corpus_metrics(
            self.aligned(),
            "fa_ko",
            self.config
        )

        self.assertAlmostEqual(
            result["bleu"],
            100.0,
            places=8
        )

    def test_perfect_chrf(self):

        result = ev.calculate_corpus_metrics(
            self.aligned(),
            "fa_ko",
            self.config
        )

        self.assertAlmostEqual(
            result["chrf_pp"],
            100.0,
            places=8
        )

    def test_empty_predictions_score_zero(self):

        data = self.aligned()

        data["prediction"] = ""

        result = ev.calculate_corpus_metrics(
            data,
            "fa_ko",
            self.config
        )

        self.assertAlmostEqual(
            result["bleu"], 0.0
        )

        self.assertAlmostEqual(
            result["chrf_pp"], 0.0
        )

    def test_empty_corpus_rejected(self):

        data = self.aligned().iloc[:0]

        with self.assertRaises(ValueError):

            ev.calculate_corpus_metrics(
                data,
                "fa_ko",
                self.config
            )

    def test_direction_specific_tokenizers(self):

        korean_metric = ev.create_metric(
            "BLEU",
            "fa_ko",
            self.config
        )

        persian_metric = ev.create_metric(
            "BLEU",
            "ko_fa",
            self.config
        )

        self.assertEqual(
            korean_metric.tokenizer.signature(),
            "char"
        )

        self.assertEqual(
            persian_metric.tokenizer.signature(),
            "intl"
        )

    def test_invalid_metric_rejected(self):

        with self.assertRaises(ValueError):

            ev.create_metric(
                "unknown",
                "fa_ko",
                self.config
            )

    def test_metric_signatures(self):

        result = ev.calculate_corpus_metrics(
            self.aligned(),
            "fa_ko",
            self.config
        )

        self.assertIn(
            "tok:char",
            result["bleu_signature"]
        )

        self.assertIn(
            "nw:2",
            result["chrf_signature"]
        )


# ==================================================
# Semantic metrics using synthetic embeddings
# ==================================================


class TestSemanticMetrics(EvaluationTestCase):

    def synthetic_semantic_data(self):

        data = pd.DataFrame({
            "sample_id": ["s1", "s2"],
            "input_text": ["source1", "source2"],
            "reference": ["ref1", "ref2"],
            "prediction": ["pred1", "pred2"]
        })

        cache = {
            "text_to_index": {
                "source1": 0,
                "source2": 1,
                "ref1": 2,
                "ref2": 3,
                "pred1": 4,
                "pred2": 5
            },

            "embeddings": np.array([
                [1.0, 0.0],
                [0.0, 1.0],
                [1.0, 0.0],
                [1.0, 0.0],
                [1.0, 0.0],
                [0.0, 1.0]
            ]),

            "token_lengths": np.array([
                10, 20, 30, 40, 256, 257
            ]),

            "max_length": 256
        }

        return ev.calculate_sentence_semantic_metrics(
            data,
            cache,
            "B1",
            "fa_ko",
            "synthetic"
        )

    def test_prediction_reference_cosine(self):

        result = self.synthetic_semantic_data()

        np.testing.assert_allclose(
            result[
                "labse_prediction_reference"
            ].to_numpy(),
            [1.0, 0.0]
        )

    def test_prediction_source_cosine(self):

        result = self.synthetic_semantic_data()

        np.testing.assert_allclose(
            result[
                "labse_prediction_source"
            ].to_numpy(),
            [1.0, 1.0]
        )

    def test_truncation_boundary(self):

        result = self.synthetic_semantic_data()

        self.assertEqual(
            result[
                "prediction_labse_truncation_flag"
            ].tolist(),
            [False, True]
        )

    def test_aggregate_semantic_mean(self):

        result = self.synthetic_semantic_data()

        aggregate = ev.aggregate_semantic_metrics(
            result
        )

        self.assertAlmostEqual(
            aggregate.loc[
                0,
                "labse_prediction_reference_mean"
            ],
            0.5
        )

    def test_aggregate_semantic_standard_deviation(self):

        result = self.synthetic_semantic_data()

        aggregate = ev.aggregate_semantic_metrics(
            result
        )

        self.assertAlmostEqual(
            aggregate.loc[
                0,
                "labse_prediction_reference_std"
            ],
            np.sqrt(0.5)
        )

    def test_aggregate_truncation_count(self):

        result = self.synthetic_semantic_data()

        aggregate = ev.aggregate_semantic_metrics(
            result
        )

        self.assertEqual(
            aggregate.loc[
                0,
                "prediction_labse_truncation_count"
            ],
            1
        )


# ==================================================
# Paired statistical analysis
# ==================================================


class TestPairedStatistics(EvaluationTestCase):

    def test_corpus_statistics_reconstruction(self):

        aligned = self.aligned()

        for metric_name in ["BLEU", "chrF++"]:

            with self.subTest(metric=metric_name):

                prepared = self.prepared(
                    metric_name
                )

                reconstructed = (
                    ev.score_aggregated_statistics(
                        prepared["metric"],
                        prepared[
                            "statistics"
                        ].sum(axis=0)
                    )
                )

                direct = prepared[
                    "metric"
                ].corpus_score(
                    aligned["prediction"].tolist(),
                    [aligned["reference"].tolist()]
                ).score

                self.assertAlmostEqual(
                    reconstructed,
                    direct,
                    places=10
                )

    def test_bootstrap_identical_systems(self):

        prepared = self.prepared()

        result = ev.paired_bootstrap(
            prepared,
            prepared,
            iterations=100,
            seed=42
        )

        self.assertEqual(
            result["observed_difference"],
            0.0
        )

        self.assertEqual(
            result["ci_lower"], 0.0
        )

        self.assertEqual(
            result["ci_upper"], 0.0
        )

    def test_randomization_identical_systems(self):

        prepared = self.prepared()

        result = ev.paired_approximate_randomization(
            prepared,
            prepared,
            iterations=100,
            seed=42
        )

        self.assertEqual(
            result["p_value"], 1.0
        )

    def test_mismatched_paired_ids(self):

        first = self.prepared()

        second = copy.deepcopy(first)

        second["sample_ids"][0] = "unknown"

        with self.assertRaises(ValueError):

            ev.validate_paired_statistics(
                first,
                second
            )

    def test_mismatched_paired_references(self):

        first = self.prepared()

        second = copy.deepcopy(first)

        second["references"][0] = "different"

        with self.assertRaises(ValueError):

            ev.validate_paired_statistics(
                first,
                second
            )

    def test_mismatched_paired_metrics(self):

        first = self.prepared("BLEU")

        second = self.prepared("chrF++")

        with self.assertRaises(ValueError):

            ev.validate_paired_statistics(
                first,
                second
            )

    def test_invalid_bootstrap_iterations(self):

        prepared = self.prepared()

        with self.assertRaises(ValueError):

            ev.paired_bootstrap(
                prepared,
                prepared,
                iterations=0
            )

    def test_invalid_confidence_level(self):

        prepared = self.prepared()

        with self.assertRaises(ValueError):

            ev.paired_bootstrap(
                prepared,
                prepared,
                confidence_level=1.0
            )

    def test_invalid_randomization_iterations(self):

        prepared = self.prepared()

        with self.assertRaises(ValueError):

            ev.paired_approximate_randomization(
                prepared,
                prepared,
                iterations=0
            )

    def test_bootstrap_reproducibility(self):

        first = self.prepared()

        data = self.aligned()

        data["prediction"] = [
            "다른 문장입니다",
            "저는 매일 책을 읽습니다",
            ""
        ]

        second = ev.prepare_metric_statistics(
            data,
            "chrF++",
            "fa_ko",
            self.config
        )

        a = ev.paired_bootstrap(
            first,
            second,
            iterations=100,
            seed=42
        )

        b = ev.paired_bootstrap(
            first,
            second,
            iterations=100,
            seed=42
        )

        self.assertEqual(a, b)

        self.assertGreater(
            a["observed_difference"],
            0
        )

    def test_randomization_reproducibility(self):

        first = self.prepared()

        data = self.aligned()

        data["prediction"] = [
            "",
            "다른 문장입니다",
            ""
        ]

        second = ev.prepare_metric_statistics(
            data,
            "chrF++",
            "fa_ko",
            self.config
        )

        a = ev.paired_approximate_randomization(
            first,
            second,
            iterations=100,
            seed=42
        )

        b = ev.paired_approximate_randomization(
            first,
            second,
            iterations=100,
            seed=42
        )

        self.assertEqual(a, b)

        self.assertGreaterEqual(
            a["p_value"],
            1 / 101
        )

        self.assertLessEqual(
            a["p_value"], 1.0
        )


# ==================================================
# Holm multiple-comparison correction
# ==================================================


class TestHolmCorrection(EvaluationTestCase):

    def test_known_holm_values(self):

        data = pd.DataFrame({
            "family": ["f"] * 4,
            "p_value": [
                0.01, 0.04, 0.03, 0.002
            ]
        })

        result = ev.apply_holm_correction(
            data,
            {"f": 4}
        )

        np.testing.assert_allclose(
            result["p_value_holm"],
            [0.03, 0.06, 0.06, 0.008]
        )

    def test_statsmodels_holm_crosscheck(self):

        rng = np.random.default_rng(42)

        for _ in range(20):

            p_values = rng.uniform(
                0, 1, size=30
            )

            data = pd.DataFrame({
                "family": ["f"] * 30,
                "p_value": p_values
            })

            result = ev.apply_holm_correction(
                data,
                {"f": 30}
            )

            rejected, adjusted, _, _ = (
                multipletests(
                    p_values,
                    alpha=0.05,
                    method="holm"
                )
            )

            np.testing.assert_allclose(
                result["p_value_holm"],
                adjusted
            )

            np.testing.assert_array_equal(
                result["reject_holm"].to_numpy(
                    dtype=bool
                ),
                rejected
            )

    def test_incomplete_family_pending(self):

        data = pd.DataFrame({
            "family": ["f"] * 2,
            "p_value": [0.001, 0.002]
        })

        result = ev.apply_holm_correction(
            data,
            {"f": 30}
        )

        self.assertTrue(
            result["p_value_holm"].isna().all()
        )

        self.assertTrue(
            result["reject_holm"].isna().all()
        )

        self.assertTrue(
            result["holm_status"].eq(
                "PENDING_INCOMPLETE_FAMILY"
            ).all()
        )

    def test_invalid_p_values(self):

        for invalid in [
            -0.1, 1.1, np.nan, np.inf
        ]:

            with self.subTest(p=invalid):

                data = pd.DataFrame({
                    "family": ["f"],
                    "p_value": [invalid]
                })

                with self.assertRaises(ValueError):

                    ev.apply_holm_correction(
                        data,
                        {"f": 1}
                    )

    def test_unknown_family_rejected(self):

        data = pd.DataFrame({
            "family": ["unknown"],
            "p_value": [0.01]
        })

        with self.assertRaises(ValueError):

            ev.apply_holm_correction(
                data,
                {"f": 1}
            )

    def test_oversized_family_rejected(self):

        data = pd.DataFrame({
            "family": ["f", "f"],
            "p_value": [0.01, 0.02]
        })

        with self.assertRaises(ValueError):

            ev.apply_holm_correction(
                data,
                {"f": 1}
            )

    def test_duplicate_hypothesis_rejected(self):

        data = pd.DataFrame({
            "family": ["f", "f"],
            "comparison": ["B2-B1"] * 2,
            "direction": ["fa_ko"] * 2,
            "split": ["synthetic"] * 2,
            "metric": ["chrF++"] * 2,
            "p_value": [0.01, 0.02]
        })

        with self.assertRaises(ValueError):

            ev.apply_holm_correction(
                data,
                {"f": 2}
            )

    def test_separate_family_corrections(self):

        data = pd.DataFrame({
            "family": ["a", "a", "b"],
            "p_value": [0.01, 0.04, 0.03]
        })

        result = ev.apply_holm_correction(
            data,
            {"a": 2, "b": 1}
        )

        np.testing.assert_allclose(
            result["p_value_holm"],
            [0.02, 0.04, 0.03]
        )


# ==================================================
# File-based evaluation
# ==================================================


class TestFileEvaluation(EvaluationTestCase):

    def test_reference_checksum_validation(self):

        with tempfile.TemporaryDirectory() as folder:

            path = Path(folder) / "reference.csv"

            self.references.to_csv(
                path,
                index=False
            )

            digest = ev.sha256_file(path)

            loaded = ev.load_reference_csv(
                path,
                expected_count=3,
                expected_sha256=digest
            )

            self.assertEqual(
                len(loaded), 3
            )

            with self.assertRaises(ValueError):

                ev.load_reference_csv(
                    path,
                    expected_sha256="0" * 64
                )

    def test_prediction_checksum_validation(self):

        with tempfile.TemporaryDirectory() as folder:

            path = Path(folder) / "prediction.csv"

            self.predictions.to_csv(
                path,
                index=False
            )

            digest = ev.sha256_file(path)

            loaded = ev.load_prediction_csv(
                path,
                "B1",
                "fa_ko",
                expected_count=3,
                expected_sha256=digest
            )

            self.assertEqual(
                len(loaded), 3
            )

            with self.assertRaises(ValueError):

                ev.load_prediction_csv(
                    path,
                    "B1",
                    "fa_ko",
                    expected_sha256="0" * 64
                )

    def test_end_to_end_file_evaluation(self):

        with tempfile.TemporaryDirectory() as folder:

            folder = Path(folder)

            reference_path = (
                folder / "reference.csv"
            )

            prediction_path = (
                folder / "prediction.csv"
            )

            self.references.to_csv(
                reference_path,
                index=False
            )

            self.predictions.to_csv(
                prediction_path,
                index=False
            )

            result = ev.evaluate_prediction_file(
                prediction_path=prediction_path,
                reference_path=reference_path,
                system="B1",
                direction="fa_ko",
                split="synthetic",
                config=self.config,

                prediction_sha256=ev.sha256_file(
                    prediction_path
                ),

                reference_sha256=ev.sha256_file(
                    reference_path
                )
            )

            self.assertEqual(
                result["n_samples"], 3
            )

            self.assertAlmostEqual(
                result["bleu"],
                100.0,
                places=8
            )

            self.assertAlmostEqual(
                result["chrf_pp"],
                100.0,
                places=8
            )





class TestStrictHolmMembership(unittest.TestCase):

    def setUp(self):

        import json
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]

        self.membership = json.loads(
            (
                root / "configs"
                / "statistical_family_membership.json"
            ).read_text(encoding="utf-8")
        )

        rows = []

        for family, members in (
            self.membership["family_membership"].items()
        ):

            metric = (
                "chrF++"
                if family.endswith("chrf_pp")
                else "BLEU"
            )

            for member in members:

                family_id, comparison, direction, split = (
                    member.split("__")
                )

                self.assertEqual(family, family_id)

                rows.append({
                    "family": family,
                    "comparison": comparison,
                    "direction": direction,
                    "split": split,
                    "metric": metric,
                    "hypothesis_id": member,
                })

        self.data = pd.DataFrame(rows)

        rng = np.random.default_rng(42)

        self.data["p_value_raw"] = rng.uniform(
            0.0001, 1.0, size=len(self.data)
        )

    def correct(self, data, membership=None):

        return ev.apply_strict_holm_correction(
            data,
            self.membership
            if membership is None
            else membership
        )

    def mandatory_family(self):

        return self.data.loc[
            self.data["family"] == "mandatory_chrf_pp"
        ].copy().reset_index(drop=True)

    def test_all_complete_families(self):

        result = self.correct(self.data)

        self.assertEqual(len(result), 96)

        self.assertTrue(
            result["holm_status"].eq("COMPLETE").all()
        )

        self.assertTrue(
            result["exact_membership_validated"].all()
        )

        self.assertFalse(
            result["p_value_holm"].isna().any()
        )

    def test_statsmodels_exact_family_crosscheck(self):

        result = self.correct(self.data)

        for family, group in result.groupby("family"):

            with self.subTest(family=family):

                rejected, adjusted, _, _ = multipletests(
                    group["p_value_raw"].to_numpy(),
                    alpha=0.05,
                    method="holm"
                )

                np.testing.assert_allclose(
                    group["p_value_holm"],
                    adjusted,
                    rtol=1e-12,
                    atol=1e-12
                )

                np.testing.assert_array_equal(
                    group["reject_holm"].to_numpy(dtype=bool),
                    rejected
                )

    def test_incomplete_valid_family(self):

        data = self.mandatory_family().iloc[:-1]

        result = self.correct(data)

        self.assertEqual(len(result), 35)

        self.assertTrue(
            result["p_value_holm"].isna().all()
        )

        self.assertTrue(
            result["reject_holm"].isna().all()
        )

        self.assertTrue(
            result["holm_status"].eq(
                "PENDING_INCOMPLETE_FAMILY"
            ).all()
        )

    def test_baseline_only_remains_pending(self):

        data = self.data.loc[
            self.data["comparison"] == "B2-B1"
        ].copy()

        result = self.correct(data)

        self.assertEqual(len(result), 12)

        self.assertTrue(
            result["p_value_holm"].isna().all()
        )

    def test_mandatory_complete_optional_absent(self):

        data = self.data.loc[
            self.data["family"].str.startswith("mandatory_")
        ].copy()

        result = self.correct(data)

        self.assertEqual(len(result), 72)

        self.assertTrue(
            result["holm_status"].eq("COMPLETE").all()
        )

    def test_mixed_complete_and_incomplete_families(self):

        complete = self.mandatory_family()

        incomplete = self.data.loc[
            self.data["family"] == "mandatory_bleu"
        ].iloc[:-1]

        data = pd.concat(
            [complete, incomplete],
            ignore_index=True
        )

        result = self.correct(data)

        self.assertTrue(
            result.loc[
                result["family"] == "mandatory_chrf_pp",
                "holm_status"
            ].eq("COMPLETE").all()
        )

        self.assertTrue(
            result.loc[
                result["family"] == "mandatory_bleu",
                "p_value_holm"
            ].isna().all()
        )

    def test_duplicate_hypothesis_rejected(self):

        data = self.mandatory_family()

        data = pd.concat(
            [data.iloc[:-1], data.iloc[[0]]],
            ignore_index=True
        )

        self.assertEqual(len(data), 36)

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_unexpected_comparison_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        data.loc[0, "comparison"] = "E3-B1"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_wrong_metric_family_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        data.loc[0, "metric"] = "BLEU"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_wrong_direction_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        data.loc[0, "direction"] = "en_ko"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_wrong_split_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        data.loc[0, "split"] = "validation"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_wrong_family_assignment_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        data.loc[0, "family"] = "optional_chrf_pp"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_unknown_family_rejected(self):

        data = self.mandatory_family()

        data.loc[0, "family"] = "unknown_family"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_missing_identity_column_rejected(self):

        data = self.mandatory_family().drop(
            columns="direction"
        )

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_null_identity_rejected(self):

        data = self.mandatory_family()

        data.loc[0, "split"] = None

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_empty_identity_rejected(self):

        data = self.mandatory_family()

        data.loc[0, "comparison"] = " "

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_invalid_p_values_rejected(self):

        for invalid in [-0.1, 1.1, np.nan, np.inf]:

            with self.subTest(p=invalid):

                data = self.mandatory_family()

                data.loc[0, "p_value_raw"] = invalid

                with self.assertRaises(ValueError):
                    self.correct(data)

    def test_supplied_hypothesis_id_mismatch(self):

        data = self.mandatory_family()

        data.loc[0, "hypothesis_id"] = "incorrect_id"

        with self.assertRaises(ValueError):
            self.correct(data)

    def test_missing_hypothesis_id_is_generated(self):

        data = self.mandatory_family()

        expected = data["hypothesis_id"].tolist()

        result = self.correct(
            data.drop(columns="hypothesis_id")
        )

        self.assertEqual(
            result["hypothesis_id"].tolist(),
            expected
        )

    def test_duplicate_configured_members_rejected(self):

        from copy import deepcopy

        membership = deepcopy(self.membership)

        members = membership["family_membership"][
            "mandatory_chrf_pp"
        ]

        members[-1] = members[0]

        with self.assertRaises(ValueError):
            self.correct(
                self.mandatory_family(),
                membership
            )

    def test_inconsistent_family_size_rejected(self):

        from copy import deepcopy

        membership = deepcopy(self.membership)

        membership["expected_family_sizes"][
            "mandatory_chrf_pp"
        ] = 35

        with self.assertRaises(ValueError):
            self.correct(
                self.mandatory_family(),
                membership
            )

    def test_input_dataframe_unchanged(self):

        data = self.mandatory_family()

        original = data.copy(deep=True)

        self.correct(data)

        pd.testing.assert_frame_equal(
            data,
            original
        )

    def test_row_order_independence(self):

        original = self.correct(
            self.mandatory_family()
        ).set_index("hypothesis_id").sort_index()

        shuffled = self.correct(
            self.mandatory_family().sample(
                frac=1,
                random_state=42
            )
        ).set_index("hypothesis_id").sort_index()

        np.testing.assert_allclose(
            original["p_value_holm"],
            shuffled["p_value_holm"]
        )

    def test_normalized_duplicate_rejected(self):

        data = self.mandatory_family().drop(
            columns="hypothesis_id"
        )

        duplicate = data.iloc[[0]].copy()

        duplicate["comparison"] = (
            duplicate["comparison"]
            .str.replace("-", " − ", regex=False)
        )

        data = pd.concat(
            [data.iloc[:-1], duplicate],
            ignore_index=True
        )

        with self.assertRaises(ValueError):
            self.correct(data)


if __name__ == "__main__":

    unittest.main(verbosity=2)
