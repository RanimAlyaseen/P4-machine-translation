
"""Reusable evaluation utilities for Persian–Korean MT.

Dataset: RC2 standard evaluation.
Metrics: SacreBLEU BLEU and chrF++.

Private evaluation inputs must remain outside
public repository artifacts.
"""

import json
import hashlib

from pathlib import Path

import numpy as np
import pandas as pd

from sacrebleu.metrics import BLEU, CHRF


DIRECTIONS = ("fa_ko", "ko_fa")

REFERENCE_COLUMNS = {
    "sample_id",
    "source",
    "target",
    "corpus",
    "pair_id"
}

PREDICTION_COLUMNS = {
    "sample_id",
    "model_id",
    "direction",
    "prediction",
    "latency_ms"
}


def sha256_file(path):
    """Return SHA256 of a file."""

    digest = hashlib.sha256()

    with open(path, "rb") as handle:

        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


def load_config(path):
    """Load evaluation configuration."""

    with open(
        path,
        encoding="utf-8"
    ) as handle:

        config = json.load(handle)

    required = {
        "dataset_version",
        "directions",
        "splits",
        "bleu",
        "chrf",
        "seed"
    }

    missing = required - set(config)

    if missing:

        raise ValueError(
            f"Missing configuration keys: {missing}"
        )

    return config


def require_columns(dataframe, required):
    """Reject missing required columns."""

    missing = set(required) - set(
        dataframe.columns
    )

    if missing:

        raise ValueError(
            f"Missing required columns: {missing}"
        )


def validate_sample_ids(dataframe):
    """Require unique, nonempty sample IDs."""

    require_columns(
        dataframe,
        {"sample_id"}
    )

    if dataframe["sample_id"].isna().any():

        raise ValueError(
            "Missing sample IDs."
        )

    ids = dataframe["sample_id"].astype(str)

    if ids.str.strip().eq("").any():

        raise ValueError(
            "Empty sample IDs."
        )

    if ids.duplicated().any():

        raise ValueError(
            "Duplicate sample IDs."
        )


def validate_reference_dataframe(
    dataframe,
    expected_count=None
):
    """Validate canonical Persian–Korean references.

    Source is Persian.
    Target is Korean.
    Sample IDs, rather than pair IDs, are the
    evaluation alignment keys.
    """

    require_columns(
        dataframe,
        REFERENCE_COLUMNS
    )

    validate_sample_ids(dataframe)

    if expected_count is not None:

        if len(dataframe) != expected_count:

            raise ValueError(
                "Unexpected reference sample count."
            )

    for column in ["source", "target"]:

        if dataframe[column].isna().any():

            raise ValueError(
                f"Missing reference text: {column}"
            )

        if not dataframe[column].map(
            lambda value: isinstance(value, str)
        ).all():

            raise ValueError(
                f"Non-string reference text: {column}"
            )

        if dataframe[column].str.strip().eq("").any():

            raise ValueError(
                f"Empty reference text: {column}"
            )

    return {
        "n_samples": len(dataframe),
        "unique_sample_ids": True,
        "reference_validation": "PASS"
    }


def validate_prediction_dataframe(
    dataframe,
    system,
    direction,
    expected_count=None
):
    """Validate predictions without silently dropping rows.

    Empty predictions are retained and counted.
    Missing or malformed predictions are rejected.
    """

    if direction not in DIRECTIONS:

        raise ValueError(
            "Unsupported translation direction."
        )

    required = PREDICTION_COLUMNS.copy()

    if system == "B2":

        required.add("pivot_text")

    require_columns(
        dataframe,
        required
    )

    validate_sample_ids(dataframe)

    if expected_count is not None:

        if len(dataframe) != expected_count:

            raise ValueError(
                "Unexpected prediction sample count."
            )

    if not dataframe["model_id"].eq(
        system
    ).all():

        raise ValueError(
            "Unexpected system label."
        )

    if not dataframe["direction"].eq(
        direction
    ).all():

        raise ValueError(
            "Unexpected direction label."
        )

    if dataframe["prediction"].isna().any():

        raise ValueError(
            "Missing prediction values."
        )

    if not dataframe["prediction"].map(
        lambda value: isinstance(value, str)
    ).all():

        raise ValueError(
            "Non-string prediction values."
        )

    latency = pd.to_numeric(
        dataframe["latency_ms"],
        errors="coerce"
    )

    if (
        not np.isfinite(latency).all()
        or latency.lt(0).any()
    ):

        raise ValueError(
            "Invalid latency values."
        )

    empty_predictions = int(
        dataframe["prediction"]
        .str.strip()
        .eq("")
        .sum()
    )

    return {
        "n_samples": len(dataframe),
        "empty_predictions": empty_predictions,
        "unique_sample_ids": True,
        "prediction_validation": "PASS"
    }


def load_reference_csv(
    path,
    expected_count=None,
    expected_sha256=None
):
    """Load and optionally verify a reference CSV."""

    if expected_sha256 is not None:

        if sha256_file(path) != expected_sha256:

            raise ValueError(
                "Reference SHA256 mismatch."
            )

    dataframe = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False
    )

    validate_reference_dataframe(
        dataframe,
        expected_count
    )

    return dataframe


