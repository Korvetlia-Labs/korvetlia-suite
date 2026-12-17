"""Emissor administrativo de licencas Korvetlia (ferramenta PRIVADA do emissor).

Fora dos instaladores comerciais. Uso tipico:

  # Inspecionar uma solicitacao de ativacao (.req) recebida do cliente
  python scripts/issuer.py inspect-request cliente.req

  # Emitir a partir da solicitacao (chave emissora EXPLICITA, fora do repo)
  python scripts/issuer.py issue --from-req cliente.req \
      --licensee-ref "Cliente Exemplo LTDA" --edition pro \
      --features crm,erp,templates --maintenance-until 2027-12-31 \
      --key-file /segredo/fora/do/repo/prod.pem --key-id prod-xxxx \
      --out cliente.lic

  # Transferir para outra instalacao (nova .req do cliente)
  python scripts/issuer.py transfer --license cliente.lic --to-req novo.req \
      --key-file /segredo/prod.pem --key-id prod-xxxx \
      --reason "troca de equipamento" --out cliente-novo.lic

  # Historico (ledger JSONL do emissor; padrao ~/.korvetlia-issuer/ledger.jsonl)
  python scripts/issuer.py list

Regras de seguranca:
  - A chave privada e EXPLICITA (--key-file ou env). Nunca e descoberta
    automaticamente a partir do repositorio.
  - Se a chave informada for a de DESENVOLVIMENTO, o emissor avisa em voz
    alta (nao usar para clientes).
  - `--test-key` gera chave efemera em memoria (somente testes/demonstracao;
    a saida e marcada no ledger como mode=test).
  - O ledger nunca contem segredos: apenas ids, key_id, datas e referencias.
"""

import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.infrastructure.licensing import (  # noqa: E402
    DEV_FINGERPRINT_SHA256,
    fingerprint_of_public,
    issue_license_v2,
    verify_activation_receipt,
    verify_activation_request,
    verify_license,
)


def _load_private(pem_bytes: bytes):
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    return load_pem_private_key(pem_bytes, password=None)


def _load_signing_key(args):
    """Retorna (chave, key_id, modo). Exige escolha explicita."""
    if getattr(args, "test_key", False):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        priv = Ed25519PrivateKey.generate()
        return priv, "test-ephemeral", "test"
    pem = os.environ.get("KORVETLIA_ISSUER_KEY_PEM", "").encode()
    if getattr(args, "key_file", ""):
        pem = Path(args.key_file).read_bytes()
    elif not pem:
        # Padrao externo protegido (chave de desenvolvedor fora do workspace).
        default_path = Path(os.environ.get(
            "KORVETLIA_DEV_KEY_PATH",
            str(Path.home() / ".config" / "korvetlia" / "keys" / "dev_private.pem")))
        if default_path.exists():
            pem = default_path.read_bytes()
    if not pem:
        raise SystemExit(
            "Informe --key-file (fora do repo) ou KORVETLIA_ISSUER_KEY_PEM, "
            "ou --test-key para chave efemera de demonstracao.")
    priv = _load_private(pem)
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    import base64
    fp = fingerprint_of_public(base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode())
    if fp == DEV_FINGERPRINT_SHA256:
        print("AVISO: a chave informada eh a de DESENVOLVIMENTO "
              f"({fp[:16]}...). Nao distribui-la a clientes comerciais.",
              file=sys.stderr)
    key_id = getattr(args, "key_id", "") or f"issuer-{fp[:16]}"
    return priv, key_id, "operator"


