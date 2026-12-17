"""Persistencia SQLite local, offline-first (secao 13.4).

- Schema derivado do contrato canonico (`app/domain/schema_def.py`).
- Uma instalacao/dispositivo = um banco SQLite. NUNCA sincronizar o arquivo
  do banco via Dropbox/Google Drive/rede: use backup ZIP (secao 14.3).
- Foreign Keys ligadas, transacoes, indices, migracoes versionadas.
- Valores monetarios: INTEGER em centavos. Decimais/percentuais: TEXT
  (Decimal serializado) para preservar precisao exata.
"""

import json
import sqlite3
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from app.application.validators import validate_field
from app.domain import schema_def
from app.domain.errors import KorvetliaError

SQL_TYPE = {
    "money_cents": "INTEGER",
    "int": "INTEGER",
    "bool": "INTEGER",
}


def _sql_type(field_type: str) -> str:
    if field_type in SQL_TYPE:
        return SQL_TYPE[field_type]
    return "TEXT"  # decimal/percent/text/datas/enums/fks: precisao e legibilidade


def entity_columns(entity: str) -> list[dict]:
    spec = schema_def.ENTITIES[entity]
    cols = [
        {"name": "id", "type": "uuid", "required": True, "unique": True, "description": "Chave primaria UUID persistente."},
        {"name": "codigo", "type": "code", "required": True, "unique": True,
         "description": f"Codigo legivel unico ({spec['prefix']}-000001). Nao substitui o UUID."},
    ] + spec["fields"]
    return cols


def build_ddl(entity: str) -> str:
    cols = entity_columns(entity)
    defs = []
    for c in cols:
        if c["name"] == "id":
            defs.append("id TEXT PRIMARY KEY")
            continue
        line = f'{c["name"]} {_sql_type(c["type"])}'
        if c.get("required"):
            line += " NOT NULL"
        if c.get("unique"):
            line += " UNIQUE"
        if c["name"] == "codigo":
            line += " UNIQUE NOT NULL"
        if c["type"].startswith("fk:"):
            target = c["type"][3:]
            line += f' REFERENCES "{target}"(id)'
        defs.append(line)
    return f'CREATE TABLE IF NOT EXISTS "{entity}" ({", ".join(defs)})'


def fk_target(field_type: str):
    return field_type[3:] if field_type.startswith("fk:") else None


