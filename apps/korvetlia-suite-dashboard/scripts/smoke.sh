#!/usr/bin/env bash
# Smoke test ponta a ponta do Korvetlia Suite Dashboard.
# Uso: scripts/smoke.sh [pasta-de-screenshots]
# Requer: binário compilado (src-tauri/target/debug/korvetlia-suite-dashboard), curl e python3.
# Opcional: node + google-chrome para o smoke visual (scripts/ui-smoke.mjs).
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="${KORVETLIA_BIN:-$APP_DIR/src-tauri/target/debug/korvetlia-suite-dashboard}"
SHOTS_DIR="${1:-}"
DATA_DIR="$(mktemp -d "${TMPDIR:-/tmp}/kv-smoke-XXXXXX")"
PORT="${KORVETLIA_SMOKE_PORT:-$(python3 - <<'PY'
import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()
PY
)}"
BASE="http://127.0.0.1:${PORT}"
SERVER_PID=""

cleanup() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then kill "$SERVER_PID" 2>/dev/null || true; wait "$SERVER_PID" 2>/dev/null || true; fi
  rm -rf "$DATA_DIR"
}
trap cleanup EXIT

if [ ! -x "$BIN" ]; then
  echo "Binário não encontrado em $BIN. Compile antes: (cd frontend && pnpm install && pnpm build) && (cd src-tauri && cargo build)" >&2
  exit 2
fi

echo "==> Dados de demonstração em $DATA_DIR"
"$BIN" demo-data --data-dir "$DATA_DIR" >/dev/null

# Fixture de teste: agente UOL simulado com status ACTIVE (instalação legada já ativada).
# Permite exercitar exportação/importação da planilha e as telas protegidas no smoke local,
# sem usar chave privada nem serial de produção.
FAKE_AGENT="$DATA_DIR/fake-uol-agent"
cat > "$FAKE_AGENT" <<'AGENT'
#!/bin/sh
if [ "$1" = "status" ]; then
  cat <<'JSON'
{"state":"ACTIVE","valid":true,"product_id":"korvetlia-suite","license_id":"LIC-SMOKE-0001","holder_name":"Titular Smoke","holder_email":"smoke@exemplo.invalid","expires_at":null,"key_id":"key_0123456789abcdef","device_fingerprint":"smoke0000000000000000000000000000000000000000000000000000000000","message":"Licença ativa e válida neste dispositivo.","checked_at":"2026-01-01T12:00:00Z"}
JSON
  exit 0
fi
exit 2
AGENT
chmod +x "$FAKE_AGENT"
export KORVETLIA_UOL_AGENT="$FAKE_AGENT"

echo "==> Subindo servidor local em $BASE"
"$BIN" --port "$PORT" --no-open --data-dir "$DATA_DIR" >"$DATA_DIR/server.log" 2>&1 &
SERVER_PID=$!
for _ in $(seq 1 50); do
  if curl -fsS "$BASE/api/health" >/dev/null 2>&1; then break; fi
  sleep 0.2
done
curl -fsS "$BASE/api/health" >/dev/null || { echo "Servidor não respondeu"; cat "$DATA_DIR/server.log"; exit 1; }

python3 - "$BASE" <<'PY'
import base64, json, re, sys, urllib.request, urllib.error
base = sys.argv[1]
with urllib.request.urlopen(base + "/", timeout=15) as _r:
    _html = _r.read().decode("utf-8", "ignore")
TOKEN = re.search(r'name="korvetlia-token" content="([^"]+)"', _html).group(1)
def auth_headers(extra=None):
    h = {"X-Korvetlia-Token": TOKEN}
    if extra: h.update(extra)
    return h
def get(path):
    r = urllib.request.Request(base + path, headers=auth_headers())
    with urllib.request.urlopen(r, timeout=15) as resp:
        return resp.status, dict(resp.headers), resp.read()
def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = auth_headers({"Content-Type": "application/json"} if data else None)
    r = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")