def load_prediction_csv(
    path,
    system,
    direction,
    expected_count=None,
    expected_sha256=None
):
    """Load and optionally verify a prediction CSV."""

    if expected_sha256 is not None:

        if sha256_file(path) != expected_sha256:

            raise ValueError(
                "Prediction SHA256 mismatch."
            )

    dataframe = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False
    )

    validate_prediction_dataframe(
        dataframe,
        system,
        direction,
        expected_count
    )

    return dataframe


def align_predictions(
    predictions,
    references,
    system,
    direction,
    expected_count=None
):
    """Join predictions and references by sample ID."""

    validate_reference_dataframe(
        references,
        expected_count
    )

    validate_prediction_dataframe(
        predictions,
        system,
        direction,
        expected_count
    )

    prediction_ids = set(
        predictions["sample_id"]
    )

    reference_ids = set(
        references["sample_id"]
    )

    missing = reference_ids - prediction_ids
    unexpected = prediction_ids - reference_ids

    if missing or unexpected:

        raise ValueError(
            "Sample ID mismatch: "
            f"{len(missing)} missing, "
            f"{len(unexpected)} unexpected."
        )

    if direction == "fa_ko":

        input_column = "source"
        reference_column = "target"

    elif direction == "ko_fa":

        input_column = "target"
        reference_column = "source"

    else:

        raise ValueError(
            "Unsupported translation direction."
        )

    reference_view = references[
        [
            "sample_id",
            input_column,
            reference_column,
            "corpus",
            "pair_id"
        ]
    ].rename(
        columns={
            input_column: "input_text",
            reference_column: "reference"
        }
    )

    aligned = predictions.merge(
        reference_view,
        on="sample_id",
        how="inner",
        validate="one_to_one"
    )

    if len(aligned) != len(references):

        raise ValueError(
            "Incomplete reference alignment."
        )

    return aligned.sort_values(
        "sample_id"
    ).reset_index(drop=True)


def create_metric(
    metric_name,
    direction,
    config
):
    """Create a configured SacreBLEU metric."""

    if direction not in DIRECTIONS:

        raise ValueError(
            "Unsupported translation direction."
        )

    if metric_name == "BLEU":

        return BLEU(
            tokenize=config["bleu"][direction]
        )

    if metric_name == "chrF++":

        return CHRF(
            char_order=config["chrf"]["char_order"],
            word_order=config["chrf"]["word_order"],
            beta=config["chrf"]["beta"]
        )

    raise ValueError(
        f"Unsupported metric: {metric_name}"
    )


def calculate_corpus_metrics(
    dataframe,
    direction,
    config
):
    """Calculate corpus BLEU and chrF++."""

    require_columns(
        dataframe,
        {
            "sample_id",
            "prediction",
            "reference"
        }
    )

    validate_sample_ids(dataframe)

    if len(dataframe) == 0:

        raise ValueError(
            "Cannot score an empty corpus."
        )

    for column in ["prediction", "reference"]:

        if not dataframe[column].map(
            lambda value: isinstance(value, str)
        ).all():

            raise ValueError(
                f"Invalid text values: {column}"
            )

    if dataframe["reference"].str.strip().eq("").any():

        raise ValueError(
            "Empty reference text."
        )

    predictions = dataframe[
        "prediction"
    ].tolist()

    references = dataframe[
        "reference"
    ].tolist()

    bleu = create_metric(
        "BLEU",
        direction,
        config
    )

    chrf = create_metric(
        "chrF++",
        direction,
        config
    )

    bleu_score = bleu.corpus_score(
        predictions,
        [references]
    )

    chrf_score = chrf.corpus_score(
        predictions,
        [references]
    )

    return {
        "n_samples": len(dataframe),
        "bleu": float(bleu_score.score),
        "chrf_pp": float(chrf_score.score),
        "bleu_tokenizer": config["bleu"][direction],
        "bleu_signature": str(bleu.get_signature()),
        "chrf_signature": str(chrf.get_signature())
    }


def evaluate_prediction_file(
    prediction_path,
    reference_path,
    system,
    direction,
    split,
    config,
    prediction_sha256=None,
    reference_sha256=None
):
    """Evaluate one prediction file end to end."""

    if system not in config["systems"]:

        raise ValueError(
            "Unknown evaluation system."
        )

    if split not in config["splits"]:

        raise ValueError(
            "Unknown evaluation split."
        )

    expected_count = config["splits"][split]

    references = load_reference_csv(
        reference_path,
        expected_count,
        reference_sha256
    )

    predictions = load_prediction_csv(
        prediction_path,
        system,
        direction,
        expected_count,
        prediction_sha256
    )

    aligned = align_predictions(
        predictions,
        references,
        system,
        direction,
        expected_count
    )

    metrics = calculate_corpus_metrics(
        aligned,
        direction,
        config
    )

    return {
        "system": system,
        "direction": direction,
        "split": split,
        **metrics
    }


# ==================================================
# LaBSE semantic evaluation
# ==================================================


def load_labse_model(config, device=None):
    """Load the pinned LaBSE model."""

    import torch
    from sentence_transformers import SentenceTransformer

    settings = config["labse"]

    if device is None:

        device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

    model = SentenceTransformer(
        settings["model"],
        revision=settings["revision"],
        device=device,
        trust_remote_code=False
    )

    model.max_seq_length = settings[
        "max_seq_length"
    ]

    model.eval()

    return model


