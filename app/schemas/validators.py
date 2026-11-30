from datetime import datetime
from app import clock
from app.clock import normalize_utc


def validate_non_empty_text(value: str) -> str:
    if not value.strip():
        raise ValueError("Text cannot be empty or contain only whitespace")

    return value


def validate_expiration(value):
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Expiration timestamp must include an explicit timezone")

    value = normalize_utc(value)
    if value <= normalize_utc(clock.get_current_time()):
        raise ValueError("Expiration date must be in the future")
    return value