def _ledger_path(args) -> Path:
    p = Path(getattr(args, "ledger", "")
             or os.environ.get("KORVETLIA_ISSUER_LEDGER", "")
             or Path.home() / ".korvetlia-issuer" / "ledger.jsonl")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _ledger(args, event: dict) -> None:
    event = {"at": datetime.now(UTC).isoformat(timespec="seconds"), **event}
    with open(_ledger_path(args), "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def _read_req(path: str) -> dict:
    req = json.loads(Path(path).read_text(encoding="utf-8"))
    if not verify_activation_request(req):
        raise SystemExit(f"Solicitacao invalida (assinatura): {path}")
    return req


def cmd_issue(args) -> int:
    priv, key_id, mode = _load_signing_key(args)
    device_pub, device_id = "", ""
    if args.from_req:
        req = _read_req(args.from_req)
        device_pub = str(req.get("device_public_key", ""))
        device_id = str(req.get("device_id", ""))
    lic = issue_license_v2(
        licensee_reference=args.licensee_ref,
        licensee_id=args.licensee_id or "",
        edition=args.edition,
        features=[f.strip() for f in (args.features or "").split(",") if f.strip()],
        device_public_key=device_pub, device_id=device_id,
        license_type=args.license_type, expires_at=args.expires_at or "",
        maintenance_until=args.maintenance_until or "",
        key_id=key_id, private_key=priv,
        license_id=args.license_id or "")
    Path(args.out).write_text(json.dumps(lic, indent=2, ensure_ascii=False),
                              encoding="utf-8")
    _ledger(args, {"event": "issued", "mode": mode, "key_id": key_id,
                   "license_id": lic["license_id"],
                   "licensee_reference": lic["licensee_reference"],
                   "edition": lic["edition"],
                   "device_id": device_id or "(manual)"})
    print(f"licenca emitida: {args.out} (id={lic['license_id']}, key_id={key_id}, modo={mode})")
    return 0


def cmd_inspect_request(args) -> int:
    req = _read_req(args.request)
    print(json.dumps({k: v for k, v in req.items() if k != "signature"},
                     indent=2, ensure_ascii=False))
    print(f"assinatura: {'valida' if verify_activation_request(req) else 'INVALIDA'}")
    return 0


def cmd_inspect_license(args) -> int:
    lic = json.loads(Path(args.license).read_text(encoding="utf-8"))
    result = verify_license(lic)
    resumo = {k: lic.get(k) for k in (
        "format", "license_id", "product_id", "licensee_reference",
        "edition", "features", "license_type", "issued_at", "valid_from",
        "expires_at", "maintenance_until", "key_id", "device_id")}
    print(json.dumps(resumo, indent=2, ensure_ascii=False))
    print(f"verificacao: {result['status']} — {result.get('reason','')}")
    return 0


def cmd_transfer(args) -> int:
    old = json.loads(Path(args.license).read_text(encoding="utf-8"))
    req = _read_req(args.to_req)
    priv, key_id, mode = _load_signing_key(args)
    lic = issue_license_v2(
        licensee_reference=str(old.get("licensee_reference") or old.get("licensee") or ""),
        licensee_id=str(old.get("licensee_id") or ""),
        edition=str(old.get("edition") or "base"),
        features=list(old.get("features") or []),
        device_public_key=str(req.get("device_public_key", "")),
        device_id=str(req.get("device_id", "")),
        license_type=str(old.get("license_type") or "perpetual"),
        expires_at=str(old.get("expires_at") or ""),
        maintenance_until=str(old.get("maintenance_until") or ""),
        key_id=key_id, private_key=priv,
        transfer_from=str(old.get("license_id", "")))
    Path(args.out).write_text(json.dumps(lic, indent=2, ensure_ascii=False),
                              encoding="utf-8")
    _ledger(args, {"event": "transferred", "mode": mode, "key_id": key_id,
                   "from_license_id": old.get("license_id"),
                   "new_license_id": lic["license_id"],
                   "reason": args.reason or "",
                   "device_id": req.get("device_id", "")})
    print(f"transferencia emitida: {args.out} (nova id={lic['license_id']})")
    return 0


def cmd_keygen(args) -> int:
    """Gera par Ed25519 de PRODUÇÃO fora do repositório e imprime só a pública.

    A chave privada é gravada com permissão 600 no caminho informado; nunca
    dentro do repositório. O proprietário deve guardá-la em cofre e fazer
    backup off-line.
    """
    import base64

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (
        Encoding,
        NoEncryption,
        PrivateFormat,
        PublicFormat,
    )

    out = Path(args.out).expanduser().resolve()
    repo = ROOT.resolve()
    try:
        out.relative_to(repo)
        print("Recusado: a chave privada nao pode ficar dentro do repositorio.",
              file=sys.stderr)
        return 2
    except ValueError:
        pass
    if out.exists() and not args.force:
        print("Arquivo ja existe; use --force para sobrescrever.", file=sys.stderr)
        return 2

    priv = Ed25519PrivateKey.generate()
    pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    out.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, pem)
    finally:
        os.close(fd)
    os.chmod(out, 0o600)

    pub_b64 = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode("ascii")
    fp = fingerprint_of_public(pub_b64)
    key_id = args.key_id or f"prod-{fp[:16]}"
    entrada = {
        "key_id": key_id,
        "purpose": "production",
        "environment": "production",
        "status": "active",
        "public_key_b64": pub_b64,
        "not_before": datetime.now(UTC).date().isoformat(),
        "not_after": "",
    }
    print(f"Chave privada gravada em: {out} (permissao 600)")
    print("Guarde-a em cofre e faca backup off-line. NUNCA versione esta chave.")
    print(f"key_id: {key_id}")
    print(f"fingerprint_sha256: {fp}")
    print("Entrada para TRUSTED_KEYS em app/infrastructure/licensing.py "
          "(somente a chave publica):")
    print(json.dumps(entrada, indent=4))
    return 0


