"""
services/source.py
Fetch/persist boundary. A stub for now: it returns the fixed records below.
Layer: services. Allowed imports: engine, data.
"""

from src.engine.aggregate import aggregate_records

# Stub dataset standing in for a real fetch (no external deps, no network calls).
_STUB_RECORDS = [
    {"id": "rec-001", "value": 0.72, "category": "alpha", "timestamp": "2024-01-01T00:00:00Z"},
    {"id": "rec-002", "value": 0.58, "category": "beta",  "timestamp": "2024-01-02T00:00:00Z"},
    {"id": "rec-003", "value": 0.81, "category": "alpha", "timestamp": "2024-01-03T00:00:00Z"},
]


def load_and_aggregate(config):
    """
    Return an aggregated result over the stub records.

    The records are simulated, so the result is returned only while the config
    records the opt-in, allow_simulated_output.

    Args:
        config: dict with 'version' (str), 'signal_threshold' (float),
                'stub_confidence' (float) and 'allow_simulated_output' (bool)

    Raises:
        RuntimeError: the config does not opt in to simulated output

    Returns:
        dict with keys:
            result          - float or None
            signal_detected - bool, or None when there was nothing to judge
            mean            - float or None
            provenance      - str
            confidence      - float 0–1
            data_status     - 'simulated' | 'live'
            weights_version - str
    """
    if config.get("allow_simulated_output") is not True:
        raise RuntimeError("simulated result refused: allow_simulated_output is not true in the config")

    records = list(_STUB_RECORDS)
    aggregated = aggregate_records(records, config)

    return {
        "result": aggregated["result"],
        "signal_detected": aggregated["signal_detected"],
        "mean": aggregated["mean"],
        "provenance": f"stub source: {aggregated['provenance']}",
        # The engine's confidence, capped by the injected trust level for stub
        # data: simulated input can lower confidence but not raise it.
        "confidence": min(aggregated["confidence"], config["stub_confidence"]),
        "data_status": "simulated",
        "weights_version": aggregated["weights_version"],
    }
