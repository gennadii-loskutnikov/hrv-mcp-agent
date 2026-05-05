import re
from dataclasses import dataclass

ALLOWED_FIRST_TOKENS = frozenset(["select", "with", "pragma"])

BLOCKED_KEYWORDS = frozenset([
    "insert", "update", "delete", "drop", "alter", "create",
    "replace", "vacuum", "attach", "detach", "truncate",
])


@dataclass
class ValidationResult:
    ok: bool
    error: str | None


def validate(sql: str) -> ValidationResult:
    cleaned = _strip_comments(sql).strip()

    if not cleaned:
        return ValidationResult(ok=False, error="Empty query")

    first_token = re.split(r"\s+", cleaned)[0].lower().rstrip(";")
    if first_token not in ALLOWED_FIRST_TOKENS:
        return ValidationResult(
            ok=False,
            error=f"Only SELECT, WITH, and PRAGMA table_info are allowed. Got: {first_token.upper()!r}",
        )

    if first_token == "pragma" and not re.match(
        r"(?is)^\s*pragma\s+table_info\s*\(\s*[a-zA-Z_][a-zA-Z0-9_]*\s*\)\s*;?\s*$", cleaned
    ):
        return ValidationResult(ok=False, error="Only PRAGMA table_info(...) is allowed")

    sanitized = _strip_string_literals(cleaned)

    if re.search(r";(?!\s*$)", sanitized):
        return ValidationResult(ok=False, error="Multiple statements are not allowed")

    tokens = re.findall(r"\b\w+\b", sanitized.lower())
    for token in tokens:
        if token in BLOCKED_KEYWORDS:
            return ValidationResult(ok=False, error=f"Blocked keyword: {token.upper()}")

    return ValidationResult(ok=True, error=None)


def _strip_comments(sql: str) -> str:
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    return sql


def _strip_string_literals(sql: str) -> str:
    sql = re.sub(r"'(?:[^'\\]|\\.)*'", " ", sql)
    sql = re.sub(r'"(?:[^"\\]|\\.)*"', " ", sql)
    return sql
