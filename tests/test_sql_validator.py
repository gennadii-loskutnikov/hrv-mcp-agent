import pytest
from sql_validator import validate


@pytest.mark.parametrize("sql", [
    "SELECT * FROM participants",
    "SELECT COUNT(*) FROM hrv_measurements WHERE rmssd IS NOT NULL",
    "select user_code from participants",
    "WITH cte AS (SELECT 1) SELECT * FROM cte",
    "PRAGMA table_info(participants)",
    "  SELECT id FROM t  ",
    "SELECT 'DROP TABLE x' AS msg FROM t",
    "SELECT * FROM t -- DROP TABLE x",
])
def test_allowed(sql):
    assert validate(sql).ok


@pytest.mark.parametrize("sql, expected_fragment", [
    ("INSERT INTO t VALUES (1)", "INSERT"),
    ("UPDATE t SET x=1", "UPDATE"),
    ("DELETE FROM t", "DELETE"),
    ("DROP TABLE t", "DROP"),
    ("ALTER TABLE t ADD COLUMN x INT", "ALTER"),
    ("CREATE TABLE t (id INT)", "CREATE"),
    ("REPLACE INTO t VALUES (1)", "REPLACE"),
    ("VACUUM", "VACUUM"),
    ("ATTACH DATABASE 'x' AS y", "ATTACH"),
    ("DETACH DATABASE y", "DETACH"),
    ("TRUNCATE TABLE t", "TRUNCATE"),
])
def test_blocked_keywords(sql, expected_fragment):
    result = validate(sql)
    assert not result.ok
    assert expected_fragment in result.error


def test_blocked_keyword_case_insensitive():
    result = validate("drop table participants")
    assert not result.ok
    assert "DROP" in result.error


def test_multiple_statements_blocked():
    result = validate("SELECT 1; DROP TABLE t")
    assert not result.ok
    assert "Multiple statements" in result.error


def test_trailing_semicolon_allowed():
    result = validate("SELECT 1;")
    assert result.ok


def test_empty_query_blocked():
    result = validate("")
    assert not result.ok
    assert "Empty" in result.error


def test_unknown_first_keyword_blocked():
    result = validate("SHOW TABLES")
    assert not result.ok
    assert "SHOW" in result.error


def test_blocked_keyword_in_comment_allowed():
    result = validate("SELECT * FROM t -- DELETE this later")
    assert result.ok


def test_blocked_keyword_inside_string_allowed():
    result = validate("SELECT 'drop table' AS note FROM t")
    assert result.ok


@pytest.mark.parametrize("sql", [
    "PRAGMA writable_schema = 1",
    "PRAGMA database_list",
    "PRAGMA journal_mode = WAL",
    "PRAGMA integrity_check",
    "PRAGMA table_info(participants; DROP TABLE x)",
    "PRAGMA table_info('')",
    "PRAGMA table_info(1bad)",
])
def test_only_table_info_pragma_allowed(sql):
    result = validate(sql)
    assert not result.ok
    assert "PRAGMA table_info" in result.error


@pytest.mark.parametrize("sql", [
    "PRAGMA table_info(participants)",
    "PRAGMA table_info(hrv_measurements)",
    "pragma table_info(t);",
])
def test_table_info_pragma_allowed(sql):
    assert validate(sql).ok