def prepare_semantic_embeddings(
    aligned_runs,
    model,
    config
):
    """Encode unique texts across aligned runs.

    Returns embeddings and token lengths in memory.
    No sentence-level files are written.
    """

    import time
    import torch

    settings = config["labse"]

    max_length = settings["max_seq_length"]
    batch_size = settings["batch_size"]

    if not settings["normalize_embeddings"]:

        raise ValueError(
            "Normalized embeddings are required."
        )

    if model.max_seq_length != max_length:

        raise ValueError(
            "LaBSE sequence length mismatch."
        )

    if not aligned_runs:

        raise ValueError(
            "No aligned runs provided."
        )

    required = {
        "sample_id",
        "input_text",
        "reference",
        "prediction"
    }

    for dataframe in aligned_runs.values():

        require_columns(
            dataframe,
            required
        )

        validate_sample_ids(dataframe)

        for column in [
            "input_text",
            "reference",
            "prediction"
        ]:

            if not dataframe[column].map(
                lambda value: isinstance(value, str)
            ).all():

                raise ValueError(
                    f"Invalid text column: {column}"
                )

    unique_texts = list(
        dict.fromkeys(
            text
            for dataframe in aligned_runs.values()
            for column in [
                "input_text",
                "reference",
                "prediction"
            ]
            for text in dataframe[column].tolist()
        )
    )

    if not unique_texts:

        raise ValueError(
            "No semantic evaluation texts."
        )

    text_to_index = {
        text: index
        for index, text in enumerate(
            unique_texts
        )
    }

    token_lengths = []

    for start in range(
        0,
        len(unique_texts),
        256
    ):

        chunk = unique_texts[
            start:start + 256
        ]

        encoded = model.tokenizer(
            chunk,
            add_special_tokens=True,
            truncation=False,
            padding=False,
            return_length=True,
            verbose=False
        )

        token_lengths.extend(
            encoded["length"]
        )

    token_lengths = np.asarray(
        token_lengths,
        dtype=np.int32
    )

    start_time = time.perf_counter()

    with torch.inference_mode():

        embeddings = model.encode(
            unique_texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=True
        )

    runtime = (
        time.perf_counter() - start_time
    )

    embeddings = np.asarray(embeddings)

    if len(embeddings) != len(unique_texts):

        raise ValueError(
            "Embedding count mismatch."
        )

    if len(token_lengths) != len(unique_texts):

        raise ValueError(
            "Token length count mismatch."
        )

    if not np.isfinite(embeddings).all():

        raise ValueError(
            "Nonfinite embedding values."
        )

    norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    if not np.allclose(
        norms,
        1.0,
        atol=1e-4,
        rtol=0
    ):

        raise ValueError(
            "Embedding normalization failed."
        )

    return {
        "text_to_index": text_to_index,
        "embeddings": embeddings,
        "token_lengths": token_lengths,
        "max_length": max_length,
        "unique_text_count": len(unique_texts),
        "embedding_dimension": embeddings.shape[1],
        "embedding_runtime_s": runtime
    }


def calculate_sentence_semantic_metrics(
    dataframe,
    embedding_cache,
    system,
    direction,
    split
):
    """Calculate aligned sentence-level similarities.

    Returned rows contain private sample identifiers.
    They must not be committed to GitHub.
    """

    require_columns(
        dataframe,
        {
            "sample_id",
            "input_text",
            "reference",
            "prediction"
        }
    )

    validate_sample_ids(dataframe)

    index = embedding_cache["text_to_index"]
    embeddings = embedding_cache["embeddings"]

    lengths = embedding_cache[
        "token_lengths"
    ]

    max_length = embedding_cache[
        "max_length"
    ]

    source_indices = np.asarray([
        index[text]
        for text in dataframe["input_text"]
    ])

    reference_indices = np.asarray([
        index[text]
        for text in dataframe["reference"]
    ])

    prediction_indices = np.asarray([
        index[text]
        for text in dataframe["prediction"]
    ])

    source_embeddings = embeddings[
        source_indices
    ]

    reference_embeddings = embeddings[
        reference_indices
    ]

    prediction_embeddings = embeddings[
        prediction_indices
    ]

    prediction_reference = np.clip(
        np.sum(
            prediction_embeddings
            * reference_embeddings,
            axis=1
        ),
        -1.0,
        1.0
    )

    prediction_source = np.clip(
        np.sum(
            prediction_embeddings
            * source_embeddings,
            axis=1
        ),
        -1.0,
        1.0
    )

    result = pd.DataFrame({
        "sample_id": dataframe[
            "sample_id"
        ].tolist(),

        "system": system,
        "direction": direction,
        "split": split,

        "labse_prediction_reference":
            prediction_reference,

        "labse_prediction_source":
            prediction_source,

        "prediction_token_length":
            lengths[prediction_indices],

        "reference_token_length":
            lengths[reference_indices],

        "source_token_length":
            lengths[source_indices]
    })

    for text_type in [
        "prediction",
        "reference",
        "source"
    ]:

        result[
            f"{text_type}_labse_truncation_flag"
        ] = (
            result[
                f"{text_type}_token_length"
            ] > max_length
        )

    if not np.isfinite(
        result[
            [
                "labse_prediction_reference",
                "labse_prediction_source"
            ]
        ].to_numpy()
    ).all():

        raise ValueError(
            "Nonfinite semantic similarity."
        )

    return result


