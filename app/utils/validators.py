"""Reusable input validators."""
from app.utils.errors import api_error


def require_fields(data: dict, *fields):
    """Return error response if any required field is missing, else None."""
    missing = [f for f in fields if not data or f not in data]
    if missing:
        return api_error("MISSING_FIELDS", f"Missing: {', '.join(missing)}", 400)
    return None
