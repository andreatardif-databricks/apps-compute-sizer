"""Serverless job entrypoint: stop the app after N idle minutes, using otel_logs only."""
import argparse
import os
import sys
import time
from datetime import datetime, timedelta, timezone

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
except NameError:  # __file__ undefined in some runners; cwd is the script dir
    sys.path.insert(0, os.getcwd())

from activity import activity_query  # noqa: E402
from idle_logic import to_utc  # noqa: E402
from runner import run_idle_loop  # noqa: E402


def main(argv=None) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--app-name", required=True)
    p.add_argument("--logs-table", required=True)
    p.add_argument("--idle-minutes", type=int, default=10)
    p.add_argument("--poll-seconds", type=int, default=60)
    args = p.parse_args(argv)

    from databricks.sdk import WorkspaceClient
    from pyspark.sql import SparkSession

    w = WorkspaceClient()
    spark = SparkSession.builder.getOrCreate()
    spark.conf.set("spark.sql.session.timeZone", "UTC")  # Review Focus #4
    since = datetime.now(timezone.utc) - timedelta(days=1)

    def get_state() -> str:
        app = w.apps.get(args.app_name)
        state = app.compute_status.state if app.compute_status else None
        return state.value if state else "UNKNOWN"

    def get_last_activity():
        sql, params = activity_query(args.logs_table, args.app_name, since)
        row = spark.sql(sql, args=params).first()
        return to_utc(row["last_activity"]) if row else None

    def stop_app() -> None:
        print(f"[idle-stop] stopping app {args.app_name}")
        w.apps.stop(args.app_name)

    run_idle_loop(get_state=get_state, get_last_activity=get_last_activity, stop_app=stop_app,
                  now=lambda: datetime.now(timezone.utc), sleep=time.sleep,
                  idle_minutes=args.idle_minutes, poll_seconds=args.poll_seconds)


if __name__ == "__main__":
    main()