def aggregate_semantic_metrics(
    sentence_dataframe
):
    """Return aggregate semantic statistics."""

    records = []

    for (
        system,
        direction,
        split
    ), group in sentence_dataframe.groupby(
        ["system", "direction", "split"],
        sort=True
    ):

        record = {
            "system": system,
            "direction": direction,
            "split": split,
            "n_samples": len(group)
        }

        for column in [
            "labse_prediction_reference",
            "labse_prediction_source"
        ]:

            values = group[column].to_numpy(
                dtype=np.float64
            )

            record[f"{column}_mean"] = float(
                np.mean(values)
            )

            record[f"{column}_std"] = (
                float(np.std(values, ddof=1))
                if len(values) > 1
                else None
            )

            record[f"{column}_median"] = float(
                np.median(values)
            )

            for percentile in [
                5, 25, 75, 95
            ]:

                record[
                    f"{column}_p{percentile:02d}"
                ] = float(
                    np.percentile(
                        values,
                        percentile
                    )
                )

        for text_type in [
            "prediction",
            "reference",
            "source"
        ]:

            record[
                f"{text_type}_labse_truncation_count"
            ] = int(
                group[
                    f"{text_type}_labse_truncation_flag"
                ].sum()
            )

        records.append(record)

    return pd.DataFrame(records)


def evaluate_semantic_runs(
    aligned_runs,
    config,
    model=None
):
    """Evaluate semantic similarity for multiple runs.

    Returns aggregate results, private sentence-level
    results and aggregate execution metadata.
    """

    if model is None:

        model = load_labse_model(config)

    cache = prepare_semantic_embeddings(
        aligned_runs,
        model,
        config
    )

    sentence_results = []

    for (
        system,
        direction,
        split
    ), dataframe in aligned_runs.items():

        sentence_results.append(
            calculate_sentence_semantic_metrics(
                dataframe,
                cache,
                system,
                direction,
                split
            )
        )

    sentence_dataframe = pd.concat(
        sentence_results,
        ignore_index=True
    )

    aggregate_dataframe = (
        aggregate_semantic_metrics(
            sentence_dataframe
        )
    )

    metadata = {
        "model": config["labse"]["model"],
        "revision": config["labse"]["revision"],
        "max_sequence_length":
            config["labse"]["max_seq_length"],
        "batch_size":
            config["labse"]["batch_size"],
        "normalize_embeddings": True,
        "similarity": "cosine",
        "unique_text_count":
            cache["unique_text_count"],
        "embedding_dimension":
            cache["embedding_dimension"],
        "embedding_runtime_s":
            cache["embedding_runtime_s"],
        "evaluated_predictions":
            len(sentence_dataframe)
    }

    return (
        aggregate_dataframe,
        sentence_dataframe,
        metadata
    )


# ==================================================
# Paired statistical analysis
# ==================================================


def extract_metric_statistics(
    metric,
    predictions,
    references
):
    """Extract additive corpus metric statistics.

    Uses SacreBLEU 2.5.1 internal statistics API.
    """

    import sacrebleu

    if sacrebleu.__version__ != "2.5.1":

        raise RuntimeError(
            "Statistical implementation requires "
            "SacreBLEU 2.5.1."
        )

    predictions = list(predictions)
    references = list(references)

    if len(predictions) != len(references):

        raise ValueError(
            "Prediction/reference length mismatch."
        )

    if not predictions:

        raise ValueError(
            "Cannot extract statistics from empty corpus."
        )

    statistics = np.asarray(
        metric._extract_corpus_statistics(
            predictions,
            [references]
        ),
        dtype=np.int64
    )

    if (
        statistics.ndim != 2
        or statistics.shape[0] != len(predictions)
        or np.any(statistics < 0)
    ):

        raise ValueError(
            "Invalid corpus metric statistics."
        )

    return statistics


def score_aggregated_statistics(
    metric,
    aggregated_statistics
):
    """Calculate corpus score from summed statistics."""

    return float(
        metric._compute_score_from_stats(
            np.asarray(
                aggregated_statistics
            ).tolist()
        ).score
    )


def prepare_metric_statistics(
    dataframe,
    metric_name,
    direction,
    config
):
    """Prepare sorted, sample-aligned metric statistics."""

    require_columns(
        dataframe,
        {
            "sample_id",
            "prediction",
            "reference"
        }
    )

    validate_sample_ids(dataframe)

    ordered = dataframe.sort_values(
        "sample_id"
    ).reset_index(drop=True)

    metric = create_metric(
        metric_name,
        direction,
        config
    )

    statistics = extract_metric_statistics(
        metric,
        ordered["prediction"].tolist(),
        ordered["reference"].tolist()
    )

    return {
        "sample_ids":
            ordered["sample_id"].tolist(),

        "references":
            ordered["reference"].tolist(),

        "statistics": statistics,

        "metric": metric,

        "metric_name": metric_name,

        "direction": direction
    }


