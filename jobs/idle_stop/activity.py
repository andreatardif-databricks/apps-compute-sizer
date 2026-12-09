from datetime import datetime

# Real user traffic only (see README: Idle detection):
#  - app.auth usage events (user logins / direct API requests), per
#    https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability#query-system-events
#  - authenticated HTTP access-log rows (user field "<user-id>@<workspace-id>"), per
#    https://docs.databricks.com/aws/en/dev-tools/databricks-apps/monitor#apps-http-access-logs
# APP (stdout incl. health-check noise), BUILD, and SYSTEM rows never count.
_SQL = """
SELECT max(time) AS last_activity
FROM IDENTIFIER(:logs_table)
WHERE resource.attributes:["app.name"]::string = :app_name
  AND time >= :since
  AND (
    attributes:["event.name"]::string = 'app.auth'
    OR (attributes:["app.log_source"]::string = 'HTTP'
        AND cast(body AS string) RLIKE '^\\\\S+ \\\\S+ [0-9]+@[0-9]+ ')
  )
"""


def activity_query(logs_table: str, app_name: str, since: datetime) -> tuple[str, dict]:
    return _SQL, {"logs_table": logs_table, "app_name": app_name, "since": since}