def cmd_list(args) -> int:
    p = _ledger_path(args)
    if not p.exists():
        print("(ledger vazio)")
        return 0
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            print(line)
    return 0


def _eventos(args) -> list[dict]:
    p = _ledger_path(args)
    if not p.exists():
        return []
    eventos = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            eventos.append(json.loads(line))
    return eventos


def cmd_import_activation(args) -> int:
    recibo = json.loads(Path(args.receipt).read_text(encoding="utf-8"))
    if not verify_activation_receipt(recibo):
        print("Recibo invalido: assinatura nao confere ou formato desconhecido.",
              file=sys.stderr)
        return 2
    lic_id = str(recibo.get("license_id", ""))
    dev = str(recibo.get("device_id", ""))
    if not lic_id or not dev:
        print("Recibo sem license_id/device_id.", file=sys.stderr)
        return 2
    for ev in _eventos(args):
        if (ev.get("event") == "activated" and ev.get("license_id") == lic_id
                and ev.get("device_id") == dev):
            print(f"ativacao ja registrada: {lic_id} em {dev}")
            return 0
    _ledger(args, {"event": "activated", "license_id": lic_id,
                   "device_id": dev,
                   "device_public_key": recibo.get("device_public_key", ""),
                   "licensee_reference": recibo.get("licensee_reference", ""),
                   "activated_at": recibo.get("activated_at", "")})
    print(f"ativacao registrada: {lic_id} em {dev}")
    return 0


def cmd_activations(args) -> int:
    ativacoes: dict[str, dict[str, dict]] = {}
    revogadas: dict[str, str] = {}
    for ev in _eventos(args):
        if ev.get("event") == "activated":
            ativacoes.setdefault(ev["license_id"], {})[ev.get("device_id", "?")] = ev
        elif ev.get("event") == "revoked":
            revogadas[ev["license_id"]] = ev.get("reason", "")
    if not ativacoes:
        print("(nenhuma ativacao registrada)")
        return 0
    for lic_id, devices in sorted(ativacoes.items()):
        motivo = revogadas.get(lic_id)
        estado = f"REVOGADA ({motivo})" if motivo else "ativa"
        print(f"{lic_id}: {estado} | {len(devices)} dispositivo(s)")
        for dev, ev in sorted(devices.items()):
            print(f"  - {dev}  desde {ev.get('activated_at', '?')}  "
                  f"({ev.get('licensee_reference', '')})")
    return 0


def cmd_revoke(args) -> int:
    _ledger(args, {"event": "revoked", "license_id": args.license_id,
                   "reason": args.reason or ""})
    print(f"revogacao registrada no ledger: {args.license_id}")
    print("Nota: a revogacao offline vale quando a licenca for reemitida/"
          "atualizada; instalacoes antigas desconectadas nao sao notificadas.")
    return 0


def cmd_backup_ledger(args) -> int:
    import hashlib
    p = _ledger_path(args)
    if not p.exists():
        print("Ledger inexistente; nada a copiar.", file=sys.stderr)
        return 2
    destino = Path(args.out)
    destino.parent.mkdir(parents=True, exist_ok=True)
    dados = p.read_bytes()
    destino.write_bytes(dados)
    sha = hashlib.sha256(dados).hexdigest()
    Path(str(destino) + ".sha256").write_text(f"{sha}  {destino.name}\n",
                                             encoding="utf-8")
    print(f"backup do ledger: {destino} (sha256={sha[:16]}...)")
    return 0


