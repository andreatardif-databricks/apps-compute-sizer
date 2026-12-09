import re

from backend.migrate import MIGRATIONS_DIR

SEED = (MIGRATIONS_DIR / "002_seed_from_docs.sql").read_text()


def _section(table: str) -> str:
    start = SEED.index(f"INSERT INTO {table}")
    end = SEED.index("ON CONFLICT", start)
    return SEED[start:end]


def test_every_source_url_is_declared_in_doc_sources():
    declared = set(re.findall(r"'(https://[^']+)'", _section("doc_sources")))
    used = set(re.findall(r"'(https://[^']+)'", _section("app_compute_sizes")))
    used |= set(re.findall(r"'(https://[^']+)'", _section("size_change_methods")))
    assert used <= declared, used - declared


def test_three_documented_sizes_with_medium_default():
    sizes = _section("app_compute_sizes")
    assert re.search(r"\('MEDIUM', 'Medium', 2, 6, 0\.5, TRUE", sizes)
    assert re.search(r"\('LARGE', 'Large', 4, 12, 1, FALSE", sizes)
    assert re.search(r"\('XLARGE', 'XLarge', 12, 48, 3, FALSE", sizes)
    assert sizes.count("TRUE") == 1


def test_only_docs_databricks_com_sources():
    for url in re.findall(r"'(https?://[^']+)'", SEED):
        assert url.startswith("https://docs.databricks.com/"), url
