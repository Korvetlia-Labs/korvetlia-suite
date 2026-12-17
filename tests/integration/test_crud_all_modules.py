"""CRUD real de todos os modulos expostos na UI (40 telas).

Para cada entidade: cria dependencias obrigatorias, insere, consulta,
atualiza, arquiva (exclusao logica), confirma que sumiu da lista ativa,
reaparece com include_archived e reabre. Tudo em banco temporario isolado.
"""

import pytest

from app.bootstrap import open_application
from app.domain import schema_def
from app.ui.app_shell import MODULES

ENTIDADES = sorted({e for _, e in MODULES if e and not e.startswith("__")})


def _campo(entity, nome):
    return next(f for f in schema_def.ENTITIES[entity]["fields"] if f["name"] == nome)


def _valor(entity, field):
    t = field["type"]
    if t.startswith("enum:"):
        return schema_def.ENUMS[t[5:]][0]
    if t == "int":
        return 1
    if t == "money_cents":
        return 100
    if t == "decimal":
        return "1.5"
    if t == "percent":
        return "10"
    if t == "bool":
        return False
    if t == "date":
        return "2026-01-01"
    if t == "datetime":
        return "2026-01-01T10:00:00"
    if t == "email":
        return f"teste-{entity.lower()}@example.com"
    if t == "url":
        return "https://example.com"
    if t == "phone":
        return "+5511999999999"
    return f"Teste {field['name']}"


@pytest.fixture()
def app_db(tmp_path):
    db, service = open_application(tmp_path / "crud.db", enforce_license=False)
    yield db, service
    db.close()


@pytest.mark.parametrize("entity", ENTIDADES)
def test_crud_completo_do_modulo(entity, app_db):
    db, _service = app_db
    cache: dict[str, dict] = {}

    def criar(ent, pilha=()):
        if ent in cache:
            return cache[ent]
        if ent in pilha:
            raise AssertionError(f"ciclo de FK obrigatoria: {' -> '.join(pilha + (ent,))}")
        data = {}
        for field in schema_def.ENTITIES[ent]["fields"]:
            if not field.get("required"):
                continue
            if field["type"].startswith("fk:"):
                data[field["name"]] = criar(field["type"][3:], pilha + (ent,))["id"]
            else:
                data[field["name"]] = _valor(ent, field)
        rec = db.insert(ent, data)
        cache[ent] = rec
        return rec

    rec = criar(entity)
    assert db.get(entity, rec["id"])["codigo"] == rec["codigo"]

    # Atualizacao de um campo de texto comum.
    campo = next((f for f in schema_def.ENTITIES[entity]["fields"]
                  if f["type"] in ("text", "longtext") and not f.get("unique")
                  and not f["name"].startswith("codigo")), None)
    if campo is not None:
        novo = db.update(entity, rec["id"], {campo["name"]: "Atualizado no teste"})
        assert novo[campo["name"]] == "Atualizado no teste"

    # Arquivamento logico (exclusao permitida pelo modelo: historico preservado).
    db.archive(entity, rec["id"])
    assert all(r["id"] != rec["id"] for r in db.list(entity))
    assert any(r["id"] == rec["id"] for r in db.list(entity, include_archived=True))

    # Reabertura.
    db.unarchive(entity, rec["id"])
    assert any(r["id"] == rec["id"] for r in db.list(entity))