def cmd_restore_ledger(args) -> int:
    import hashlib
    origem = Path(args.backup)
    soma = Path(str(origem) + ".sha256")
    if not origem.exists() or not soma.exists():
        print("Backup ou checksum ausente.", file=sys.stderr)
        return 2
    esperado = soma.read_text(encoding="utf-8").split()[0]
    real = hashlib.sha256(origem.read_bytes()).hexdigest()
    if esperado != real:
        print("Checksum do backup nao confere; restauracao recusada.",
              file=sys.stderr)
        return 2
    destino = Path(args.ledger)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(origem.read_bytes())
    print(f"ledger restaurado: {destino}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emissor administrativo Korvetlia")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_issue = sub.add_parser("issue", help="Emitir licenca (.lic)")
    p_issue.add_argument("--from-req", default="")
    p_issue.add_argument("--licensee-ref", required=True)
    p_issue.add_argument("--licensee-id", default="")
    p_issue.add_argument("--edition", default="base")
    p_issue.add_argument("--features", default="crm,erp")
    p_issue.add_argument("--license-type", default="perpetual",
                         choices=["perpetual", "temporary"])
    p_issue.add_argument("--expires-at", default="")
    p_issue.add_argument("--maintenance-until", default="")
    p_issue.add_argument("--license-id", default="")
    p_issue.add_argument("--key-file", default="")
    p_issue.add_argument("--key-id", default="")
    p_issue.add_argument("--test-key", action="store_true")
    p_issue.add_argument("--ledger", default="")
    p_issue.add_argument("--out", required=True)
    p_issue.set_defaults(fn=cmd_issue)

    p_req = sub.add_parser("inspect-request")
    p_req.add_argument("request")
    p_req.set_defaults(fn=cmd_inspect_request)

    p_lic = sub.add_parser("inspect-license")
    p_lic.add_argument("license")
    p_lic.set_defaults(fn=cmd_inspect_license)

    p_tr = sub.add_parser("transfer", help="Reemitir para outra instalacao (.req)")
    p_tr.add_argument("--license", required=True)
    p_tr.add_argument("--to-req", required=True)
    p_tr.add_argument("--reason", default="")
    p_tr.add_argument("--key-file", default="")
    p_tr.add_argument("--key-id", default="")
    p_tr.add_argument("--test-key", action="store_true")
    p_tr.add_argument("--ledger", default="")
    p_tr.add_argument("--out", required=True)
    p_tr.set_defaults(fn=cmd_transfer)

    p_list = sub.add_parser("list", help="Listar historico (ledger)")
    p_list.add_argument("--ledger", default="")
    p_list.set_defaults(fn=cmd_list)

    p_key = sub.add_parser("keygen",
                           help="Gerar par Ed25519 de producao FORA do repositorio")
    p_key.add_argument("--out", required=True,
                       help="Caminho da chave privada (fora do repositorio)")
    p_key.add_argument("--key-id", default="")
    p_key.add_argument("--force", action="store_true")
    p_key.set_defaults(fn=cmd_keygen)

    p_imp = sub.add_parser("import-activation",
                          help="Registrar recibo de ativacao no ledger")
    p_imp.add_argument("--receipt", required=True)
    p_imp.add_argument("--ledger", default="")
    p_imp.set_defaults(fn=cmd_import_activation)

    p_act = sub.add_parser("activations",
                          help="Consultar ativacoes por licenca/dispositivo")
    p_act.add_argument("--ledger", default="")
    p_act.set_defaults(fn=cmd_activations)

    p_rev = sub.add_parser("revoke", help="Registrar revogacao no ledger")
    p_rev.add_argument("--license-id", required=True)
    p_rev.add_argument("--reason", default="")
    p_rev.add_argument("--ledger", default="")
    p_rev.set_defaults(fn=cmd_revoke)

    p_bkp = sub.add_parser("backup-ledger", help="Backup do ledger + checksum")
    p_bkp.add_argument("--ledger", default="")
    p_bkp.add_argument("--out", required=True)
    p_bkp.set_defaults(fn=cmd_backup_ledger)

    p_res = sub.add_parser("restore-ledger", help="Restaurar ledger de backup")
    p_res.add_argument("--backup", required=True)
    p_res.add_argument("--ledger", required=True)
    p_res.set_defaults(fn=cmd_restore_ledger)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
