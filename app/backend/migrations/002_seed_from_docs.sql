INSERT INTO doc_sources (url, title, retrieved_at) VALUES
  ('https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size',
   'Configure compute resources for a Databricks app', DATE '2026-12-09'),
  ('https://docs.databricks.com/aws/en/dev-tools/databricks-apps/observability',
   'Configure telemetry for Databricks Apps', DATE '2026-12-09'),
  ('https://docs.databricks.com/aws/en/dev-tools/bundles/resources',
   'Declarative Automation Bundles resources', DATE '2026-12-09')
ON CONFLICT (url) DO UPDATE SET title = EXCLUDED.title, retrieved_at = EXCLUDED.retrieved_at;

INSERT INTO app_compute_sizes
  (size_key, display_name, vcpu_max, memory_gb, dbu_per_hour, is_default,
   regional_availability_note, when_to_use, sort_order, source_url) VALUES
  ('MEDIUM', 'Medium', 2, 6, 0.5, TRUE, NULL,
   'Standard apps with moderate resource needs, such as dashboards, simple data visualizations, and forms. Most apps work well with this size.',
   1, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('LARGE', 'Large', 4, 12, 1, FALSE, NULL,
   'Apps that process large datasets in memory, handle high concurrency, or perform more intensive computations.',
   2, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('XLARGE', 'XLarge', 12, 48, 3, FALSE, 'The XLarge size is available only in some regions.',
   'Memory-intensive or highly concurrent apps that exceed the Large size''s capacity.',
   3, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size')
ON CONFLICT (size_key) DO UPDATE SET
  display_name = EXCLUDED.display_name, vcpu_max = EXCLUDED.vcpu_max, memory_gb = EXCLUDED.memory_gb,
  dbu_per_hour = EXCLUDED.dbu_per_hour, is_default = EXCLUDED.is_default,
  regional_availability_note = EXCLUDED.regional_availability_note, when_to_use = EXCLUDED.when_to_use,
  sort_order = EXCLUDED.sort_order, source_url = EXCLUDED.source_url;

INSERT INTO size_change_methods (method, instructions, sort_order, source_url) VALUES
  ('UI: create app',
   'Databricks Apps > + Create app > in the Configure step, select an Instance size.',
   1, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('UI: edit app',
   'Open the app > Settings > under Compute, select a different Instance size > Save. The app keeps running on the previous size until the update finishes.',
   2, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('CLI: create',
   'databricks apps create my-app --compute-size LARGE   (supported values: MEDIUM, LARGE, XLARGE)',
   3, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('CLI: change existing',
   'databricks apps create-update my-app --json ''{"update_mask": "compute_size", "app": {"compute_size": "LARGE"}}''',
   4, 'https://docs.databricks.com/aws/en/dev-tools/databricks-apps/compute-size'),
  ('Bundle',
   'Set compute_size: MEDIUM | LARGE | XLARGE on the resources.apps.<key> entry in databricks.yml, then databricks bundle deploy.',
   5, 'https://docs.databricks.com/aws/en/dev-tools/bundles/resources')
ON CONFLICT (method) DO UPDATE SET
  instructions = EXCLUDED.instructions, sort_order = EXCLUDED.sort_order, source_url = EXCLUDED.source_url;
