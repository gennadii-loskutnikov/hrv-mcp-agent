import json
import sqlite3
from pathlib import Path

import pytest

from query_runner import run_query


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE users (id INTEGER, name TEXT)")
    conn.execute("INSERT INTO users VALUES (1, 'Alice')")
    conn.execute("INSERT INTO users VALUES (2, 'Bob')")
    conn.commit()
    conn.close()
    return path


@pytest.fixture
def log(tmp_path):
    return tmp_path / "test.jsonl"


def test_select_returns_rows(db, log):
    result = run_query("SELECT * FROM users", db_path=db, log_path=log)
    assert result["status"] == "ok"
    assert result["row_count"] == 2
    assert result["rows"][0]["name"] == "Alice"


def test_result_contains_execution_time(db, log):
    result = run_query("SELECT 1", db_path=db, log_path=log)
    assert "execution_time_ms" in result
    assert result["execution_time_ms"] >= 0


def test_blocked_query_returns_blocked_status(db, log):
    result = run_query("DROP TABLE users", db_path=db, log_path=log)
    assert result["status"] == "blocked"
    assert "DROP" in result["error"]
    assert result["rows"] == []


def test_invalid_sql_returns_error_status(db, log):
    result = run_query("SELECT * FROM nonexistent_table", db_path=db, log_path=log)
    assert result["status"] == "error"
    assert result["rows"] == []


def test_ok_query_is_logged(db, log):
    run_query("SELECT * FROM users", question="test question", db_path=db, log_path=log)
    entries = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(entries) == 1
    entry = entries[0]
    assert entry["status"] == "ok"
    assert entry["question"] == "test question"
    assert entry["row_count"] == 2
    assert entry["error"] is None


def test_blocked_query_is_logged(db, log):
    run_query("DELETE FROM users", db_path=db, log_path=log)
    entries = [json.loads(line) for line in log.read_text().splitlines()]
    assert entries[0]["status"] == "blocked"
    assert entries[0]["error"] is not None


def test_error_query_is_logged(db, log):
    run_query("SELECT * FROM no_such_table", db_path=db, log_path=log)
    entries = [json.loads(line) for line in log.read_text().splitlines()]
    assert entries[0]["status"] == "error"
    assert entries[0]["error"] is not None


def test_log_contains_timestamp(db, log):
    run_query("SELECT 1", db_path=db, log_path=log)
    entry = json.loads(log.read_text().splitlines()[0])
    assert "T" in entry["timestamp"]


@pytest.mark.parametrize("sql", [
    "SELECT 1",
    "DROP TABLE users",
    "SELECT * FROM no_such_table",
])
def test_response_shape_is_consistent(db, log, sql):
    result = run_query(sql, db_path=db, log_path=log)
    assert "status" in result
    assert "error" in result
    assert "rows" in result
    assert "row_count" in result
    assert "execution_time_ms" in result


def test_ok_response_error_is_none(db, log):
    result = run_query("SELECT 1", db_path=db, log_path=log)
    assert result["status"] == "ok"
    assert result["error"] is None


def test_database_not_modified_after_blocked(db, log):
    run_query("DROP TABLE users", db_path=db, log_path=log)
    result = run_query("SELECT COUNT(*) AS n FROM users", db_path=db, log_path=log)
    assert result["rows"][0]["n"] == 2
