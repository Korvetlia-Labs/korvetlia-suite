#!/usr/bin/env python3
"""Valida a capability Tauri que corrige o erro ACL do seletor nativo.

Causa-raiz do erro `plugin:dialog|save not allowed by ACL`: a janela principal
carrega a UI do servidor local em http://127.0.0.1:<porta> via WebviewUrl::External,
ou seja, uma origem remota para o Tauri 2. Sem `remote.urls` e sem `local:false`
a capability não se aplica a essa origem, bloqueando dialog|save/open e fs.
"""
import json
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
cap = json.loads((root / "desktop/src-tauri/capabilities/default.json").read_text(encoding="utf-8"))
conf = json.loads((root / "desktop/src-tauri/tauri.conf.json").read_text(encoding="utf-8"))
lib_rs = (root / "desktop/src-tauri/src/lib.rs").read_text(encoding="utf-8")
errors = []
if "main" not in cap.get("windows", []):
    errors.append("capability não cobre a janela 'main'")
if 'WebviewWindowBuilder::new(app, "main"' not in lib_rs:
    errors.append("janela principal não usa label 'main'")
if cap.get("local") is not False:
    errors.append("capability deve declarar local:false (UI servida por http://127.0.0.1)")
urls = (cap.get("remote") or {}).get("urls") or []
for expected in ("http://127.0.0.1:*", "http://localhost:*"):
    if expected not in urls:
        errors.append(f"remote.urls sem '{expected}'")
perms = set(cap.get("permissions", []))
for required in (
    "core:default",
    "dialog:default",
    "dialog:allow-open",
    "dialog:allow-save",
    "fs:default",
    "fs:allow-read-file",
    "fs:allow-write-file",
):
    if required not in perms:
        errors.append(f"permissão ausente: {required}")
if not isinstance(conf.get("app", {}).get("security", {}), dict):
    errors.append("tauri.conf.json inválido")
if errors:
    print("ACL inválida:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("ACL OK: origem remota local (127.0.0.1/localhost) + dialog:allow-save/open + fs read/write na janela main.")