def validate_paired_statistics(
    first,
    second
):
    """Require identical evaluation samples and references."""

    if list(first["sample_ids"]) != list(
        second["sample_ids"]
    ):

        raise ValueError(
            "Paired sample IDs do not match."
        )

    if list(first["references"]) != list(
        second["references"]
    ):

        raise ValueError(
            "Paired references do not match."
        )

    for key in [
        "metric_name",
        "direction"
    ]:

        if first[key] != second[key]:

            raise ValueError(
                f"Paired setting mismatch: {key}"
            )

    first_stats = np.asarray(
        first["statistics"]
    )

    second_stats = np.asarray(
        second["statistics"]
    )

    if (
        first_stats.ndim != 2
        or second_stats.ndim != 2
        or first_stats.shape != second_stats.shape
    ):

        raise ValueError(
            "Paired statistics shape mismatch."
        )

    n = len(first["sample_ids"])

    if n == 0:

        raise ValueError(
            "No paired samples."
        )

    if first_stats.shape[0] != n:

        raise ValueError(
            "Sample/statistics count mismatch."
        )

    if len(set(first["sample_ids"])) != n:

        raise ValueError(
            "Duplicate paired sample IDs."
        )

    for stats in [first_stats, second_stats]:

        if not np.isfinite(stats).all():

            raise ValueError(
                "Nonfinite metric statistics."
            )

        if np.any(stats < 0):

            raise ValueError(
                "Negative metric statistics."
            )

    return first_stats, second_stats


def paired_bootstrap(
    first,
    second,
    iterations=10000,
    seed=42,
    confidence_level=0.95
):
    """Paired percentile bootstrap confidence interval.

    Difference convention: first system minus second.
    Corpus metrics are recomputed for every resample.
    """

    if iterations < 1:

        raise ValueError(
            "Bootstrap iterations must be positive."
        )

    if not 0 < confidence_level < 1:

        raise ValueError(
            "Invalid confidence level."
        )

    first_stats, second_stats = (
        validate_paired_statistics(
            first,
            second
        )
    )

    metric = first["metric"]
    n = len(first_stats)

    first_score = score_aggregated_statistics(
        metric,
        first_stats.sum(axis=0)
    )

    second_score = score_aggregated_statistics(
        metric,
        second_stats.sum(axis=0)
    )

    observed_difference = (
        first_score - second_score
    )

    rng = np.random.default_rng(seed)

    differences = np.empty(
        iterations,
        dtype=np.float64
    )

    for iteration in range(iterations):

        indices = rng.integers(
            0,
            n,
            size=n
        )

        weights = np.bincount(
            indices,
            minlength=n
        )

        first_aggregate = (
            weights @ first_stats
        )

        second_aggregate = (
            weights @ second_stats
        )

        differences[iteration] = (
            score_aggregated_statistics(
                metric,
                first_aggregate
            )
            -
            score_aggregated_statistics(
                metric,
                second_aggregate
            )
        )

    alpha = 1 - confidence_level

    lower, upper = np.percentile(
        differences,
        [
            100 * alpha / 2,
            100 * (1 - alpha / 2)
        ]
    )

    return {
        "n_samples": n,

        "first_score": first_score,

        "second_score": second_score,

        "observed_difference":
            observed_difference,

        "bootstrap_mean":
            float(np.mean(differences)),

        "bootstrap_std": (
            float(np.std(differences, ddof=1))
            if iterations > 1
            else 0.0
        ),

        "ci_lower": float(lower),

        "ci_upper": float(upper),

        "confidence_level":
            confidence_level,

        "iterations": iterations,

        "seed": seed,

        "ci_excludes_zero":
            bool(lower > 0 or upper < 0)
    }


def paired_approximate_randomization(
    first,
    second,
    iterations=10000,
    seed=42
):
    """Two-sided paired approximate randomization.

    Independently swap paired system statistics
    with probability 0.5 for each sample.

    Monte Carlo p-value uses plus-one correction.
    """

    if iterations < 1:

        raise ValueError(
            "Randomization iterations must be positive."
        )

    first_stats, second_stats = (
        validate_paired_statistics(
            first,
            second
        )
    )

    metric = first["metric"]
    n = len(first_stats)

    first_total = first_stats.sum(axis=0)
    second_total = second_stats.sum(axis=0)

    first_score = score_aggregated_statistics(
        metric,
        first_total
    )

    second_score = score_aggregated_statistics(
        metric,
        second_total
    )

    observed_difference = (
        first_score - second_score
    )

    paired_delta = (
        second_stats - first_stats
    )

    rng = np.random.default_rng(seed)

    extreme_count = 0

    for iteration in range(iterations):

        swap_mask = rng.integers(
            0,
            2,
            size=n
        )

        swap_delta = (
            swap_mask @ paired_delta
        )

        randomized_first = (
            first_total + swap_delta
        )

        randomized_second = (
            second_total - swap_delta
        )

        randomized_difference = (
            score_aggregated_statistics(
                metric,
                randomized_first
            )
            -
            score_aggregated_statistics(
                metric,
                randomized_second
            )
        )

        if abs(randomized_difference) >= (
            abs(observed_difference) - 1e-12
        ):

            extreme_count += 1

    p_value = (
        extreme_count + 1
    ) / (
        iterations + 1
    )

    return {
        "n_samples": n,

        "first_score": first_score,

        "second_score": second_score,

        "observed_difference":
            observed_difference,

        "p_value": float(p_value),

        "extreme_count": extreme_count,

        "iterations": iterations,

        "seed": seed,

        "alternative": "two-sided",

        "p_value_correction": "plus-one"
    }


