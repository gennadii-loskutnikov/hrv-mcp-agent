import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

from config import DB_PATH
from sql_validator import validate

DEFAULT_LOG_PATH = Path(__file__).resolve().parent / "query_log.jsonl"


def run_query(
    sql: str,
    question: str = "",
    db_path: Path | None = None,
    log_path: Path | None = None,
) -> dict:
    db_path = db_path or DB_PATH
    log_path = log_path or DEFAULT_LOG_PATH

    result = validate(sql)
    if not result.ok:
        _log(log_path, question, sql, "blocked", result.error, 0, 0)
        return {"status": "blocked", "error": result.error, "rows": [], "row_count": 0, "execution_time_ms": 0}

    start = time.monotonic()
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(sql)
        rows = [dict(row) for row in cursor.fetchall()]
        elapsed_ms = round((time.monotonic() - start) * 1000)
        _log(log_path, question, sql, "ok", None, len(rows), elapsed_ms)
        return {"status": "ok", "error": None, "rows": rows, "row_count": len(rows), "execution_time_ms": elapsed_ms}
    except sqlite3.Error as e:
        elapsed_ms = round((time.monotonic() - start) * 1000)
        _log(log_path, question, sql, "error", str(e), 0, elapsed_ms)
        return {"status": "error", "error": str(e), "rows": [], "row_count": 0, "execution_time_ms": elapsed_ms}
    finally:
        if conn:
            conn.close()


def _log(
    log_path: Path,
    question: str,
    sql: str,
    status: str,
    error: str | None,
    row_count: int,
    execution_time_ms: int,
) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "sql": sql,
        "status": status,
        "error": error,
        "row_count": row_count,
        "execution_time_ms": execution_time_ms,
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
