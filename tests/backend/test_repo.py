from datetime import date
from decimal import Decimal

from backend.repo import Repo


def test_sizes_numeric_columns_become_floats_and_nulls_survive():
    rows = [{"size_key": "MEDIUM", "display_name": "Medium", "vcpu_max": Decimal("2"),
             "memory_gb": Decimal("6"), "dbu_per_hour": None, "is_default": True,
             "regional_availability_note": None, "when_to_use": "x", "sort_order": 1,
             "source_url": "https://docs.databricks.com/a"}]
    out = Repo(lambda sql, params=None: rows).list_sizes()
    assert out[0]["vcpu_max"] == 2.0 and isinstance(out[0]["vcpu_max"], float)
    assert out[0]["dbu_per_hour"] is None


def test_sources_dates_are_iso_strings():
    rows = [{"url": "https://docs.databricks.com/a", "title": "A", "retrieved_at": date(2026, 12, 9)}]
    assert Repo(lambda sql, params=None: rows).list_sources()[0]["retrieved_at"] == "2026-12-09"