def apply_holm_correction(
    dataframe,
    expected_family_sizes,
    alpha=0.05,
    family_column="family",
    p_column="p_value"
):
    """Apply Holm correction only to complete families.

    Incomplete families retain raw p-values and receive
    an explicit pending status.
    """

    require_columns(
        dataframe,
        {
            family_column,
            p_column
        }
    )

    if not 0 < alpha < 1:

        raise ValueError(
            "Invalid significance level."
        )

    result = dataframe.copy().reset_index(
        drop=True
    )

    if result[family_column].isna().any():

        raise ValueError(
            "Missing hypothesis family."
        )

    result[p_column] = pd.to_numeric(
        result[p_column],
        errors="raise"
    )

    if (
        not np.isfinite(
            result[p_column]
        ).all()
        or not result[p_column].between(
            0, 1
        ).all()
    ):

        raise ValueError(
            "Invalid raw p-values."
        )

    identity_columns = [
        family_column,
        "comparison",
        "direction",
        "split",
        "metric"
    ]

    if set(identity_columns).issubset(
        result.columns
    ):

        if result.duplicated(
            identity_columns
        ).any():

            raise ValueError(
                "Duplicate statistical hypotheses."
            )

    result["p_value_holm"] = np.nan

    result["reject_holm"] = pd.Series(
        pd.NA,
        index=result.index,
        dtype="boolean"
    )

    result["family_size_expected"] = 0
    result["family_size_observed"] = 0

    result["holm_status"] = (
        "PENDING_INCOMPLETE_FAMILY"
    )

    for family, group in result.groupby(
        family_column,
        sort=True
    ):

        if family not in expected_family_sizes:

            raise ValueError(
                f"Unknown hypothesis family: {family}"
            )

        expected = expected_family_sizes[
            family
        ]

        observed = len(group)

        if expected < 1:

            raise ValueError(
                "Invalid expected family size."
            )

        if observed > expected:

            raise ValueError(
                "Observed family exceeds planned size."
            )

        result.loc[
            group.index,
            "family_size_expected"
        ] = expected

        result.loc[
            group.index,
            "family_size_observed"
        ] = observed

        if observed < expected:

            continue

        p_values = group[p_column].to_numpy(
            dtype=np.float64
        )

        order = np.argsort(
            p_values,
            kind="stable"
        )

        sorted_p = p_values[order]

        adjusted_sorted = np.minimum(
            1.0,
            np.maximum.accumulate(
                sorted_p
                * (
                    observed
                    - np.arange(observed)
                )
            )
        )

        adjusted = np.empty_like(
            adjusted_sorted
        )

        adjusted[order] = adjusted_sorted

        result.loc[
            group.index,
            "p_value_holm"
        ] = adjusted

        result.loc[
            group.index,
            "reject_holm"
        ] = adjusted <= alpha

        result.loc[
            group.index,
            "holm_status"
        ] = "COMPLETE"

    return result



def apply_strict_holm_correction(
    dataframe,
    membership_config,
    p_column="p_value_raw"
):
    """Apply Holm correction using exact planned membership.

    Incomplete valid families remain pending.
    Unexpected, duplicated or incorrectly assigned hypotheses
    raise an error before any correction is performed.

    The existing Holm implementation performs the numerical
    correction after membership validation.
    """

    required_columns = {
        "family",
        "comparison",
        "direction",
        "split",
        "metric",
        p_column,
    }

    require_columns(dataframe, required_columns)

    expected_sizes = membership_config[
        "expected_family_sizes"
    ]

    expected_membership = membership_config[
        "family_membership"
    ]

    alpha = membership_config.get("alpha", 0.05)

    if membership_config.get("correction_method") != "holm":
        raise ValueError("Expected Holm correction configuration.")

    if set(expected_sizes) != set(expected_membership):
        raise ValueError("Inconsistent family configuration.")

    all_expected_ids = set()

    for family, expected_size in expected_sizes.items():

        members = expected_membership[family]

        if (
            not isinstance(expected_size, int)
            or isinstance(expected_size, bool)
            or expected_size < 1
        ):
            raise ValueError("Invalid expected family size.")

        if len(members) != expected_size:
            raise ValueError(
                f"Incorrect configured membership size: {family}"
            )

        if len(set(members)) != expected_size:
            raise ValueError(
                f"Duplicate configured hypotheses: {family}"
            )

        if not all(
            isinstance(member, str)
            and member.startswith(f"{family}__")
            for member in members
        ):
            raise ValueError(
                f"Invalid configured hypothesis identity: {family}"
            )

        if all_expected_ids.intersection(members):
            raise ValueError(
                "Hypothesis assigned to multiple families."
            )

        all_expected_ids.update(members)

    result = dataframe.copy().reset_index(drop=True)

    identity_columns = [
        "family",
        "comparison",
        "direction",
        "split",
        "metric",
    ]

    if result[identity_columns].isna().any().any():
        raise ValueError("Missing hypothesis identity.")

    for column in identity_columns:

        result[column] = (
            result[column].astype(str).str.strip()
        )

        if result[column].eq("").any():
            raise ValueError(
                f"Empty hypothesis identity: {column}"
            )

    result["comparison"] = (
        result["comparison"]
        .str.replace("−", "-", regex=False)
        .str.replace("–", "-", regex=False)
        .str.replace(" ", "", regex=False)
    )

    metric_aliases = {
        "bleu": "BLEU",
        "chrf++": "chrF++",
        "chrf_pp": "chrF++",
        "chrfpp": "chrF++",
    }

    normalized_metrics = (
        result["metric"].str.lower().map(metric_aliases)
    )

    if normalized_metrics.isna().any():
        raise ValueError("Unexpected statistical metric.")

    result["metric"] = normalized_metrics

    if result.duplicated(identity_columns).any():
        raise ValueError("Duplicate statistical hypotheses.")

    generated_ids = []

    for row in result.itertuples(index=False):

        family = row.family

        if family not in expected_sizes:
            raise ValueError(
                f"Unknown hypothesis family: {family}"
            )

        metric_key = (
            "chrf_pp"
            if row.metric == "chrF++"
            else "bleu"
        )

        if not family.endswith(f"_{metric_key}"):
            raise ValueError(
                "Metric does not match hypothesis family."
            )

        hypothesis_id = (
            f"{family}__{row.comparison}__"
            f"{row.direction}__{row.split}"
        )

        if hypothesis_id not in expected_membership[family]:
            raise ValueError(
                f"Unexpected hypothesis: {hypothesis_id}"
            )

        generated_ids.append(hypothesis_id)

    if "hypothesis_id" in result.columns:

        supplied_ids = (
            result["hypothesis_id"].astype(str).tolist()
        )

        if supplied_ids != generated_ids:
            raise ValueError(
                "Supplied hypothesis IDs do not match identities."
            )

    result["hypothesis_id"] = generated_ids

    if result["hypothesis_id"].duplicated().any():
        raise ValueError("Duplicate hypothesis identifiers.")

    for family, group in result.groupby("family"):

        observed = set(group["hypothesis_id"])
        expected = set(expected_membership[family])

        if not observed.issubset(expected):
            raise ValueError(
                f"Unexpected family membership: {family}"
            )

        if len(group) == expected_sizes[family]:

            if observed != expected:
                raise ValueError(
                    f"Incorrect complete membership: {family}"
                )

    corrected = apply_holm_correction(
        result,
        expected_family_sizes=expected_sizes,
        alpha=alpha,
        family_column="family",
        p_column=p_column,
    )

    corrected["exact_membership_validated"] = True

    return corrected