checks = []
def check(name, cond, detail=""):
    checks.append((name, bool(cond), detail))
    print(("  OK  " if cond else " FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

try:
    urllib.request.urlopen(base + "/api/meta", timeout=10)
    _unauth = 200
except urllib.error.HTTPError as e:
    _unauth = e.code
check("API local exige token de sessão (sem token = 401)", _unauth == 401, f"status={_unauth}")

st, body = req("GET", "/api/health")
check("GET /api/health", st == 200 and body["status"] == "ok" and body["product_id"] == "korvetlia-suite", str(body))

st, meta = req("GET", "/api/meta")
check("GET /api/meta (56 entidades, 15 módulos, 45 calculadoras)", len(meta["entities"]) == 56 and len(meta["modules"]) == 15 and meta["supported_calculators"] == 45, f"{len(meta.get('entities', {}))}")

st, dash = req("GET", "/api/dashboard")
k = dash["kpis"]
check("GET /api/dashboard com KPIs reais", k["vendas"]["pedidos"] == 4 and k["vendas"]["receita_liquida"] > 10000 and k["receber"]["vencido"] > 0 and k["estoque"]["valor_custo"] > 0, str(k.get("vendas")))
check("Dashboard: séries para gráficos", len(dash["series"]["vendas_mensais"]) == 6 and len(dash["series"]["funil_crm"]) >= 3 and len(dash["series"]["top_produtos"]) >= 1)

st, clients = req("GET", "/api/entities/clients")
check("GET /api/entities/clients", st == 200 and clients["total"] == 4 and len(clients["items"]) == 4)
st, created = req("POST", "/api/entities/clients", {"tipo_pessoa": "Pessoa Física", "nome": "Cliente Smoke", "data_cadastro": "2026-06-01", "situacao": "Ativo"})
check("POST /api/entities/clients (validação + ID estável)", st == 201 and created["id"] == "CLI-0005" and created["situacao"] == "Ativo", str(created)[:200])
st, bad = req("POST", "/api/entities/clients", {"tipo_pessoa": "ET"})
check("POST inválido retorna 422 com detalhes por campo", st == 422 and isinstance(bad.get("details"), list))
st, upd = req("PUT", "/api/entities/clients/CLI-0005", {"cidade": "Recife"})
check("PUT /api/entities/clients/CLI-0005", st == 200 and upd["cidade"] == "Recife" and upd["nome"] == "Cliente Smoke")
st, dele = req("DELETE", "/api/entities/clients/CLI-0005")
check("DELETE /api/entities/clients/CLI-0005", st == 200 and dele["deleted"] is True)
st, orders = req("GET", "/api/entities/orders")
p1 = next(o for o in orders["items"] if o["id"] == "PED-0001")
check("Pedido PED-0001: totais derivados dos itens", abs(p1["receita_liquida"] - 4158.15) < 0.01 and p1["quantidade_itens"] == 2 and abs(p1["lucro_bruto"] - 2088.15) < 0.01, str((p1.get("receita_liquida"), p1.get("lucro_bruto"))))
st, bal = req("GET", "/api/entities/stock_balances")
b1 = next(b for b in bal["items"] if b["id"] == "PRD-001")
check("Saldo de estoque derivado (PRD-001 = 10 un, custo médio 45,80)", b1["saldo_atual"] == 10 and abs(b1["custo_medio"] - 45.8) < 1e-9 and abs(b1["valor_estoque"] - 458.0) < 1e-9, str(b1))

st, calcs = req("GET", "/api/calculators")
check("GET /api/calculators (45)", calcs["total"] == 45)
st, ev = req("POST", "/api/calculators/C01/evaluate", {"inputs": {"custo": 100, "markup": 0.4}})
o = {x["key"]: x["value"] for x in ev["outputs"]}
check("POST /api/calculators/C01/evaluate", st == 200 and o["preco"] == 140 and abs(o["margem"] - 2 / 7) < 1e-6 and "28.57" in (ev.get("interpretation") or ""), str(o))
st, ev45 = req("POST", "/api/calculators/T02/evaluate", {})
o45 = {x["key"]: x["value"] for x in ev45["outputs"]}
check("POST /api/calculators/T02/evaluate (referência: Simples Nacional, economia 216000)", o45["melhor"] == "Simples Nacional" and abs(o45["economia"] - 216000) < 1e-6, str(o45))

st, tpls = req("GET", "/api/templates")
check("GET /api/templates (catálogo integrado >= 12)", st == 200 and tpls["total"] >= 12 and len(tpls["segmentos"]) >= 8, str(tpls.get("total")))
st, inst = req("POST", "/api/templates/TPL-MEI-ABERTURA/install", {"id_cliente": "CLI-002", "nome_personalizado": "MEI — Studio Bela"})
check("POST /api/templates/TPL-MEI-ABERTURA/install", st == 201 and inst["id"].startswith("TIN-") and inst["status"] == "Ativo", str(inst)[:200])
st, instu = req("PUT", f"/api/template-instances/{inst['id']}", {"personalizacoes_json": {"campos": {"identificacao.titular": "Bia Nogueira"}, "secoes": {"organizacao": "Conta: Banco Demo."}}})
check("PUT /api/template-instances/:id (personalizações)", st == 200 and instu["total_personalizacoes"] == 2 and instu["conteudo_efetivo"]["secoes"][0]["campos"][0]["valor"] == "Bia Nogueira")

st, kits = req("GET", "/api/kits")
check("GET /api/kits (catálogo integrado >= 8)", st == 200 and kits["total"] >= 8, str(kits.get("total")))
st, kit = req("GET", "/api/kits/KIT-MEI-ABERTURA")
check("GET /api/kits/KIT-MEI-ABERTURA (componentes resolvidos)", kit["total_componentes"] == 6 and kit["componentes"][0]["componente"]["schema_json"], str(kit.get("total_componentes")))
st, newkit = req("POST", "/api/kits", {"derivar_de": "KIT-MEI-ABERTURA", "nome": "MEI — cópia smoke"})
check("POST /api/kits (derivar kit integrado)", st == 201 and len(newkit["componentes"]) == 6 and newkit["builtin"] is False)
st, comps = req("POST", f"/api/kits/{newkit['id']}/components", {"tipo": "Formulário", "id_componente": "FRM-DIAGNOSTICO", "prazo_dias": 2})
check("POST /api/kits/:id/components", st == 201 and len(comps["componentes"]) == 7)
st, ver = req("POST", f"/api/kits/{newkit['id']}/new-version", {"changelog": "Smoke"})
check("POST /api/kits/:id/new-version", st == 200 and ver["versao"] == "1.1.0" and ver["status"] == "Publicado", str(ver.get("versao")))

st, ex = req("POST", "/api/kit-executions", {"id_kit": "KIT-POS-VENDA", "id_cliente": "CLI-002", "nome": "Pós-venda smoke", "data_inicio": "2026-06-01", "prazo": "2026-06-30"})
check("POST /api/kit-executions (inicia com snapshot)", st == 201 and ex["total_itens"] == 8 and ex["status"] == "Em andamento", str(ex)[:200])
ex_id = ex["id"]
form = next(i for i in ex["itens"] if i["tipo"] == "Formulário")
st, answered = req("POST", f"/api/kit-executions/{ex_id}/items/{form['id']}/form", {"respostas": {"cliente": "Studio Bela", "nota": 9, "motivo": "Bom atendimento"}})
check("POST .../items/:id/form (valida e conclui)", st == 200 and answered["itens"][ex["itens"].index(form)]["status"] == "Concluído", str(answered)[:160])
st, block = req("POST", f"/api/kit-executions/{ex_id}/finish", {})
check("POST /api/kit-executions/:id/finish bloqueia com obrigatórios pendentes", st == 422)
st, _, rep = get(f"/api/kit-executions/{ex_id}/report")
check("GET /api/kit-executions/:id/report (markdown)", st == 200 and b"Relat\xc3\xb3rio de execu" in rep)

st, lic = req("GET", "/api/license/status")
check("GET /api/license/status (fixture agente ACTIVE; política vitalícia)", st == 200 and lic["product_id"] == "korvetlia-suite" and lic["mode"] == "uol-agent" and lic["valid"] is True and lic["activated_by_app"] is False and lic["serial_activation_supported"] is True and "vital" in (lic.get("updates_policy") or "").lower(), str(lic.get("mode")))
st, dev = req("GET", "/api/license/device")
check("GET /api/license/device (Computer ID uol-hw-v1)", st == 200 and dev.get("ok") is True and len(dev.get("device_code") or "") == 64 and dev.get("fingerprint_algorithm") == "uol-hw-v1", str(dev)[:160])
st, kr = req("GET", "/api/license/keyring")
check("GET /api/license/keyring (somente chaves públicas)", st == 200 and kr.get("ok") is True and kr.get("count", 0) >= 1 and "private" not in json.dumps(kr).lower(), str(kr)[:120])
st, wi = req("GET", "/api/workbook/info")
check("GET /api/workbook/info (planilha completa 139 abas, 56 entidades, sem segunda ativação)", st == 200 and wi["template_sheets"] == 139 and wi["independent"] is True and wi["requires_second_activation"] is False and wi["mapped_entities"] == 56 and wi["formats"] == ["xlsx", "ods", "pdf"], str(wi)[:160])
# Exportação XLSX vazia via POST e pré-visualização de roundtrip (sem aplicar)
r = urllib.request.Request(base + "/api/export/workbook", data=json.dumps({"format": "xlsx", "data_mode": "empty"}).encode(), method="POST", headers=auth_headers({"Content-Type": "application/json"}))
with urllib.request.urlopen(r, timeout=120) as resp:
    xlsx_bytes = resp.read()
    xdisp = resp.headers.get("Content-Disposition", "")
check("POST /api/export/workbook (XLSX completo vazio)", xlsx_bytes[:2] == b"PK" and len(xlsx_bytes) > 1_000_000 and "KORVETLIA-SUITE.xlsx" in xdisp, f"{len(xlsx_bytes)} bytes")
prev = req("POST", "/api/workbook/import/preview", {"file_base64": base64.b64encode(xlsx_bytes).decode()})
check("POST /api/workbook/import/preview (roundtrip vazio sem erros)", prev[0] == 200 and prev[1]["ok"] is True and prev[1]["totals"]["errors"] == 0, str(prev[1].get("totals") if prev[0] == 200 else prev[1])[:160])
attrs = req("POST", "/api/workbook/import/apply", {"file_base64": base64.b64encode(xlsx_bytes).decode(), "confirm": False})
check("POST /api/workbook/import/apply sem confirmação é recusado", attrs[0] == 422, f"status={attrs[0]}")
st, up = req("GET", "/api/updates/status")
check("GET /api/updates/status (keyring de producao, sem rede por padrao)", st == 200 and up["network_enabled"] is False and up["verification"]["public_key_source"] == "keyring")
st, ver_json = req("POST", "/api/updates/verify", {"manifest": {"format": "outro"}})
check("POST /api/updates/verify rejeita manifesto inválido", st == 200 and ver_json["valid"] is False)

st, b = req("POST", "/api/backups", {"label": "smoke"})
check("POST /api/backups", st == 201 and b["verified"] is True and len(b["manifest"]["db_sha256"]) == 64)
st, bl = req("GET", "/api/backups")
check("GET /api/backups", st == 200 and bl["total"] >= 1 and bl["items"][0]["valid"] is True)
st, _b, body = get(f"/api/backups/{b['id']}/download")
check("GET /api/backups/:id/download (ZIP)", st == 200 and body[:2] == b"PK")
st, r_no = req("POST", f"/api/backups/{b['id']}/restore", {})
check("POST .../restore sem confirmação é recusado", st == 422)

st, _, exp = get("/api/entities/clients/export?format=csv")
check("GET /api/entities/clients/export?format=csv", st == 200 and exp.startswith("\ufeff".encode("utf-8")) and b"Papelaria Central" in exp)
st, imp = req("POST", "/api/entities/clients/import", {"format": "csv", "data": "tipo_pessoa;nome;data_cadastro;situacao\r\nPessoa Física;Importado Smoke;2026-06-01;Ativo\r\n"})
check("POST /api/entities/clients/import (simulação)", st == 200 and imp["dry_run"] is True and imp["valid_rows"] == 1 and imp["applied"] is False)
st, imp2 = req("POST", "/api/entities/clients/import", {"format": "csv", "data": "tipo_pessoa;nome;data_cadastro;situacao\r\nPessoa Física;Importado Smoke;2026-06-01;Ativo\r\n", "confirm": True})
check("POST .../import com confirmação grava e cria backup", st == 200 and imp2["applied"] is True and imp2["created"] == 1 and imp2["backup"]["id"])

st, _, html = get("/")
text = html.decode("utf-8", "ignore")
check("GET / (UI React embutida)", st == 200 and '<div id="root">' in text and "/assets/" in text)
st, hdrs, _ = get("/")
csp = hdrs.get("Content-Security-Policy", "")
check("CSP restritiva e cabeçalhos de segurança", "default-src 'self'" in csp and hdrs.get("X-Content-Type-Options") == "nosniff" and hdrs.get("X-Frame-Options") == "DENY", csp)

failed = [c for c in checks if not c[1]]
print(f"\n{len(checks) - len(failed)}/{len(checks)} verificações de API OK")
sys.exit(1 if failed else 0)
PY

if [ -n "${SHOTS_DIR:-}" ] && [ -n "${KORVETLIA_NODE:-$(command -v node || true)}" ] && command -v "${CHROME_BIN:-google-chrome}" >/dev/null 2>&1; then
  # Cria a execução EXE-0001 com formulário respondido, briefing concluído e checklist parcial
  # (estado reproduzível usado nas telas de execução do smoke visual).
  python3 - "$BASE" <<'PYEXEC'
import datetime, json, re, sys, urllib.request
root = sys.argv[1]
with urllib.request.urlopen(root + "/", timeout=15) as _r:
    _html = _r.read().decode("utf-8", "ignore")
_token = re.search(r'name="korvetlia-token" content="([^"]+)"', _html).group(1)
base = root + "/api"
def post(path, body):
    r = urllib.request.Request(base + path, data=json.dumps(body).encode(), method="POST", headers={"Content-Type": "application/json", "X-Korvetlia-Token": _token})
    with urllib.request.urlopen(r, timeout=20) as resp:
        return json.loads(resp.read().decode())
today = datetime.date.today()
ex = post("/kit-executions", {"id_kit": "KIT-ONBOARDING-CLIENTE", "id_cliente": "CLI-002", "responsavel": "Ana Souza",
                              "data_inicio": (today - datetime.timedelta(days=9)).isoformat(), "prazo": (today + datetime.timedelta(days=21)).isoformat()})
eid = ex["id"]
form = next(i for i in ex["itens"] if i["tipo"] == "Formulário")
chk = next(i for i in ex["itens"] if i["tipo"] == "Checklist")
brief = next(i for i in ex["itens"] if i["tipo"] == "Briefing")
ex = post(f"/kit-executions/{eid}/items/{form['id']}/form", {"respondente": "Bia (Studio Bela)", "respostas": {
    "razao_social": "Studio Bela Imagem ME", "documento": "23456789000188", "responsavel": "Bia Nogueira", "email": "contato@studiobela.demo",
    "telefone": "(11) 97777-2002", "endereco": "Av. Industrial, 1200 — Santo André/SP", "servicos_contratados": "Implantação de rotina comercial e organização financeira",
    "expectativas": "Ter previsibilidade de vendas e fechamento mensal em dia.", "consentimento_dados": True}})
checks = next(i for i in ex["itens"] if i["tipo"] == "Checklist")["checks"]
evs = ["Formulário de onboarding recebido por e-mail", "CPF/CNPJ conferido na Receita Federal", "Escopo registrado e anexado ao cliente"]
for c, ev in zip(checks[:3], evs):
    ex = post(f"/kit-executions/{eid}/items/{chk['id']}/checks/{c['id']}", {"concluido": True, "evidencia": ev})
post(f"/kit-executions/{eid}/items/{brief['id']}/complete", {"evidencia": "Mensagem de boas-vindas enviada com canais oficiais e cronograma.", "observacao": "Cliente confirmou recebimento."})
PYEXEC
  echo "==> Smoke visual (Chrome headless) -> $SHOTS_DIR"
  "${KORVETLIA_NODE:-node}" "$APP_DIR/scripts/ui-smoke.mjs" "$BASE" "$SHOTS_DIR"
fi

echo "==> Smoke concluído com sucesso."
