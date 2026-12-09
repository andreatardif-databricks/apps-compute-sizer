CREATE TABLE IF NOT EXISTS doc_sources (
  url          TEXT PRIMARY KEY,
  title        TEXT NOT NULL,
  retrieved_at DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS app_compute_sizes (
  size_key                   TEXT PRIMARY KEY,
  display_name               TEXT NOT NULL,
  vcpu_max                   NUMERIC,
  memory_gb                  NUMERIC,
  dbu_per_hour               NUMERIC,
  is_default                 BOOLEAN NOT NULL DEFAULT FALSE,
  regional_availability_note TEXT,
  when_to_use                TEXT,
  sort_order                 INT NOT NULL,
  source_url                 TEXT NOT NULL REFERENCES doc_sources(url)
);

CREATE TABLE IF NOT EXISTS size_change_methods (
  method       TEXT PRIMARY KEY,
  instructions TEXT NOT NULL,
  sort_order   INT NOT NULL,
  source_url   TEXT NOT NULL REFERENCES doc_sources(url)
);
