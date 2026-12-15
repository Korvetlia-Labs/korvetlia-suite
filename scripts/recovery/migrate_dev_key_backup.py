"""Recuperacao + migracao do backup da chave de desenvolvedor (operacao manual).

Uso PELO PROPRIETARIO, em terminal interativo local (nunca via CI/agente):

  python scripts/recovery/migrate_dev_key_backup.py

O que faz (nesta ordem):
  1. Pede a frase-passe com getpass (sem eco; exige TTY — aborta sem tocar
     em nada se nao houver terminal interativo).
  2. Descriptografa o backup legado (openssl enc AES-256-CBC/PBKDF2) EM
     MEMORIA e confere o fingerprint da chave recuperada.
  3. Gera backup v2 autenticado (AES-256-GCM + PBKDF2-HMAC-SHA256, 600k
     iteracoes, salt/nonce aleatorios) ao lado do legado.
  4. Verifica o v2 em memoria (fingerprint confere).
  5. Somente entao apaga BACKUP_PASSPHRASE.txt (texto puro) do disco.

Nada e impresso alem de status/fingerprint publico. Em caso de frase-passe
errada ou qualquer falha: nada e apagado nem sobrescrito.
Formato v2: b"KORBKP02" | iter(4B BE) | salt(16) | nonce(12) | ct+tag GCM.
"""

import getpass
import hashlib
import os
import secrets
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

EXPECTED_FINGERPRINT = (
    "a2f6b1e31a4419057675cab774d5112f3b4f0291f1635ab29d784a90d03ad39a")
KEYS_DIR = Path.home() / ".config" / "korvetlia" / "keys"
LEGACY = KEYS_DIR / "dev_private.pem.enc"
V2_PATH = KEYS_DIR / "dev_private.pem.enc.v2"
PASSPHRASE_FILE = KEYS_DIR / "BACKUP_PASSPHRASE.txt"
V2_MAGIC = b"KORBKP02"
V2_ITERATIONS = 600_000


def _pbkdf2(passphrase: bytes, salt: bytes, iterations: int, dklen: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", passphrase, salt, iterations, dklen)


def decrypt_legacy(data: bytes, passphrase: str,
                   iterations_list=(200_000, 10_000)) -> bytes:
    """Descriptografa formato openssl enc (Salted__ + salt + AES-256-CBC)."""
    if not data.startswith(b"Salted__"):
        raise ValueError("backup legado sem cabecalho Salted__")
    salt = data[8:16]
    ct = data[16:]
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    pw = passphrase.encode("utf-8")
    last_err = None
    for iterations in iterations_list:
        material = _pbkdf2(pw, salt, iterations, 48)
        key, iv = material[:32], material[32:48]
        try:
            dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
            padded = dec.update(ct) + dec.finalize()
            return _unpad(padded)
        except Exception as e:  # padding invalida: iteracao errada ou senha errada
            last_err = e
            continue
    raise ValueError(f"frase-passe incorreta ou backup corrompido ({last_err})")


def _unpad(padded: bytes) -> bytes:
    from cryptography.hazmat.primitives.padding import PKCS7
    unpadder = PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()


def encrypt_v2(plaintext_pem: bytes, passphrase: str) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(12)
    key = _pbkdf2(passphrase.encode("utf-8"), salt, V2_ITERATIONS, 32)
    ct = AESGCM(key).encrypt(nonce, plaintext_pem, None)
    return V2_MAGIC + struct.pack(">I", V2_ITERATIONS) + salt + nonce + ct


def decrypt_v2(data: bytes, passphrase: str) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if not data.startswith(V2_MAGIC):
        raise ValueError("backup v2 sem cabecalho esperado")
    off = len(V2_MAGIC)
    (iterations,) = struct.unpack(">I", data[off:off + 4])
    salt = data[off + 4:off + 20]
    nonce = data[off + 20:off + 32]
    ct = data[off + 32:]
    key = _pbkdf2(passphrase.encode("utf-8"), salt, iterations, 32)
    return AESGCM(key).decrypt(nonce, ct, None)  # InvalidTag se adulterado


def fingerprint_of_pem(pem_bytes: bytes) -> str:
    from cryptography.hazmat.primitives.serialization import (
        Encoding, PublicFormat, load_pem_private_key,
    )
    priv = load_pem_private_key(pem_bytes, password=None)
    raw = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    if not sys.stdin.isatty():
        print("ABORTADO: terminal interativo necessario (getpass/TTY). "
              "Nada foi lido, escrito ou apagado.", file=sys.stderr)
        return 2
    try:
        passphrase = getpass.getpass(
            "Frase-passe do backup da chave de desenvolvedor: ")
    except (EOFError, KeyboardInterrupt):
        print("ABORTADO pelo usuario. Nada foi alterado.", file=sys.stderr)
        return 2
    if not passphrase:
        print("ABORTADO: frase-passe vazia.", file=sys.stderr)
        return 2
    if not LEGACY.exists():
        print(f"ABORTADO: backup legado nao encontrado em {LEGACY}",
              file=sys.stderr)
        return 2
    try:
        pem = decrypt_legacy(LEGACY.read_bytes(), passphrase)
        fp = fingerprint_of_pem(pem)
        if fp != EXPECTED_FINGERPRINT:
            print("ABORTADO: fingerprint da chave recuperada nao confere. "
                  "Nada foi alterado.", file=sys.stderr)
            return 1
        v2 = encrypt_v2(pem, passphrase)
        if fingerprint_of_pem(decrypt_v2(v2, passphrase)) != EXPECTED_FINGERPRINT:
            print("ABORTADO: verificacao do backup v2 falhou. "
                  "Nada foi alterado.", file=sys.stderr)
            return 1
    except Exception as e:
        print(f"ABORTADO: {e} Nada foi alterado.", file=sys.stderr)
        return 1
    # ponto de nao retorno somado a verificacoes acima
    V2_PATH.write_bytes(v2)
    os.chmod(V2_PATH, 0o600)
    if PASSPHRASE_FILE.exists():
        PASSPHRASE_FILE.unlink()
    print(f"OK: backup v2 autenticado criado ({V2_PATH.name}); "
          f"fingerprint {fp[:12]}... confere; arquivo de frase-passe removido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
