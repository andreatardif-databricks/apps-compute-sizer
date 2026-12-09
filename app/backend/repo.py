from datetime import date, datetime
from decimal import Decimal
from typing import Callable

SIZES_SQL = """SELECT size_key, display_name, vcpu_max, memory_gb, dbu_per_hour, is_default,
       regional_availability_note, when_to_use, sort_order, source_url
FROM app_compute_sizes ORDER BY sort_order"""
SOURCES_SQL = "SELECT url, title, retrieved_at FROM doc_sources ORDER BY title"
METHODS_SQL = "SELECT method, instructions, sort_order, source_url FROM size_change_methods ORDER BY sort_order"


def _jsonable(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


class Repo:
    def __init__(self, query: Callable[..., list[dict]]):
        self._query = query

    def _rows(self, sql: str) -> list[dict]:
        return [{k: _jsonable(v) for k, v in row.items()} for row in self._query(sql)]

    def list_sizes(self) -> list[dict]:
        return self._rows(SIZES_SQL)

    def list_sources(self) -> list[dict]:
        return self._rows(SOURCES_SQL)

    def list_change_methods(self) -> list[dict]:
        return self._rows(METHODS_SQL)
