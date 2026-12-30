"""
data/schema.py
Static field type mappings.
Layer: data (bottom).
"""

# Maps field names to their expected Python types for validation.
FIELD_TYPES = {
    "id": str,
    "value": float,
    "category": str,
    "timestamp": str,
}

# Fields that contribute to numeric aggregation.
NUMERIC_FIELDS = ["value"]

# Fields used as record identifiers.
IDENTIFIER_FIELDS = ["id"]
