"""Arranque do aplicativo: localiza/cria o banco, aplica catalogos e devolve servicos."""

import os
import sys
from pathlib import Path

from app.application.services import KorvetliaService
from app.infrastructure.catalogs import seed_catalogs
from app.infrastructure.database import Database


def _writable(candidate: Path) -> bool:
    try:
        candidate.mkdir(parents=True, exist_ok=True)
        probe = candidate / ".korvetlia-write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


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
    app_dir = base / "korvetlia-suite"
    if _writable(app_dir):
        return app_dir / "korvetlia.db"
    # Mobile/sandboxes podem restringir HOME: cai para o diretorio de dados
    # do Kivy quando disponivel, depois para um diretorio temporario estavel.
    try:
        from kivy.utils import platform

        if platform in ("android", "ios"):
            alt = Path.home() / ".korvetlia-suite"
            if _writable(alt):
                return alt / "korvetlia.db"
    except Exception:
        pass
    import tempfile

    return Path(tempfile.gettempdir()) / "korvetlia-suite" / "korvetlia.db"


def open_application(db_path: str | Path | None = None):
    path = Path(db_path) if db_path else default_db_path()
    db = Database(path)
    seed_catalogs(db)
    return db, KorvetliaService(db)
