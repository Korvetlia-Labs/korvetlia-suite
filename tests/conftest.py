import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture()
def db(tmp_path):
    from app.infrastructure.database import Database
    database = Database(tmp_path / "test.db")
    yield database
    database.close()


@pytest.fixture()
def service(db):
    from app.application.services import KorvetliaService
    return KorvetliaService(db)
