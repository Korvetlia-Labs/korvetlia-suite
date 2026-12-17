"""API REST local opcional (somente desktop, padrao 127.0.0.1 — secao 15.2).

Usa somente a biblioteca padrao (http.server). Desligada por padrao; quando
ligada, escuta SOMENTE em loopback. Endpoints:
  GET /health          -> status e versao do schema
  GET /dashboard       -> KPIs do servico (mesmos casos de uso da UI)
  GET /entities/<NOME> -> listagem paginada de uma entidade canonica

No mobile usa-se apenas a API interna (KorvetliaService). Autenticacao local:
token estatico opcional via header X-Korvetlia-Token (escopos documentados em
docs/api/). Nunca abrir para a rede automaticamente.
"""

import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.domain import schema_def


def make_handler(service, token: str = ""):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # sem log com dados sensiveis
            pass

        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if token and self.headers.get("X-Korvetlia-Token") != token:
                return self._json(401, {"error": "API-LOCAL-001", "detail": "token invalido"})
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            qs = parse_qs(parsed.query)
            if path == "/health":
                return self._json(200, {
                    "app": "korvetlia-suite",
                    "schema_version": service.db.schema_version(),
                    "status": "ok"})
            if path == "/dashboard":
                frm = (qs.get("from") or [""])[0]
                to = (qs.get("to") or [""])[0]
                return self._json(200, service.dashboard(date_from=frm, date_to=to))
            if path.startswith("/entities/"):
                entity = path.split("/", 2)[2].upper()
                if entity not in schema_def.ENTITIES:
                    return self._json(404, {"error": "entidade desconhecida"})
                limit = min(int((qs.get("limit") or ["100"])[0]), 1000)
                offset = int((qs.get("offset") or ["0"])[0])
                rows = service.db.list(entity, limit=limit, offset=offset)
                return self._json(200, {"entity": entity, "count": len(rows), "rows": rows})
            return self._json(404, {"error": "rota nao encontrada"})

    return Handler


def serve_local(service, host="127.0.0.1", port=8765, token=""):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("A API local deve bindar somente em loopback (127.0.0.1).")
    # Nunca sobe sem autenticacao: sem token informado, gera um aleatorio.
    if not token:
        token = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer((host, port), make_handler(service, token))
    server.auth_token = token
    return server
