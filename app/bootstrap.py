"""Arranque do aplicativo: localiza/cria o banco, aplica catalogos e devolve servicos."""

import os
import sys
from pathlib import Path

from app.application.services import KorvetliaService
from app.infrastructure.catalogs import seed_catalogs
from app.infrastructure.database import Database


def default_db_path() -> Path:
    env = os.environ.get("KORVETLIA_DB", "")
    if env:
        return Path(env)
    if sys.platform.startswith("linux"):
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:  # windows
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return base / "korvetlia-suite" / "korvetlia.db"


def open_application(db_path: str | Path | None = None):
    path = Path(db_path) if db_path else default_db_path()
    db = Database(path)
    seed_catalogs(db)
    return db, KorvetliaService(db)
