"""Migracao do backup da chave: formato legado CBC -> v2 AES-GCM autenticado.

Usa chave/passphrase FALSAS geradas no teste. Nunca toca nos arquivos reais
em ~/.config/korvetlia/keys (paths redirecionados para tmp_path).
"""

import hashlib
import secrets

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7
from cryptography.hazmat.primitives.serialization import (
    Encoding, NoEncryption, PrivateFormat,
)

import scripts.recovery.migrate_dev_key_backup as mig


def _fake_pem() -> bytes:
    priv = Ed25519PrivateKey.generate()
    return priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())


def _legacy_encrypt(pem: bytes, passphrase: str, iterations: int = 200_000) -> bytes:
    """Produz o formato openssl enc (Salted__ + salt + AES-256-CBC/PBKDF2)."""
    salt = secrets.token_bytes(8)
    material = hashlib.pbkdf2_hmac(
        "sha256", passphrase.encode(), salt, iterations, 48)
    key, iv = material[:32], material[32:48]
    padder = PKCS7(128).padder()
    ct = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    return b"Salted__" + salt + ct.update(padder.update(pem) + padder.finalize()) \
        + ct.finalize()


def test_legacy_cbc_not_authenticated_but_v2_is():
    pem = _fake_pem()
    legacy = _legacy_encrypt(pem, "frase-falsa-teste")
    assert mig.decrypt_legacy(legacy, "frase-falsa-teste") == pem
    # CBC legado NAO autentica: com frase errada pode ate "decifrar" lixo
    # (padding valido por acaso). O correto eh nunca devolver o PEM original.
    try:
        errado = mig.decrypt_legacy(legacy, "frase-errada")
    except ValueError:
        pass
    else:
        assert errado != pem
    v2 = mig.encrypt_v2(pem, "frase-falsa-teste")
    assert mig.decrypt_v2(v2, "frase-falsa-teste") == pem
    # adulteracao no v2 (GCM) e detectada; no CBC legado, nao ha autenticacao
    bad = bytearray(v2)
    bad[-1] ^= 0xFF
    with pytest.raises(Exception):
        mig.decrypt_v2(bytes(bad), "frase-falsa-teste")


def test_full_migration_flow_on_fake_files(tmp_path, monkeypatch):
    pem = _fake_pem()
    keys = tmp_path / "keys"
    keys.mkdir()
    legacy = keys / "dev_private.pem.enc"
    legacy.write_bytes(_legacy_encrypt(pem, "pw-falso"))
    passphrase_file = keys / "BACKUP_PASSPHRASE.txt"
    passphrase_file.write_text("pw-falso\n")
    monkeypatch.setattr(mig, "KEYS_DIR", keys)
    monkeypatch.setattr(mig, "LEGACY", legacy)
    monkeypatch.setattr(mig, "V2_PATH", keys / "dev_private.pem.enc.v2")
    monkeypatch.setattr(mig, "PASSPHRASE_FILE", passphrase_file)
    monkeypatch.setattr(
        mig, "EXPECTED_FINGERPRINT", mig.fingerprint_of_pem(pem))

    class FakeStdin:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(mig.sys, "stdin", FakeStdin())
    monkeypatch.setattr(
        mig.getpass, "getpass", lambda prompt="": "pw-falso")
    assert mig.main() == 0
    assert (keys / "dev_private.pem.enc.v2").exists()
    assert not passphrase_file.exists()  # removido somente apos sucesso
    v2 = (keys / "dev_private.pem.enc.v2").read_bytes()
    assert mig.fingerprint_of_pem(mig.decrypt_v2(v2, "pw-falso")) == \
        mig.EXPECTED_FINGERPRINT


def test_main_aborts_without_tty_and_preserves_everything(tmp_path, monkeypatch):
    keys = tmp_path / "keys"
    keys.mkdir()
    passphrase_file = keys / "BACKUP_PASSPHRASE.txt"
    passphrase_file.write_text("nao-deve-ser-lida")
    monkeypatch.setattr(mig, "PASSPHRASE_FILE", passphrase_file)
    monkeypatch.setattr(mig, "LEGACY", keys / "dev_private.pem.enc")
    monkeypatch.setattr(mig, "V2_PATH", keys / "dev_private.pem.enc.v2")

    class NoTty:
        @staticmethod
        def isatty():
            return False

    monkeypatch.setattr(mig.sys, "stdin", NoTty())
    assert mig.main() == 2
    assert passphrase_file.exists()  # intacto: abort seguro
    assert not (keys / "dev_private.pem.enc.v2").exists()
