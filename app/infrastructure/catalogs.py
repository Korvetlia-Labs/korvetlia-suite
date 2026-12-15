"""Carrega os catalogos proprietarios (templates/kits) para o banco local."""

import json
from pathlib import Path

CATALOG_DIR = Path(__file__).resolve().parent.parent / "catalogs"


def _load(name: str):
    return json.loads((CATALOG_DIR / name).read_text(encoding="utf-8"))


def seed_catalogs(db) -> dict:
    """Insere templates/kits do seed. Idempotente por nome (nao duplica)."""
    result = {"templates_novos": 0, "kits_novos": 0}
    tpl_data = _load("templates_seed.json")
    existing_tpl = {t["nome"] for t in db.list("TEMPLATES", limit=100000)}
    for t in tpl_data["templates"]:
        if t["nome"] in existing_tpl:
            continue
        rec = {k: v for k, v in t.items() if k != "campos"}
        saved = db.insert("TEMPLATES", rec)
        for campo in t["campos"]:
            db.insert("TEMPLATE_CAMPOS", {"template_id": saved["id"], **campo})
        result["templates_novos"] += 1
    kit_data = _load("kits_seed.json")
    existing_kit = {k["nome"] for k in db.list("KITS", limit=100000)}
    for k in kit_data["kits"]:
        if k["nome"] in existing_kit:
            continue
        rec = {kk: v for kk, v in k.items() if kk != "componentes"}
        saved = db.insert("KITS", rec)
        for comp in k["componentes"]:
            db.insert("KIT_COMPONENTES", {"kit_id": saved["id"], **comp})
        result["kits_novos"] += 1
    return result
