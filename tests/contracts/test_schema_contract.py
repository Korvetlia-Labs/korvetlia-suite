import json
from pathlib import Path

from app.domain import schema_def
from app.infrastructure.database import entity_columns

ROOT = Path(__file__).resolve().parent.parent.parent


def _load(name):
    return json.loads((ROOT / "schema" / name).read_text(encoding="utf-8"))


def test_schema_files_consistent_with_code():
    schema = _load("schema.json")
    assert set(schema["entities"]) == set(schema_def.ENTITIES)
    assert len(schema["entities"]) == 78
    for name, spec in schema["entities"].items():
        code_cols = [c["name"] for c in entity_columns(name)]
        assert [f["name"] for f in spec["fields"]] == code_cols, name


def test_dictionary_and_relationships():
    d = _load("data_dictionary.json")
    r = _load("relationships.json")
    assert len(d["fields"]) > 1000
    assert len(r["relationships"]) >= 100


def test_enums_match_code():
    e = _load("enums.json")
    assert e["enums"] == schema_def.ENUMS


def test_migration_sql_covers_all_entities():
    sql = (ROOT / "schema" / "migrations" / "0001_initial.sql").read_text(encoding="utf-8")
    for name in schema_def.ENTITIES:
        assert f'CREATE TABLE IF NOT EXISTS "{name}"' in sql


def test_every_entity_has_std_fields():
    for name, spec in schema_def.ENTITIES.items():
        names = [f["name"] for f in spec["fields"]]
        assert {"created_at", "updated_at", "arquivado"} <= set(names)
        cols = [c["name"] for c in entity_columns(name)]
        assert cols[0] == "id" and cols[1] == "codigo"


def test_money_columns_are_cents_integers():
    for name, spec in schema_def.ENTITIES.items():
        for f in spec["fields"]:
            if f["type"] == "money_cents":
                assert f["name"].endswith("_cents"), (name, f["name"])
