import logging
from pathlib import Path

from flask import Flask, abort, jsonify, send_from_directory

log = logging.getLogger(__name__)


def create_app(repo, static_dir: Path) -> Flask:
    app = Flask(__name__, static_folder=None)

    def _serve(key: str, fn):
        try:
            return jsonify({key: fn()})
        except Exception as exc:  # surfaced to the UI error boundary
            log.exception("API failure for %s", key)
            return jsonify({"error": f"Failed to load {key}: {exc.__class__.__name__}"}), 503

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/sizes")
    def sizes():
        return _serve("sizes", repo.list_sizes)

    @app.get("/api/sources")
    def sources():
        return _serve("sources", repo.list_sources)

    @app.get("/api/change-methods")
    def change_methods():
        return _serve("methods", repo.list_change_methods)

    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def spa(path: str):
        if path.startswith("api/"):
            abort(404)
        if path and (static_dir / path).is_file():
            return send_from_directory(static_dir, path)
        return send_from_directory(static_dir, "index.html")

    return app
