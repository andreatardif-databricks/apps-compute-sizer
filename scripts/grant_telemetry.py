"""Grant the app's service principal the UC privileges app telemetry needs.

Per https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability (prerequisites).
Usage: uv run python scripts/grant_telemetry.py PROFILE APP CATALOG SCHEMA WAREHOUSE_ID
"""
import sys

from databricks.sdk import WorkspaceClient

PROFILE, APP, CATALOG, SCHEMA, WAREHOUSE = sys.argv[1:6]
w = WorkspaceClient(profile=PROFILE)
sp = w.apps.get(APP).service_principal_client_id
for stmt in (
    f"GRANT USE CATALOG ON CATALOG `{CATALOG}` TO `{sp}`",
    f"GRANT USE SCHEMA, CREATE TABLE, SELECT, MODIFY ON SCHEMA `{CATALOG}`.`{SCHEMA}` TO `{sp}`",
):
    r = w.statement_execution.execute_statement(statement=stmt, warehouse_id=WAREHOUSE, wait_timeout="50s")
    print(stmt, "->", r.status.state.value)
    if r.status.state.value != "SUCCEEDED":
        sys.exit(f"grant failed: {r.status.error}")
