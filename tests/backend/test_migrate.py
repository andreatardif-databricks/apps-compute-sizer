from pathlib import Path

import pytest

from backend.migrate import LOCK_ID, apply_migrations


class FakeCursor:
    def __init__(self, applied):
        self.applied = applied
        self.executed = []
        self._last = None
        # substring of SQL -> error message; matching execute() raises RuntimeError(msg)
        self.fail_on: dict[str, str] = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql.strip(), params))
        self._last = sql
        for needle, msg in self.fail_on.items():
            if needle in sql:
                raise RuntimeError(msg)

    def fetchall(self):
        if "SELECT version FROM schema_migrations" in self._last:
            return [(v,) for v in self.applied]
        return []


class FakeConn:
    def __init__(self, applied=()):
        self.cur = FakeCursor(list(applied))
        self.commits = 0
        self.rollbacks = 0

    def cursor(self):
        return self.cur

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def _write(tmp_path: Path, name: str, sql: str) -> None:
    (tmp_path / name).write_text(sql)


def test_applies_pending_migrations_in_order(tmp_path):
    _write(tmp_path, "002_b.sql", "SELECT 2;")
    _write(tmp_path, "001_a.sql", "SELECT 1;")
    conn = FakeConn()
    assert apply_migrations(conn, tmp_path) == ["001_a", "002_b"]
    bodies = [s for s, _ in conn.cur.executed]
    assert bodies.index("SELECT 1;") < bodies.index("SELECT 2;")
    assert conn.commits == 1


def test_skips_already_applied(tmp_path):
    _write(tmp_path, "001_a.sql", "SELECT 1;")
    _write(tmp_path, "002_b.sql", "SELECT 2;")
    conn = FakeConn(applied=["001_a"])
    assert apply_migrations(conn, tmp_path) == ["002_b"]
    assert "SELECT 1;" not in [s for s, _ in conn.cur.executed]


def test_takes_and_releases_advisory_lock(tmp_path):
    _write(tmp_path, "001_a.sql", "SELECT 1;")
    conn = FakeConn()
    apply_migrations(conn, tmp_path)
    executed = conn.cur.executed
    assert executed[0] == ("SELECT pg_advisory_lock(%s)", (LOCK_ID,))
    assert executed[-1] == ("SELECT pg_advisory_unlock(%s)", (LOCK_ID,))


def test_failed_migration_rolls_back_reraises_original_and_releases_lock(tmp_path):
    _write(tmp_path, "001_a.sql", "BOOM;")
    conn = FakeConn()
    conn.cur.fail_on = {"BOOM": "boom"}
    with pytest.raises(RuntimeError, match="^boom$"):
        apply_migrations(conn, tmp_path)
    assert conn.rollbacks == 1
    assert conn.commits == 0
    assert conn.cur.executed[-1] == ("SELECT pg_advisory_unlock(%s)", (LOCK_ID,))


def test_unlock_failure_on_failed_migration_does_not_mask_original_error(tmp_path):
    _write(tmp_path, "001_a.sql", "BOOM;")
    conn = FakeConn()
    conn.cur.fail_on = {"BOOM": "boom", "pg_advisory_unlock": "unlock down"}
    with pytest.raises(RuntimeError, match="^boom$"):
        apply_migrations(conn, tmp_path)
    assert conn.rollbacks == 1


def test_creates_app_schema_before_migration_table(tmp_path):
    _write(tmp_path, "001_a.sql", "SELECT 1;")
    conn = FakeConn()
    apply_migrations(conn, tmp_path)
    bodies = [s for s, _ in conn.cur.executed]
    assert bodies[1] == "CREATE SCHEMA IF NOT EXISTS compute_sizer"
    assert bodies.index("CREATE SCHEMA IF NOT EXISTS compute_sizer") < next(
        i for i, b in enumerate(bodies) if "schema_migrations" in b)
