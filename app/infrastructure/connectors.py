"""Connector Hub (secao 15.4) + webhooks opcionais honestos (15.3).

Principios:
  - Conectores externos sao OPCIONAIS; o funcionamento central nunca depende deles.
  - Nenhuma integracao eh prometida sem API/exportacao utilizavel documentada.
  - Webhooks: somente com configuracao explicita do usuario, assinatura HMAC,
    fila local com registro de erros e desativacao trivial. Nada eh marcado
    como "entregue" sem confirmacao real do destino.
"""

import hashlib
import hmac
import json
import time
from pathlib import Path


class Connector:
    name = "base"
    description = ""
    requires = []          # credenciais/permissoes exigidas (documentadas)
    available = False      # somente True quando ha interface real utilizavel

    def health(self) -> dict:
        return {"connector": self.name, "available": self.available,
                "requires": self.requires}


class CsvFileConnector(Connector):
    """Conector real local: importa/exporta CSVs (interoperabilidade basica)."""

    name = "csv-file"
    description = "Importacao/exportacao de arquivos CSV locais."
    requires = ["acesso_leitura_escrita_arquivos_locais"]
    available = True

    def __init__(self, service):
        self.service = service

    def export_entity(self, entity: str, dest: str | Path):
        from app.infrastructure.workbook import export_entity_csv
        return export_entity_csv(self.service.db, entity, dest)


class ConnectorHub:
    """Registro de conectores. Somente conectores `available` sao executaveis."""

    def __init__(self, service):
        self.service = service
        self._connectors = {
            "csv-file": CsvFileConnector(service),
        }
        # Adaptadores futuros (PDV/ERP/banco/e-commerce/fiscal...) devem ser
        # registrados aqui somente quando houver API ou exportacao real,
        # com credenciais, escopos, dados acessados e comportamento em falha
        # documentados (secao 15.4). Nao registrar stubs como funcionais.
        PLANNED = [
            ("pdv", "PDV externo — requer API/exportacao do fornecedor"),
            ("erp-externo", "ERP externo — requer API/exportacao documentada"),
            ("banco-ofx", "Banco via OFX/XML local quando aplicavel"),
            ("ecommerce", "E-commerce/marketplace — requer API oficial"),
            ("fiscal", "Fiscal — nao prometer apuracao; apenas troca de arquivos"),
            ("contabil", "Contabilidade — troca de arquivos/XML quando aplicavel"),
            ("logistica", "Logistica — requer API do operador"),
            ("agendamento-externo", "Agendamento externo — requer API"),
        ]
        self.planned = dict(PLANNED)

    def list_connectors(self) -> list[dict]:
        out = [c.health() for c in self._connectors.values()]
        for name, desc in self.planned.items():
            out.append({"connector": name, "available": False,
                        "status": "planejado", "description": desc})
        return out

    def get(self, name: str) -> Connector:
        if name not in self._connectors:
            raise KeyError(f"Conector nao disponivel: {name}")
        return self._connectors[name]


def sign_webhook(secret: str, payload: dict) -> str:
    """Assinatura HMAC-SHA256 do corpo (idempotencia via event_id no payload)."""
    body = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def verify_webhook(secret: str, payload: dict, signature: str) -> bool:
    return hmac.compare_digest(sign_webhook(secret, payload), signature or "")


class WebhookDispatcher:
    """Fila local de webhooks: registra tentativas; entrega somente se houver URL real."""

    def __init__(self, queue_path: str | Path, *, enabled=False, secret=""):
        self.queue_path = Path(queue_path)
        self.enabled = enabled
        self.secret = secret

    def enqueue(self, event_type: str, payload: dict) -> dict:
        record = {
            "event_id": hashlib.sha256(
                f"{event_type}:{time.time()}:{json.dumps(payload, sort_keys=True)}"
                .encode()).hexdigest()[:24],
            "event_type": event_type,
            "payload": payload,
            "signature": sign_webhook(self.secret, payload) if self.secret else "",
            "status": "desativado" if not self.enabled else "pendente",
            "created_at": time.time(),
        }
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.queue_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def pending(self) -> list[dict]:
        if not self.queue_path.exists():
            return []
        return [json.loads(l) for l in
                self.queue_path.read_text(encoding="utf-8").splitlines() if l.strip()]
