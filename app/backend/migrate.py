"""Idempotent, ordered SQL migrations for the app's Lakebase database."""
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).parent / "migrations"
LOCK_ID = 74746496  # arbitrary constant; serializes concurrent app instances
# Postgres 15+ denies CREATE on "public" to non-owners; the app SP has CREATE on the database
# (CAN_CONNECT_AND_CREATE), so it owns this schema. Connections set search_path to it (db.py).
APP_SCHEMA = "compute_sizer"


def apply_migrations(conn, migrations_dir: Path = MIGRATIONS_DIR) -> list[str]:
    applied_now: list[str] = []
    failed = False
    with conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_lock(%s)", (LOCK_ID,))
        try:
            cur.execute(f"CREATE SCHEMA IF NOT EXISTS {APP_SCHEMA}")
            cur.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations ("
                "version TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
            )
            cur.execute("SELECT version FROM schema_migrations")
            done = {row[0] for row in cur.fetchall()}
            for path in sorted(migrations_dir.glob("*.sql")):
                if path.stem in done:
                    continue
                cur.execute(path.read_text())
                cur.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (path.stem,))
                applied_now.append(path.stem)
            conn.commit()
        except BaseException:
            failed = True
            conn.rollback()  # clear the aborted transaction before unlocking
            raise
        finally:
            try:
                cur.execute("SELECT pg_advisory_unlock(%s)", (LOCK_ID,))
            except Exception:
                if not failed:  # never let an unlock error mask the original failure
                    raise
    return applied_now
