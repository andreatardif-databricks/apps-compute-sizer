# Databricks Apps Compute Sizer

A Databricks App that compares the compute sizes available for Databricks Apps (Medium, Large and XLarge). It comes with a job that **automatically stops the app after 5 minutes without user activity**. Everything deploys with one Databricks Asset Bundle.

- **Frontend:** React + TypeScript (Vite)
- **Backend:** Flask (gunicorn)
- **Data:** Lakebase (managed Postgres). Every value shown comes from Databricks documentation and is seeded into Lakebase with its source URL.
- **Idle auto-stop:** a serverless job reads the app's own telemetry (`otel_logs`) and stops the app when nobody is using it.

---

## What the app shows

- **Compare sizes:** CPU, memory, DBU/hour and recommended use for each size, with the default (Medium) highlighted. It also notes that XLarge is only available in some regions.
- **Estimate DBUs:** pick a size, hours per day and days per month to estimate monthly DBUs. The result is in DBUs, not dollars.
- **How to change an app's size:** through the UI, the CLI (`--compute-size`, `apps create-update`) or a bundle (`compute_size`).
- **Sources:** the Databricks docs pages behind every value, with the date retrieved.

Source: [Configure compute resources for a Databricks app](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size)

| Size | CPU | Memory | Cost |
|---|---|---|---|
| Medium (default) | Up to 2 vCPUs | 6 GB | 0.5 DBU/hour |
| Large | Up to 4 vCPUs | 12 GB | 1 DBU/hour |
| XLarge (some regions) | Up to 12 vCPUs | 48 GB | 3 DBU/hour |

---

## Architecture

```
Browser ──► Databricks App (Flask + React, MEDIUM)
               │  reads/writes ─► Lakebase (Postgres): app_compute_sizes, doc_sources, size_change_methods
               │
               └─ app telemetry ─► Unity Catalog: <catalog>.apps_compute_sizer.otel_logs
                                         │
            Idle-stop job (serverless, every 5 min) ◄──┘ reads user activity
                    │
                    └─► if no user activity for 5 min: apps.stop(<app>)
```

| Path | What it is |
|---|---|
| `databricks.yml`, `resources/*.yml` | Bundle: Lakebase project, telemetry schema, app, idle-stop job |
| `app/` | App source: `app.yaml`, `wsgi.py`, `backend/` (Flask API, Lakebase connection, SQL migrations) |
| `frontend/` | React UI; builds into `app/static/` |
| `jobs/idle_stop/` | Idle-stop job: activity query, decision logic, runner |
| `scripts/grant_telemetry.py` | Grants the app's service principal access to the telemetry schema |
| `tests/` | Python unit tests (backend + job) |

---

## Prerequisites

- A Databricks workspace (AWS) where **Databricks Apps**, **Lakebase Autoscaling**, **app telemetry** and **serverless jobs** are available.
- [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install) (tested with v1.20.0), authenticated with a profile: `databricks auth login -p <profile>`.
- [uv](https://docs.astral.sh/uv/) (Python) and [bun](https://bun.sh/) (frontend).
- A Unity Catalog **catalog** where you can create a schema and grant privileges.
- A **SQL warehouse** ID. The grant script uses it to run the GRANT statements.

---

## Deploy

The first deploy is done in two steps, because the app's database resource needs the Lakebase project to exist first.

**1. Create the Lakebase project and telemetry schema.** Temporarily move `resources/app.yml` and `resources/idle_job.yml` out of `resources/`, then run:

```bash
databricks bundle deploy -t dev -p <profile> --var catalog=<catalog>
```

**2. Restore both files and deploy everything.**

```bash
make deploy PROFILE=<profile> CATALOG=<catalog> WAREHOUSE=<sql-warehouse-id>
```

`make deploy` does the following:
1. Builds the React UI into `app/static/`.
2. Validates and deploys the bundle.
3. Grants the app's service principal `USE CATALOG`, and `USE SCHEMA, CREATE TABLE, SELECT, MODIFY` on the telemetry schema. App telemetry needs these to write `otel_logs` ([docs](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability)).
4. Deploys the app code and starts the app.

On startup the app creates its own Postgres schema (`compute_sizer`) and seeds it. The app logs show `Applied migrations: ['001_schema', '002_seed_from_docs']`.

Every later deploy is just `make deploy ...`.

### Configuration (bundle variables)

| Variable | Default | Purpose |
|---|---|---|
| `catalog` | *(required)* | Catalog for the telemetry schema |
| `telemetry_schema` | `apps_compute_sizer` | Schema for `otel_logs`, `otel_metrics`, `otel_spans` |
| `app_name` | `apps-compute-sizer` | App name |
| `lakebase_project` | `apps-compute-sizer` | Lakebase project ID |
| `idle_minutes` | `5` | Minutes without user activity before the app is stopped |

If you change `lakebase_project`, also update `LAKEBASE_BRANCH` in `app/app.yaml`.

---

## Idle detection

The job `apps-compute-sizer-idle-stop` runs **every 5 minutes**. Only one run happens at a time.

1. If the app isn't `ACTIVE`, the run exits immediately.
2. Otherwise, once a minute, it finds the most recent **user activity** in `otel_logs`:
   - `app.auth` events (user logins), and
   - authenticated HTTP access-log rows (`<client-ip> <ident> <user-id>@<workspace-id> ...`).

   This is the same app-access data that [App Analytics](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/app-analytics) uses for viewers. The app's own output, deploy and lifecycle logs, health checks and unauthenticated requests don't count.
3. When there has been no activity for `idle_minutes`, measured from the later of the last activity and the run's start, it calls `apps.stop()`.

Telemetry reaches `otel_logs` within about 5–10 seconds, so the lag is small compared with the 5-minute window.

**Restarting:** the job only stops the app. Start it again from the Apps UI or with `databricks apps start apps-compute-sizer`.

### Behavior to be aware of

- **Stop timing:** because a run waits a full window from its own start, the app stops 5–10 minutes after the last activity.
- **Open but idle tabs:** the page only calls the server when it loads, or when the tab regains focus after 5+ minutes. An open, untouched tab doesn't keep the app running.
- **Using the page without requests:** working in the estimator without reloading sends no requests, so the app can stop while someone is on the page. After that, reloading shows the "app not available" page until the app is started again.
- **Cost:** app telemetry ingestion is billed as Lakeflow Connect usage ([pricing](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability#pricing)). The job's runs are short serverless runs.

---

## Local development

```bash
uv sync                          # Python deps (creates .venv)
uv run pytest -q                 # backend + job tests
cd frontend && bun install
bun run test                     # estimator unit tests
bun run build                    # outputs to ../app/static
bun run dev                      # UI dev server; proxies /api to localhost:8000
```

The Flask backend needs the Lakebase environment variables that Databricks Apps injects (`PGHOST`, `PGUSER`, and so on). Run it in the deployed app, or set them yourself for local testing.

---

## Documentation used

- [Configure compute resources for a Databricks app](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size)
- [Configure telemetry for Databricks Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability)
- [What is App Analytics?](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/app-analytics)
- [Logging and monitoring for Databricks Apps (HTTP access logs)](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/monitor)
- [Lakebase database resources for Databricks Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/lakebase)
- [Databricks Asset Bundles resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
