"""
engine/aggregate.py
Pure aggregation logic.
Layer: engine. Allowed imports: data only.
"""

from src.data.schema import NUMERIC_FIELDS


def aggregate_records(records, config):
    """
    Aggregate a list of records and determine whether a signal is present.

    Args:
        records: list of dicts, each with fields matching schema.FIELD_TYPES
        config:  dict with 'version' (str), 'signal_threshold' (float)
                 and 'full_confidence_records' (int)

    Returns:
        dict with keys:
            mean            - float or None
            signal_detected - bool, or None when there was nothing to judge
            result          - mean if signal detected, else None
            provenance      - str describing how the result was derived
            confidence      - float 0–1: how much evidence there was, whichever
                              way the result went
            weights_version - str, config version used
    """
    if not records:
        return {
            "mean": None,
            "signal_detected": None,
            "result": None,
            "provenance": "no records provided",
            "confidence": 0.0,
            "weights_version": config["version"],
        }

    field = NUMERIC_FIELDS[0]
    values = [r[field] for r in records if field in r]

    if not values:
        return {
            "mean": None,
            "signal_detected": None,
            "result": None,
            "provenance": f"no values found for field '{field}'",
            "confidence": 0.0,
            "weights_version": config["version"],
        }

    threshold = config["signal_threshold"]
    mean = sum(values) / len(values)
    signal_detected = mean >= threshold

    return {
        "mean": mean,
        "signal_detected": signal_detected,
        "result": mean if signal_detected else None,
        "provenance": (
            f"mean({field}) over {len(values)} of {len(records)} records = {mean:.4f}; "
            f"threshold={threshold} (config v{config['version']}); "
            f"signal={'detected' if signal_detected else 'not detected'}"
        ),
        "confidence": min(1.0, len(values) / config["full_confidence_records"]),
        "weights_version": config["version"],
    }
