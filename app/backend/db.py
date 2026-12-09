"""Lakebase Autoscaling connection for Databricks Apps.

Env vars PGHOST/PGPORT/PGDATABASE/PGUSER/PGSSLMODE are injected by the app's `postgres`
resource (https://docs.databricks.com/aws/en/dev-tools/databricks-apps/lakebase#lakebase-variables).
The password is a short-lived OAuth credential from w.postgres.generate_database_credential().
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Callable

import psycopg
from psycopg.rows import dict_row

from backend.migrate import APP_SCHEMA


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _to_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if hasattr(value, "ToDatetime"):
        return value.ToDatetime().replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


class CredentialProvider:
    def __init__(self, fetch: Callable[[], tuple[str, datetime]],
                 clock: Callable[[], datetime] = _utcnow,
                 margin: timedelta = timedelta(minutes=5)):
        self._fetch, self._clock, self._margin = fetch, clock, margin
        self._token: str | None = None
        self._expires: datetime | None = None

    def password(self) -> str:
        if self._token is None or self._clock() >= self._expires - self._margin:
            self._token, self._expires = self._fetch()
        return self._token


def resolve_endpoint(w, branch: str) -> str:
    from databricks.sdk.service.postgres import EndpointType

    for ep in w.postgres.list_endpoints(parent=branch):
        ep_type = (ep.spec and ep.spec.endpoint_type) or (ep.status and ep.status.endpoint_type)
        if ep_type == EndpointType.ENDPOINT_TYPE_READ_WRITE:
            return ep.name
    raise RuntimeError(f"No READ_WRITE endpoint found under {branch}")


class LakebaseConnector:
    def __init__(self, creds: CredentialProvider, conninfo: dict):
        self.creds, self.conninfo = creds, conninfo

    @classmethod
    def from_env(cls) -> "LakebaseConnector":
        from databricks.sdk import WorkspaceClient

        w = WorkspaceClient()
        endpoint = resolve_endpoint(w, os.environ["LAKEBASE_BRANCH"])

        def fetch() -> tuple[str, datetime]:
            cred = w.postgres.generate_database_credential(endpoint=endpoint)
            return cred.token, _to_datetime(cred.expire_time)

        conninfo = {
            "host": os.environ["PGHOST"],
            "port": int(os.environ.get("PGPORT", "5432")),
            "dbname": os.environ["PGDATABASE"],
            "user": os.environ["PGUSER"],
            "sslmode": os.environ.get("PGSSLMODE", "require"),
            "application_name": os.environ.get("PGAPPNAME", "apps-compute-sizer"),
            "options": f"-c search_path={APP_SCHEMA}",
        }
        return cls(CredentialProvider(fetch), conninfo)

    def connect(self):
        return psycopg.connect(**self.conninfo, password=self.creds.password())

    def query(self, sql: str, params=None) -> list[dict]:
        with self.connect() as conn, conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