# ==================================================
# Standalone command-line interface
# ==================================================


def build_argument_parser():
    """Create the standalone evaluation CLI."""

    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Persian-Korean machine translation "
            "evaluation."
        )
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # ------------------------------------------
    # Single-system evaluation
    # ------------------------------------------

    score = subparsers.add_parser(
        "score",
        help="Evaluate one prediction file."
    )

    score.add_argument(
        "--config",
        type=Path,
        required=True
    )

    score.add_argument(
        "--references",
        type=Path,
        required=True
    )

    score.add_argument(
        "--predictions",
        type=Path,
        required=True
    )

    score.add_argument(
        "--system",
        required=True
    )

    score.add_argument(
        "--direction",
        choices=DIRECTIONS,
        required=True
    )

    score.add_argument(
        "--split",
        required=True
    )

    score.add_argument(
        "--reference-sha256",
        required=True
    )

    score.add_argument(
        "--prediction-sha256",
        required=True
    )

    score.add_argument(
        "--output",
        type=Path,
        required=True
    )

    score.add_argument(
        "--semantic",
        action="store_true",
        help="Include LaBSE semantic evaluation."
    )

    score.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default=None
    )

    # ------------------------------------------
    # Paired statistical comparison
    # ------------------------------------------

    compare = subparsers.add_parser(
        "compare",
        help="Compare two aligned systems."
    )

    compare.add_argument(
        "--config",
        type=Path,
        required=True
    )

    compare.add_argument(
        "--references",
        type=Path,
        required=True
    )

    compare.add_argument(
        "--reference-sha256",
        required=True
    )

    for label in ["first", "second"]:

        compare.add_argument(
            f"--{label}-predictions",
            type=Path,
            required=True
        )

        compare.add_argument(
            f"--{label}-system",
            required=True
        )

        compare.add_argument(
            f"--{label}-sha256",
            required=True
        )

    compare.add_argument(
        "--direction",
        choices=DIRECTIONS,
        required=True
    )

    compare.add_argument(
        "--split",
        required=True
    )

    compare.add_argument(
        "--output",
        type=Path,
        required=True
    )

    return parser


