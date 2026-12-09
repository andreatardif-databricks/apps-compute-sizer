from backend.server import create_app


class FakeRepo:
    def __init__(self, fail=False):
        self.fail = fail

    def list_sizes(self):
        if self.fail:
            raise RuntimeError("db down")
        return [{"size_key": "MEDIUM"}]

    def list_sources(self):
        return [{"url": "https://docs.databricks.com/a"}]

    def list_change_methods(self):
        return [{"method": "CLI: create"}]


def _client(tmp_path, repo):
    (tmp_path / "index.html").write_text("<html>spa</html>")
    return create_app(repo, static_dir=tmp_path).test_client()


def test_health(tmp_path):
    assert _client(tmp_path, FakeRepo()).get("/api/health").get_json() == {"status": "ok"}


def test_sizes_sources_methods(tmp_path):
    c = _client(tmp_path, FakeRepo())
    assert c.get("/api/sizes").get_json() == {"sizes": [{"size_key": "MEDIUM"}]}
    assert c.get("/api/sources").get_json()["sources"][0]["url"].startswith("https://docs.databricks.com/")
    assert c.get("/api/change-methods").get_json()["methods"][0]["method"] == "CLI: create"


def test_db_error_returns_503_json(tmp_path):
    r = _client(tmp_path, FakeRepo(fail=True)).get("/api/sizes")
    assert r.status_code == 503
    assert "error" in r.get_json()


def test_spa_fallback_serves_index(tmp_path):
    c = _client(tmp_path, FakeRepo())
    assert b"spa" in c.get("/").data
    assert b"spa" in c.get("/some/client/route").data


def test_unknown_api_path_is_404_not_spa(tmp_path):
    assert _client(tmp_path, FakeRepo()).get("/api/nope").status_code == 404
