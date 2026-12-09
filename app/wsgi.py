import logging
from pathlib import Path

from backend.db import LakebaseConnector
from backend.migrate import apply_migrations
from backend.repo import Repo
from backend.server import create_app

logging.basicConfig(level=logging.INFO)
_connector = LakebaseConnector.from_env()
with _connector.connect() as _conn:
    logging.info("Applied migrations: %s", apply_migrations(_conn))

app = create_app(Repo(_connector.query), static_dir=Path(__file__).parent / "static")
