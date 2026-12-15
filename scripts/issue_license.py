"""Emissao de licenca comercial .lic assinada (Ed25519).

A chave privada NUNCA fica no repositorio. Informe via:
  --key-file <caminho_fora_do_repo>   ou   variavel KORVETLIA_LICENSE_PRIVATE_KEY_PEM
  ou padrao externo: $KORVETLIA_DEV_KEY_PATH (~/.config/korvetlia/keys/dev_private.pem)

Exemplo:
  python scripts/issue_license.py --licensee "Cliente Exemplo" \
      --device-id korvetlia-.... --features crm,erp,templates,kits \
      --expires 2027-12-31 --key-file /segredo/fora/do/repo.pem --out cliente.lic

Uso interno do emissor. Nao publicar chaves, licencas emitidas nem binarios
com credenciais embutidas.
"""

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.infrastructure.licensing import issue_license


def load_private(pem_bytes: bytes):
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    return load_pem_private_key(pem_bytes, password=None)


def main():
    ap = argparse.ArgumentParser(description="Emitir licenca Korvetlia .lic")
    ap.add_argument("--licensee", required=True)
    ap.add_argument("--device-id", required=True)
    ap.add_argument("--features", default="crm,erp,templates,kits")
    ap.add_argument("--expires", default="", help="ISO 8601 (vazio = sem expiracao)")
    ap.add_argument("--license-id", default="")
    ap.add_argument("--transfer-from", default="")
    ap.add_argument("--key-file", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    pem = os.environ.get("KORVETLIA_LICENSE_PRIVATE_KEY_PEM", "").encode()
    if args.key_file:
        pem = Path(args.key_file).read_bytes()
    elif not pem:
        default_path = Path(os.environ.get(
            "KORVETLIA_DEV_KEY_PATH",
            str(Path.home() / ".config" / "korvetlia" / "keys" / "dev_private.pem")))
        if default_path.exists():
            pem = default_path.read_bytes()
    if not pem:
        ap.error("Informe --key-file (fora do repo) ou KORVETLIA_LICENSE_PRIVATE_KEY_PEM.")
    lic = issue_license(
        licensee=args.licensee, device_id=args.device_id,
        features=[f.strip() for f in args.features.split(",") if f.strip()],
        expires_at=args.expires, license_id=args.license_id,
        private_key=load_private(pem), transfer_from=args.transfer_from)
    Path(args.out).write_text(json.dumps(lic, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"licenca emitida: {args.out} (id={lic['license_id']})")


if __name__ == "__main__":
    main()
