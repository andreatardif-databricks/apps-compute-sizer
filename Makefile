# Required: make deploy PROFILE=<cli-profile> CATALOG=<catalog> WAREHOUSE=<sql-warehouse-id>
PROFILE ?= DEFAULT
WAREHOUSE ?=
CATALOG ?=
SCHEMA ?= apps_compute_sizer
APP ?= apps-compute-sizer

.PHONY: test build deploy check-vars
test:
	uv run pytest -q
	cd frontend && apx bun run test
build:
	cd frontend && apx bun install && apx bun run build
BUNDLE = databricks bundle -t dev -p $(PROFILE) --var catalog=$(CATALOG)

check-vars:
	@test -n "$(CATALOG)" || (echo "Set CATALOG=<catalog>" && exit 1)
	@test -n "$(WAREHOUSE)" || (echo "Set WAREHOUSE=<sql-warehouse-id>" && exit 1)

deploy: check-vars build
	$(BUNDLE) validate
	$(BUNDLE) deploy
	uv run python scripts/grant_telemetry.py $(PROFILE) $(APP) $(CATALOG) $(SCHEMA) $(WAREHOUSE)
	$(BUNDLE) run compute_sizer
