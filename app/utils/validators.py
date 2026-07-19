from __future__ import annotations

import re


RESERVED_SHORT_CODES = {"api", "docs", "redoc", "openapi.json", "health", "favicon.ico"}
SHORT_CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,32}$")


def validate_alias(alias: str) -> str:
    if alias in RESERVED_SHORT_CODES:
        raise ValueError("That alias is reserved.")
    if not SHORT_CODE_PATTERN.fullmatch(alias):
        raise ValueError("Custom aliases may only contain letters, numbers, underscores, and hyphens.")
    return alias