def write_aggregate_json(path, payload):
    """Write aggregate output without overwriting files."""

    path = Path(path)

    if path.suffix.lower() != ".json":

        raise ValueError(
            "Output must be a JSON file."
        )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    serialized = json.dumps(
        payload,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

    with open(
        path,
        "x",
        encoding="utf-8"
    ) as handle:

        handle.write(serialized + "\n")


def validate_cli_settings(
    config,
    systems,
    direction,
    split
):
    """Check requested systems and evaluation settings."""

    if direction not in config["directions"]:

        raise ValueError(
            "Direction not configured."
        )

    if split not in config["splits"]:

        raise ValueError(
            "Unknown evaluation split."
        )

    for system in systems:

        if system not in config["systems"]:

            raise ValueError(
                "Unknown evaluation system."
            )

    return int(config["splits"][split])


def cli_score(args):
    """Execute single-system corpus evaluation."""

    import sacrebleu
    import platform

    config = load_config(args.config)

    expected_count = validate_cli_settings(
        config,
        [args.system],
        args.direction,
        args.split
    )

    references = load_reference_csv(
        args.references,
        expected_count,
        args.reference_sha256
    )

    predictions = load_prediction_csv(
        args.predictions,
        args.system,
        args.direction,
        expected_count,
        args.prediction_sha256
    )

    aligned = align_predictions(
        predictions,
        references,
        args.system,
        args.direction,
        expected_count
    )

    corpus_metrics = calculate_corpus_metrics(
        aligned,
        args.direction,
        config
    )

    result = {
        "command": "score",
        "dataset_version": config["dataset_version"],
        "system": args.system,
        "direction": args.direction,
        "split": args.split,

        "corpus_metrics": corpus_metrics,

        "empty_predictions": int(
            aligned["prediction"]
            .str.strip()
            .eq("")
            .sum()
        ),

        "reference_sha256":
            sha256_file(args.references),

        "prediction_sha256":
            sha256_file(args.predictions),

        "config_sha256":
            sha256_file(args.config),

        "evaluation_script_sha256":
            sha256_file(Path(__file__)),

        "python_version":
            platform.python_version(),

        "sacrebleu_version":
            sacrebleu.__version__,

        "semantic_evaluation": "NOT_REQUESTED",

        "private_sentence_output": False
    }

    if args.semantic:

        import torch
        import importlib.metadata as metadata

        model = load_labse_model(
            config,
            device=args.device
        )

        aggregate, sentence_results, semantic_metadata = (
            evaluate_semantic_runs(
                {
                    (
                        args.system,
                        args.direction,
                        args.split
                    ): aligned
                },
                config,
                model=model
            )
        )

        semantic_metadata.update({
            "device": str(model.device),
            "torch_version": torch.__version__,
            "sentence_transformers_version":
                metadata.version("sentence-transformers"),
            "transformers_version":
                metadata.version("transformers"),
            "gpu_model": (
                torch.cuda.get_device_name(model.device)
                if model.device.type == "cuda"
                else None
            )
        })

        result["semantic_evaluation"] = "COMPLETE"

        result["semantic_metrics"] = json.loads(
            aggregate.to_json(orient="records")
        )[0]

        result["semantic_metadata"] = semantic_metadata

        # Do not write sentence-level results.
        del sentence_results

    return result


def cli_compare(args):
    """Execute paired corpus-level statistical tests."""

    import sacrebleu

    config = load_config(args.config)

    if args.first_system == args.second_system:

        raise ValueError(
            "Comparison requires different system labels."
        )

    expected_count = validate_cli_settings(
        config,
        [
            args.first_system,
            args.second_system
        ],
        args.direction,
        args.split
    )

    references = load_reference_csv(
        args.references,
        expected_count,
        args.reference_sha256
    )

    first_predictions = load_prediction_csv(
        args.first_predictions,
        args.first_system,
        args.direction,
        expected_count,
        args.first_sha256
    )

    second_predictions = load_prediction_csv(
        args.second_predictions,
        args.second_system,
        args.direction,
        expected_count,
        args.second_sha256
    )

    first_aligned = align_predictions(
        first_predictions,
        references,
        args.first_system,
        args.direction,
        expected_count
    )

    second_aligned = align_predictions(
        second_predictions,
        references,
        args.second_system,
        args.direction,
        expected_count
    )

    settings = config["statistics"]

    results = []

    for metric_name in ["BLEU", "chrF++"]:

        first = prepare_metric_statistics(
            first_aligned,
            metric_name,
            args.direction,
            config
        )

        second = prepare_metric_statistics(
            second_aligned,
            metric_name,
            args.direction,
            config
        )

        bootstrap = paired_bootstrap(
            first,
            second,
            iterations=settings[
                "bootstrap_iterations"
            ],
            seed=config["seed"],
            confidence_level=settings[
                "confidence_level"
            ]
        )

        randomization = paired_approximate_randomization(
            first,
            second,
            iterations=settings[
                "randomization_iterations"
            ],
            seed=config["seed"]
        )

        results.append({
            "metric": metric_name,
            "bootstrap": bootstrap,
            "approximate_randomization": randomization,
            "p_value_holm": None,
            "holm_status":
                "PENDING_COMPLETE_HYPOTHESIS_FAMILY"
        })

    return {
        "command": "compare",

        "dataset_version":
            config["dataset_version"],

        "comparison": (
            args.first_system
            + "-"
            + args.second_system
        ),

        "difference_convention":
            "first system minus second system",

        "direction": args.direction,
        "split": args.split,

        "n_samples": expected_count,

        "reference_sha256":
            sha256_file(args.references),

        "first_prediction_sha256":
            sha256_file(args.first_predictions),

        "second_prediction_sha256":
            sha256_file(args.second_predictions),

        "config_sha256":
            sha256_file(args.config),

        "evaluation_script_sha256":
            sha256_file(Path(__file__)),

        "sacrebleu_version":
            sacrebleu.__version__,

        "results": results,

        "private_sentence_output": False,

        "limitations": [
            "Raw p-values are not Holm-adjusted.",
            "Complete hypothesis families must "
            "be corrected together.",
            "Sample-level dependence may affect "
            "statistical inference.",
            "Nonsignificance does not establish "
            "equivalence."
        ]
    }


def main(argv=None):
    """Run the standalone command-line interface."""

    parser = build_argument_parser()

    args = parser.parse_args(argv)

    if args.output.exists():

        parser.error(
            "Output already exists. "
            "Choose a new output filename."
        )

    if args.command == "score":

        result = cli_score(args)

    elif args.command == "compare":

        result = cli_compare(args)

    else:

        parser.error("Unsupported command.")

    write_aggregate_json(
        args.output,
        result
    )

    print(
        "Aggregate evaluation saved:",
        args.output
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
