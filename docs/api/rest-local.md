# API REST Local (opcional, somente desktop)

Implementação: `app/infrastructure/rest_local.py` (stdlib `http.server`,
threading). **Desligada por padrão**; quando ligada, escuta **somente**
em `127.0.0.1` (a função recusa qualquer outro host).

## Endpoints

| Método | Rota | Resposta |
|---|---|---|
| GET | `/health` | `{app, schema_version, status}` |
| GET | `/dashboard?from=AAAA-MM-DD&to=AAAA-MM-DD` | KPIs de `KorvetliaService.dashboard()` |
| GET | `/entities/<ENTIDADE>?limit=&offset=` | `{entity, count, rows}` (limit máx. 1000) |

## Segurança

- Token local opcional: header `X-Korvetlia-Token` (401 `API-LOCAL-001`
  se ausente/inválido, quando configurado).
- Erros usam o catálogo permanente; respostas em JSON UTF-8.
- No **mobile**, somente a API interna (`KorvetliaService`) — sem servidor.

## Exemplo

```bash
# após iniciar o servidor local (desktop):
curl http://127.0.0.1:8765/health
curl http://127.0.0.1:8765/dashboard
curl "http://127.0.0.1:8765/entities/CLIENTES?limit=10"
```

OpenAPI/JSON Schema completos: pendência registrada (rotas estáveis e
documentadas aqui; geração automática entra com o SDK quando houver
consumidor externo real).
