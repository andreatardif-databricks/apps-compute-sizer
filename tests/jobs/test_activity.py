from datetime import datetime, timezone

from activity import activity_query

SINCE = datetime(2026, 12, 8, 18, 0, tzinfo=timezone.utc)


def test_activity_query_is_parameterized():
    sql, params = activity_query("cat.sch.otel_logs", "apps-compute-sizer", SINCE)
    assert "IDENTIFIER(:logs_table)" in sql
    assert params == {"logs_table": "cat.sch.otel_logs", "app_name": "apps-compute-sizer", "since": SINCE}
    assert "apps-compute-sizer" not in sql  # no string interpolation of inputs


def test_activity_query_counts_only_user_traffic():
    sql, _ = activity_query("t", "a", SINCE)
    # app.auth rows have service_name NULL; app.name in resource attributes is set on every row
    assert 'resource.attributes:["app.name"]::string = :app_name' in sql
    assert "service_name" not in sql
    assert "attributes:[\"event.name\"]::string = 'app.auth'" in sql
    for noise in ("'APP'", "'BUILD'", "'SYSTEM'"):
        assert noise not in sql  # stdout, deploy and lifecycle rows never count


def test_activity_query_requires_authenticated_http_clause():
    # app.auth fires once per login session, so per-request HTTP rows are required (see README: Idle detection)
    sql, _ = activity_query("t", "a", SINCE)
    assert "attributes:[\"app.log_source\"]::string = 'HTTP'" in sql
    assert "RLIKE '^\\\\S+ \\\\S+ [0-9]+@[0-9]+ '" in sql


def test_http_regex_matches_only_authenticated_bodies():
    import re

    pattern = re.search(r"RLIKE '(.+?)'", activity_query("t", "a", SINCE)[0]).group(1).replace("\\\\", "\\")
    authed = '203.0.113.10 - 1234567890123456@9876543210987654 [09/Dec/2026:18:21:29 +0000] "GET / HTTP/1.1" 200 12'
    unauth = '203.0.113.10 - - [09/Dec/2026:18:21:08 +0000] "GET / HTTP/1.1" 302 487 "-"'
    loopback = '127.0.0.1 - - [09/Dec/2026 18:21:29] "GET / HTTP/1.1" 200 -'
    assert re.search(pattern, authed)
    assert not re.search(pattern, unauth)
    assert not re.search(pattern, loopback)
