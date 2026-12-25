"""Shared utility helpers across backend modules."""

import re

FORMULA_PREFIX_RE = re.compile(r"^[\s\t\r]*[=+\-@]")


def split_full_name(full_name: str) -> tuple[str, str]:
    """Split a full name string into (first_name, last_name)."""
    cleaned = " ".join((full_name or "").strip().split())
    if not cleaned:
        return "", ""
    parts = cleaned.split(" ", 1)
    first_name = parts[0]
    last_name = parts[1] if len(parts) > 1 else ""
    return first_name, last_name


def sanitize_csv_cell(value: object) -> str:
    """Neutralize potential spreadsheet formula injection prefixes in CSV cells."""
    text = "" if value is None else str(value)
    if FORMULA_PREFIX_RE.match(text):
        return f"'{text}"
    return text


def get_client_ip(request) -> str | None:
    """Extract the client IP address from the HTTP request safely."""
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
