#!/usr/bin/env python3
"""E2E real: License Manager (Ed25519) <-> Dashboard com keyring embutido (sem env).

Uso:
  KORVETLIA_LM_PASSWORD=... python3 scripts/e2e_lm_dashboard.py \
      --lm-bin ../../../korvetlia-suite-license-manager/target/debug/korvetlia-license-manager \
      --dashboard-bin src-tauri/target/debug/korvetlia-suite-dashboard \
      --lm-data DIR_DO_LM (será copiado para um temporário; o original não é alterado)

O script inicia os dois servidores reais em 127.0.0.1, cria uma licença de
teste no banco copiado do LM, emite KVS2 -> KVR -> KVA, ativa no Dashboard com
o keyring embutido de produção (KORVETLIA_KVA_KEYRING removida), testa cota,
reuso em outra instalação, revogação/KRL e rejeição de KVS1/ARN antigos.
"""
import argparse, base64, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

def http(method, url, body=None, headers=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(headers or {})
    if data is not None:
        h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = resp.read()
            return resp.status, dict(resp.headers), (payload if raw else json.loads(payload.decode() or "{}"))
    except urllib.error.HTTPError as e:
        payload = e.read()
        try:
            parsed = json.loads(payload.decode() or "{}")
        except Exception:
            parsed = {"raw": payload.decode("utf-8", "replace")}
        return e.code, dict(e.headers), parsed

def wait_up(url):
    for _ in range(100):
        try:
            urllib.request.urlopen(url, timeout=1).read()
            return
        except Exception:
            time.sleep(0.15)
    raise RuntimeError(f"servidor não subiu: {url}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lm-bin", required=True)
    ap.add_argument("--dashboard-bin", required=True)
    ap.add_argument("--lm-data", required=True)
    ap.add_argument("--username", default=os.environ.get("KORVETLIA_LM_ADMIN", "admin"))
    args = ap.parse_args()
    password = os.environ.get("KORVETLIA_LM_PASSWORD")
    if not password:
        print("defina KORVETLIA_LM_PASSWORD", file=sys.stderr); return 2

    tmp = tempfile.mkdtemp(prefix="kv-e2e-prodkey-")
    lm_data = os.path.join(tmp, "lm")
    dash1 = os.path.join(tmp, "dash1")
    dash2 = os.path.join(tmp, "dash2")
    shutil.copytree(args.lm_data, lm_data)
    lm_port = free_port(); dash_port = free_port()
    env = os.environ.copy()
    env.pop("KORVETLIA_KVA_KEYRING", None)  # Dashboard DEVE usar o keyring embutido
    lm_proc = subprocess.Popen([args.lm_bin, "--data-dir", lm_data, "serve", "--port", str(lm_port), "--quiet"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    dash_proc = subprocess.Popen([args.dashboard_bin, "--port", str(dash_port), "--no-open", "--data-dir", dash1],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    checks = []
    def check(name, cond, detail=""):
        checks.append(bool(cond)); print(("OK   " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    try:
        lm = f"http://127.0.0.1:{lm_port}"
        wait_up(lm + "/api/status")
        wait_up(f"http://127.0.0.1:{dash_port}/api/health")
        # Login LM
        st, hdrs, body = http("POST", lm + "/api/login", {"username": args.username, "password": password})
        assert st == 200, f"login LM falhou: {st} {body}"
        cookie = hdrs.get("Set-Cookie") or hdrs.get("set-cookie")
        lm_hdr = {"Cookie": cookie.split(";")[0]}
        st, _, me = http("GET", lm + "/api/me", headers=lm_hdr)
        assert st == 200, me
        # Cria licença de teste no banco copiado
        st, _, lic = http("POST", lm + "/api/licenses/issue", {
            "product_id": "korvetlia-suite", "holder_name": "Titular E2E Produção",
            "holder_email": f"e2e-{int(time.time())}@exemplo.invalid",
            "activate_now": True, "max_installations": 1, "notes": "teste e2e keyring embutido"
        }, lm_hdr)
        assert st == 201, f"emissão LM: {st} {lic}"
        lic_id = lic["id"]
        # Serial KVS2 assinado pela chave ativa de produção (nova)
        st, _, serial = http("GET", f"{lm}/api/licenses/{lic_id}/serial", headers=lm_hdr)
        assert st == 200 and serial["format"] == "KVS2", serial
        key_id = serial["key_id"]
        check("LM gera KVS2 com chave ativa atual", key_id.startswith("key_") and key_id != "key_e4b04fd4247805e9" and key_id != "key_0d4fd685edbeda4f", key_id)
        # Dashboard keyring embutido contém apenas a chave nova
        st, _, kr = http("GET", f"http://127.0.0.1:{dash_port}/api/license/keyring", headers={"X-Korvetlia-Token": "x"})
        check("Dashboard responde 401 sem token local", st == 401, str(st))
        html = urllib.request.urlopen(f"http://127.0.0.1:{dash_port}/", timeout=10).read().decode()
        token = re.search(r'name="korvetlia-token" content="([^"]+)"', html).group(1)
        dh = {"X-Korvetlia-Token": token}
        st, _, kr = http("GET", f"http://127.0.0.1:{dash_port}/api/license/keyring", headers=dh)
        keys_by_id = {k["key_id"]: k["status"] for k in kr.get("keys", [])}
        check("Keyring embutido coerente: chave ativa ACTIVE, revogada REVOKED, históricas RETIRED (sem env)",
              st == 200 and kr["source"] == "embutido" and keys_by_id.get(key_id) == "ACTIVE"
              and keys_by_id.get("key_e4b04fd4247805e9") == "REVOKED"
              and keys_by_id.get("key_3214d5173b4664b9") == "RETIRED"
              and keys_by_id.get("key_0d4fd685edbeda4f") == "RETIRED"
              and [v for v in keys_by_id.values()].count("ACTIVE") == 1, json.dumps(kr))
        # status inicial
        st, _, st0 = http("GET", f"http://127.0.0.1:{dash_port}/api/license/status", headers=dh)
        check("Dashboard inicia NOT_ACTIVATED (sem env/legado)", st == 200 and st0["state"] == "NOT_ACTIVATED" and st0["mode"] == "kva", json.dumps(st0)[:180])
        # KVS1 legado rejeitado
        st, _, leg = http("POST", f"http://127.0.0.1:{dash_port}/api/license/request", {"serial": "KVS1.eyJhIjoxfQ.assinatura"}, dh)
        check("Dashboard rejeita KVS1 legado", st == 422 and (leg.get("details") or {}).get("code") == "LEGACY_FORMAT", str(leg)[:180])
        # KVR gerado pelo Dashboard
        st, _, krq = http("POST", f"http://127.0.0.1:{dash_port}/api/license/request", {"serial": serial["serial"]}, dh)
        check("Dashboard gera KVR com KVS2 de produção", st == 200 and krq.get("request_id", "").startswith("KVR-"), str(krq)[:180])
        # LM importa KVR e emite KVA
        st, _, imported = http("POST", f"{lm}/api/installation-requests/import", {"content": krq["request"]}, lm_hdr)
        check("LM importa KVR assinado pela instalação", st == 201 and imported["status"] == "PENDING", str(imported)[:200])
        st, _, issued = http("POST", f"{lm}/api/installation-requests/{imported['request_id']}/issue", {}, lm_hdr)
        check("LM emite KVA individual assinada com chave ativa", st == 201 and issued["status"] == "ACTIVE" and issued["key_id"] == key_id, str(issued)[:200])
        kva = issued["kva_json"]
        # Preview valida sem gravar (rota usada pelo assistente guiado)
        st, _, prev = http("POST", f"http://127.0.0.1:{dash_port}/api/license/preview-kva", {"kva": kva}, dh)
        st_after_prev, _, st_prev = http("GET", f"http://127.0.0.1:{dash_port}/api/license/status", headers=dh)
        check("Preview KVA valida e exibe resumo sem gravar licença",
              st == 200 and prev.get("valid") is True and prev.get("license_id") == lic_id
              and prev.get("product_name") and st_after_prev == 200
              and st_prev.get("state") == "NOT_ACTIVATED", str(prev)[:240])
        # Ativa no Dashboard (keyring embutido, sem env)
        st, _, active = http("POST", f"http://127.0.0.1:{dash_port}/api/license/activate-kva", {"kva": kva}, dh)
        check("Dashboard ativa com KVA usando keyring embutido (sem env)", st == 200 and active.get("state") == "ACTIVE" and active.get("valid") is True and active.get("max_installations") == 1 and active.get("key_id") == key_id, str(active)[:240])
        # Exportação real de planilha com licença KVA ativa
        st, hdrs, xlsx = http("POST", f"http://127.0.0.1:{dash_port}/api/export/workbook", {"format": "xlsx", "data_mode": "empty"}, dh, raw=True)
        check("Exportação XLSX real funciona com licença KVA ativa", st == 200 and xlsx[:2] == b"PK" and "KORVETLIA-SUITE.xlsx" in (hdrs.get("Content-Disposition") or hdrs.get("content-disposition") or ""), f"st={st} len={len(xlsx)}")
        st, hdrs, ods = http("POST", f"http://127.0.0.1:{dash_port}/api/export/workbook", {"format": "ods", "data_mode": "empty"}, dh, raw=True)
        check("Exportação ODS real funciona com licença KVA ativa", st == 200 and ods[:2] == b"PK", f"st={st} len={len(ods)}")
        # Reinício real do Dashboard: licença/KVA deve persistir em disco (novo token de processo)
        dash_proc.terminate(); dash_proc.wait(timeout=5)
        dash_proc = subprocess.Popen([args.dashboard_bin, "--port", str(dash_port), "--no-open", "--data-dir", dash1],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        wait_up(f"http://127.0.0.1:{dash_port}/api/health")
        html_r = urllib.request.urlopen(f"http://127.0.0.1:{dash_port}/", timeout=10).read().decode()
        token_r = re.search(r'name="korvetlia-token" content="([^"]+)"', html_r).group(1)
        dh = {"X-Korvetlia-Token": token_r}
        st, _, persisted = http("GET", f"http://127.0.0.1:{dash_port}/api/license/status", headers=dh)
        check("Licença KVA persiste após reinício real do Dashboard",
              st == 200 and persisted.get("state") == "ACTIVE" and persisted.get("valid") is True
              and persisted.get("key_id") == key_id, str(persisted)[:220])
        # Cota: segunda instalação solicita e LM bloqueia
        dash2_port = free_port()
        p2 = subprocess.Popen([args.dashboard_bin, "--port", str(dash2_port), "--no-open", "--data-dir", dash2],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        try:
            wait_up(f"http://127.0.0.1:{dash2_port}/api/health")
            html2 = urllib.request.urlopen(f"http://127.0.0.1:{dash2_port}/", timeout=10).read().decode()
            tok2 = re.search(r'name="korvetlia-token" content="([^"]+)"', html2).group(1)
            dh2 = {"X-Korvetlia-Token": tok2}
            # KVA copiada para outro dispositivo é rejeitada
            st, _, reuse = http("POST", f"http://127.0.0.1:{dash2_port}/api/license/activate-kva", {"kva": kva}, dh2)
            check("KVA reutilizada em outro dispositivo é rejeitada", st == 422 and (reuse.get("details") or {}).get("code") == "NO_INSTALLATION", str(reuse)[:200])
            st, _, krq2 = http("POST", f"http://127.0.0.1:{dash2_port}/api/license/request", {"serial": serial["serial"]}, dh2)
            st, _, imp2 = http("POST", f"{lm}/api/installation-requests/import", {"content": krq2["request"]}, lm_hdr)
            st, _, over = http("POST", f"{lm}/api/installation-requests/{imp2['request_id']}/issue", {}, lm_hdr)
            check("Cota finita bloqueia 2ª instalação (mesmo serial KVS2)", st == 409 and "cota" in json.dumps(over).lower(), f"st={st} {str(over)[:180]}")
            # KVA da 1ª instalação (com nova instalação local) falha
            st, _, reuse2 = http("POST", f"http://127.0.0.1:{dash2_port}/api/license/activate-kva", {"kva": kva}, dh2)
            check("KVA reutilizada após KVR local é rejeitada (WRONG_INSTALLATION)", st == 422 and (reuse2.get("details") or {}).get("code") == "WRONG_INSTALLATION", str(reuse2)[:200])
            # Revoga no LM, exporta KRL, importa no Dashboard 1 -> REVOKED
            st, _, rev = http("POST", f"{lm}/api/authorizations/{issued['authorization_id']}/revoke", {"reason": "troca de equipamento (e2e)"}, lm_hdr)
            check("LM revoga KVA", st == 200 and rev["status"] == "REVOKED", str(rev)[:160])
            st, _, krl = http("GET", f"{lm}/api/revocations/export", headers=lm_hdr, raw=True)
            krl_text = krl.decode() if isinstance(krl, bytes) else json.dumps(krl)
            st, _, krl_res = http("POST", f"http://127.0.0.1:{dash_port}/api/license/import-revocation-list", {"content": krl_text}, dh)
            check("Dashboard importa KRL assinada e aplica revogação offline", st == 200 and krl_res.get("license_state") == "REVOKED", str(krl_res)[:200])
            st, _, st_rev = http("GET", f"http://127.0.0.1:{dash_port}/api/license/status", headers=dh)
            check("Status final REVOKED após KRL", st_rev.get("state") == "REVOKED" and st_rev.get("valid") is False, str(st_rev)[:200])
            # Exportação bloqueada após revogação
            st, _, denied = http("POST", f"http://127.0.0.1:{dash_port}/api/export/workbook", {"format": "xlsx", "data_mode": "empty"}, dh)
            check("Exportação bloqueada após revogação", st == 403 and (denied.get("details") or {}).get("code") == "LICENSE_REQUIRED", str(denied)[:160])
        finally:
            p2.terminate()
    finally:
        dash_proc.terminate(); lm_proc.terminate()
        for p in (dash_proc, lm_proc):
            try: p.wait(timeout=5)
            except Exception: p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    failed = checks.count(False)
    print(f"\n{len(checks)-failed}/{len(checks)} verificações E2E produção OK")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
