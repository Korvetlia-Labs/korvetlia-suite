"""Gera os artefatos do contrato canonico a partir de app/domain/schema_def.py.

Saidas:
  schema/schema.json
  schema/schema_version.json
  schema/data_dictionary.json
  schema/enums.json
  schema/relationships.json
  schema/calculations.json
  schema/migrations/0001_initial.sql

Executar: python scripts/generate_schema.py  (a partir da raiz do repo)
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.domain import schema_def  # noqa: E402
from app.domain.calculations import CALCULATORS  # noqa: E402
from app.infrastructure.database import build_ddl, entity_columns  # noqa: E402


def main():
    schema_dir = ROOT / "schema"
    migrations = schema_dir / "migrations"
    migrations.mkdir(parents=True, exist_ok=True)

    entities = {}
    dictionary = []
    relationships = []
    for name, spec in schema_def.ENTITIES.items():
        cols = entity_columns(name)
        entities[name] = {
            "prefix": spec["prefix"],
            "label": spec["label"],
            "fields": cols,
        }
        for c in cols:
            dictionary.append({
                "entity": name,
                "field": c["name"],
                "type": c["type"],
                "required": bool(c.get("required")),
                "unique": bool(c.get("unique")),
                "description": c.get("description", ""),
                "reference": c["type"][3:] if c["type"].startswith("fk:") else "",
            })
            if c["type"].startswith("fk:"):
                relationships.append({
                    "from_entity": name,
                    "from_field": c["name"],
                    "to_entity": c["type"][3:],
                    "to_field": "id",
                })

    (schema_dir / "schema.json").write_text(json.dumps({
        "name": "Korvetlia Suite canonical schema",
        "schema_version": schema_def.SCHEMA_VERSION,
        "money_policy": "money_cents = integer cents in SQLite; numeric 2dp units in sheets; Decimal in Python.",
        "entities": entities,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (schema_dir / "data_dictionary.json").write_text(json.dumps({
        "schema_version": schema_def.SCHEMA_VERSION,
        "fields": dictionary,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (schema_dir / "enums.json").write_text(json.dumps({
        "schema_version": schema_def.SCHEMA_VERSION,
        "enums": schema_def.ENUMS,
        "note": "Identificadores tecnicos em ingles/PT estavel; rotulos traduziveis na UI (i18n).",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (schema_dir / "relationships.json").write_text(json.dumps({
        "schema_version": schema_def.SCHEMA_VERSION,
        "relationships": relationships,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (schema_dir / "schema_version.json").write_text(json.dumps({
        "schema_version": schema_def.SCHEMA_VERSION,
        "app_compatible": ">=0.1.0",
        "history": [
            {"version": "1.0.0", "date": "2026-12-15",
             "change": "Contrato canonico inicial: 76 entidades (CRM+ERP+templates+kits+governanca)."}
        ],
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (schema_dir / "calculations.json").write_text(json.dumps({
        "schema_version": schema_def.SCHEMA_VERSION,
        "calculators": sorted(CALCULATORS.keys()),
        "money_policy": "Decimal; ROUND_HALF_UP; centavos no banco.",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    ddl_lines = [
        "-- Korvetlia Suite — migracao 0001 (inicial), schema 1.0.0",
        "-- Gerado automaticamente; nao editar manualmente.",
        "",
    ]
    for name in schema_def.ENTITIES:
        ddl_lines.append(build_ddl(name) + ";")
    (migrations / "0001_initial.sql").write_text("\n".join(ddl_lines) + "\n",
                                                  encoding="utf-8")

    print(f"schema gerado: {len(entities)} entidades, "
          f"{len(dictionary)} campos, {len(relationships)} relacoes")


if __name__ == "__main__":
    main()