def now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # check_same_thread=False: a API REST local (desktop) atende em threads;
        # o driver CPython eh threadsafety=3 (serializado), seguro p/ compartilhar.
        self.conn = sqlite3.connect(str(self.path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self.apply_schema()

    def close(self):
        self.conn.close()

    def apply_schema(self):
        cur = self.conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS _meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        cur.execute(
            "CREATE TABLE IF NOT EXISTS _codigo_seq (entity TEXT PRIMARY KEY, next_n INTEGER NOT NULL)")
        for entity in schema_def.ENTITIES:
            cur.execute(build_ddl(entity))
            cur.execute(
                f'CREATE INDEX IF NOT EXISTS idx_{entity}_codigo ON "{entity}"(codigo)')
            cur.execute(
                f'CREATE INDEX IF NOT EXISTS idx_{entity}_arquivado ON "{entity}"(arquivado)')
        cur.execute(
            "INSERT OR IGNORE INTO _meta(key, value) VALUES ('schema_version', ?)",
            (schema_def.SCHEMA_VERSION,))
        cur.execute(
            "INSERT OR IGNORE INTO _meta(key, value) VALUES ('app', 'korvetlia-suite')")
        self.conn.commit()
        self._migrate_columns()

    def _migrate_columns(self):
        """Evolucao compativel: adiciona colunas novas a tabelas existentes.

        Nunca remove/renomeia colunas nem apaga dados. Executado a cada
        abertura; idempotente. Mudancas destrutivas exigem migracao SQL
        numerada em schema/migrations/ (processo documentado).
        """
        added = []
        for entity in schema_def.ENTITIES:
            existing = {r[1] for r in self.conn.execute(
                f'PRAGMA table_info("{entity}")').fetchall()}
            if not existing:
                continue
            for col in entity_columns(entity):
                if col["name"] not in existing:
                    self.conn.execute(
                        f'ALTER TABLE "{entity}" ADD COLUMN "{col["name"]}" '
                        f'{_sql_type(col["type"])}')
                    added.append(f"{entity}.{col['name']}")
        if added:
            self.conn.execute(
                "UPDATE _meta SET value=? WHERE key='schema_version'",
                (schema_def.SCHEMA_VERSION,))
            self.conn.commit()
        return added

    def schema_version(self) -> str:
        row = self.conn.execute(
            "SELECT value FROM _meta WHERE key='schema_version'").fetchone()
        return row[0] if row else "0"

    def _next_code(self, entity: str) -> str:
        prefix = schema_def.ENTITIES[entity]["prefix"]
        row = self.conn.execute(
            "SELECT next_n FROM _codigo_seq WHERE entity=?", (entity,)).fetchone()
        n = (row[0] if row else 1)
        self.conn.execute(
            "INSERT INTO _codigo_seq(entity, next_n) VALUES(?,?) "
            "ON CONFLICT(entity) DO UPDATE SET next_n=excluded.next_n",
            (entity, n + 1))
        return f"{prefix}-{n:06d}"

    # ---------- conversao valor <-> SQLite ----------
    @staticmethod
    def _encode(field_type: str, value):
        if value is None:
            return None
        if field_type in ("money_cents", "int"):
            return int(value)
        if field_type == "bool":
            return 1 if value else 0
        if field_type in ("decimal", "percent"):
            return str(Decimal(str(value)))
        return str(value)

    @staticmethod
    def _decode(field_type: str, value):
        if value is None:
            return None
        if field_type in ("money_cents", "int"):
            return int(value)
        if field_type == "bool":
            return bool(value)
        if field_type in ("decimal", "percent"):
            return Decimal(str(value))
        return value

    def _row_to_dict(self, entity: str, row) -> dict:
        cols = {c["name"]: c for c in entity_columns(entity)}
        out = {}
        for k in row.keys():
            c = cols.get(k, {"type": "text"})
            out[k] = self._decode(c["type"], row[k])
        return out

    # ---------- CRUD generico ----------
    def insert(self, entity: str, data: dict, *, generate_code=True) -> dict:
        spec = schema_def.ENTITIES[entity]
        cols = {c["name"]: c for c in entity_columns(entity)}
        record = dict(data)
        record.setdefault("id", str(uuid.uuid4()))
        if generate_code and not record.get("codigo"):
            record["codigo"] = self._next_code(entity)
        ts = now_iso()
        record.setdefault("created_at", ts)
        record["updated_at"] = ts
        record.setdefault("arquivado", False)
        # defaults + validacao
        for c in spec["fields"]:
            name = c["name"]
            if name not in record or record[name] is None:
                if c.get("default") is not None:
                    record[name] = c["default"]
            if c.get("required") and (name not in record or record[name] in (None, "")):
                raise KorvetliaError("VAL-REQ-001", f"Campo obrigatorio: {entity}.{name}",
                                     {"entidade": entity, "campo": name})
            if name in record and record[name] is not None:
                record[name] = validate_field(name, c["type"], record[name], record)
                if c["type"].startswith("enum:"):
                    enum_name = c["type"][5:]
                    if str(record[name]) not in schema_def.ENUMS[enum_name]:
                        raise KorvetliaError(
                            "VAL-FMT-001",
                            f"Valor '{record[name]}' fora do enum {enum_name} para {entity}.{name}",
                            {"entidade": entity, "campo": name})
                tgt = fk_target(c["type"])
                if tgt and record[name]:
                    exists = self.conn.execute(
                        f'SELECT 1 FROM "{tgt}" WHERE id=?', (str(record[name]),)).fetchone()
                    if not exists:
                        raise KorvetliaError("DB-REL-001",
                                             f"Referencia inexistente: {entity}.{name} -> {tgt}",
                                             {"entidade": entity, "campo": name})
        names = [n for n in cols if n in record]
        values = [self._encode(cols[n]["type"], record[n]) for n in names]
        placeholders = ",".join("?" * len(names))
        collist = ",".join(f'"{n}"' for n in names)
        try:
            with self.conn:
                self.conn.execute(
                    f'INSERT INTO "{entity}" ({collist}) VALUES ({placeholders})', values)
        except sqlite3.IntegrityError as e:
            raise KorvetliaError("DB-REL-001", f"Integridade ({entity}): {e}",
                                 {"entidade": entity}) from e
        return self.get(entity, record["id"])

    def get(self, entity: str, record_id: str) -> dict | None:
        row = self.conn.execute(
            f'SELECT * FROM "{entity}" WHERE id=?', (record_id,)).fetchone()
        return self._row_to_dict(entity, row) if row else None

    def get_by_code(self, entity: str, code: str) -> dict | None:
        row = self.conn.execute(
            f'SELECT * FROM "{entity}" WHERE codigo=?', (code,)).fetchone()
        return self._row_to_dict(entity, row) if row else None

    def list(self, entity: str, *, filters=None, order_by="created_at",
             limit=200, offset=0, include_archived=False) -> list[dict]:
        cols = {c["name"] for c in entity_columns(entity)}
        clauses = []
        params = []
        if not include_archived:
            clauses.append("arquivado=0")
        for k, v in (filters or {}).items():
            if k not in cols:
                continue
            clauses.append(f'"{k}"=?')
            params.append(v)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        order = f'"{order_by}"' if order_by in cols else '"created_at"'
        rows = self.conn.execute(
            f'SELECT * FROM "{entity}"{where} ORDER BY {order} LIMIT ? OFFSET ?',
            [*params, int(limit), int(offset)]).fetchall()
        return [self._row_to_dict(entity, r) for r in rows]

    def count(self, entity: str, *, include_archived=False) -> int:
        where = "" if include_archived else " WHERE arquivado=0"
        return self.conn.execute(
            f'SELECT COUNT(*) FROM "{entity}"{where}').fetchone()[0]

    def update(self, entity: str, record_id: str, data: dict) -> dict:
        current = self.get(entity, record_id)
        if current is None:
            raise KorvetliaError("CRM-CLI-001", f"{entity} nao encontrado: {record_id}",
                                 {"entidade": entity})
        cols = {c["name"]: c for c in entity_columns(entity)}
        updates = {}
        for k, v in data.items():
            if k in ("id", "codigo", "created_at"):
                continue
            if k not in cols:
                continue
            v = validate_field(k, cols[k]["type"], v, current)
            if cols[k]["type"].startswith("enum:"):
                enum_name = cols[k]["type"][5:]
                if str(v) not in schema_def.ENUMS[enum_name]:
                    raise KorvetliaError("VAL-FMT-001", f"Valor fora do enum {enum_name}: {v}",
                                         {"entidade": entity, "campo": k})
            updates[k] = v
        updates["updated_at"] = now_iso()
        setlist = ", ".join(f'"{k}"=?' for k in updates)
        values = [self._encode(cols[k]["type"], v) for k, v in updates.items()]
        with self.conn:
            self.conn.execute(
                f'UPDATE "{entity}" SET {setlist} WHERE id=?', [*values, record_id])
        return self.get(entity, record_id)

    def archive(self, entity: str, record_id: str) -> dict:
        return self.update(entity, record_id, {"arquivado": True})

    def unarchive(self, entity: str, record_id: str) -> dict:
        """Reabre um registro arquivado (arquivamento logico reversivel)."""
        return self.update(entity, record_id, {"arquivado": False})

    def integrity_check(self) -> dict:
        fk = self.conn.execute("PRAGMA foreign_key_check").fetchall()
        ok = self.conn.execute("PRAGMA integrity_check").fetchone()[0]
        counts = {e: self.count(e, include_archived=True) for e in schema_def.ENTITIES}
        return {"integrity_check": ok, "foreign_key_violations": len(fk),
                "counts": counts, "schema_version": self.schema_version()}

    # ---------- backup / restauracao ----------
    def backup_zip(self, dest: str | Path, *, app_version="0.1.0") -> Path:
        import hashlib
        import zipfile
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.conn.commit()
        # Copia consistente via API de backup do SQLite (inclui WAL pendente).
        snapshot = sqlite3.connect(str(dest.with_suffix(".snapshot.db")))
        try:
            with snapshot:
                self.conn.backup(snapshot)
        finally:
            snapshot.close()
        digest = hashlib.sha256(Path(str(dest)[:-4] + ".snapshot.db").read_bytes()).hexdigest()
        manifest = {
            "app": "korvetlia-suite",
            "app_version": app_version,
            "schema_version": self.schema_version(),
            "created_at": now_iso(),
            "database_sha256": digest,
            "entities": {e: self.count(e, include_archived=True)
                         for e in schema_def.ENTITIES},
            "note": "Restaure via app (nunca via nuvem de arquivos do banco).",
        }
        snapshot_path = Path(str(dest)[:-4] + ".snapshot.db")
        try:
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(snapshot_path, "korvetlia.db")
                z.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
                z.writestr("checksums.json", json.dumps(
                    {"korvetlia.db": digest, "manifest.json": hashlib.sha256(
                        json.dumps(manifest, indent=2, ensure_ascii=False).encode()).hexdigest()},
                    indent=2))
        finally:
            snapshot_path.unlink(missing_ok=True)
        return dest

    @classmethod
    def restore_from_zip(cls, zip_path: str | Path, dest_dir: str | Path) -> "Database":
        import hashlib
        import zipfile
        zip_path, dest_dir = Path(zip_path), Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path) as z:
            names = z.namelist()
            if "korvetlia.db" not in names or "manifest.json" not in names:
                raise KorvetliaError("IMP-XLSX-001", "ZIP de backup invalido (itens ausentes).")
            manifest = json.loads(z.read("manifest.json").decode("utf-8"))
            data = z.read("korvetlia.db")
            expected = manifest.get("database_sha256", "")
            actual = hashlib.sha256(data).hexdigest()
            if expected and actual != expected:
                raise KorvetliaError("IMP-XLSX-001", "Checksum do banco nao confere no backup.")
            target = dest_dir / "korvetlia.db"
            target.write_bytes(data)
        return cls(target)
