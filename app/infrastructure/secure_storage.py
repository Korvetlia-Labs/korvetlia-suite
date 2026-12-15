"""Armazenamento seguro de segredos por plataforma (secao 8 do licenciamento).

Ordem de tentativa em `get_default_storage()`:
  1. biblioteca `keyring` (se importavel: Windows Credential Locker,
     macOS Keychain, Linux Secret Service via backend do sistema);
  2. CLI do sistema (Linux `secret-tool`; macOS `security`);
  3. erro explicito — NUNCA salvar chave privada em texto puro silenciosamente.

Modo alternativo de DESENVOLVIMENTO (documentado, nao seguro): somente com
`KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1`, arquivo 0600 no app-data
(`FileSecureStorage`). Os testes usam `MemorySecureStorage`.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path


class SecureStorageUnavailable(RuntimeError):
    """Nenhum armazenamento seguro disponivel; nada foi gravado."""


class MemorySecureStorage:
    """Adaptador em memoria (testes e sessoes efemeras)."""

    def __init__(self):
        self._data: dict[str, str] = {}

    def set_secret(self, name: str, value: str) -> None:
        self._data[name] = value

    def get_secret(self, name: str) -> str | None:
        return self._data.get(name)

    def delete_secret(self, name: str) -> None:
        self._data.pop(name, None)


class FileSecureStorage:
    """DEV-ONLY: arquivo 0600. Exige opt-in explicito (env ou flag)."""

    def __init__(self, data_dir: str | Path, *, allow_insecure_dev: bool = False):
        if not allow_insecure_dev and os.environ.get(
                "KORVETLIA_ALLOW_INSECURE_DEV_STORAGE") != "1":
            raise SecureStorageUnavailable(
                "FileSecureStorage eh modo de desenvolvimento inseguro; "
                "defina KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1 ou use o "
                "armazenamento seguro do sistema (keyring/secret-tool/security).")
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
        return self.data_dir / f".secret-{safe}"

    def set_secret(self, name: str, value: str) -> None:
        p = self._path(name)
        p.write_text(value, encoding="utf-8")
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass

    def get_secret(self, name: str) -> str | None:
        p = self._path(name)
        return p.read_text(encoding="utf-8") if p.exists() else None

    def delete_secret(self, name: str) -> None:
        self._path(name).unlink(missing_ok=True)


class KeyringStorage:
    """Delega a biblioteca opcional `keyring` (Credential Locker/Keychain/Secret Service)."""

    SERVICE = "korvetlia-suite"

    def __init__(self):
        import keyring  # opcional; import tardio de proposito
        self._keyring = keyring

    def set_secret(self, name: str, value: str) -> None:
        self._keyring.set_password(self.SERVICE, name, value)

    def get_secret(self, name: str) -> str | None:
        return self._keyring.get_password(self.SERVICE, name)

    def delete_secret(self, name: str) -> None:
        self._keyring.delete_password(self.SERVICE, name)


class SecretToolStorage:
    """Linux Secret Service via `secret-tool` (libsecret)."""

    SERVICE = "korvetlia-suite"

    def _available(self) -> bool:
        return shutil.which("secret-tool") is not None

    def set_secret(self, name: str, value: str) -> None:
        if not self._available():
            raise SecureStorageUnavailable("secret-tool nao encontrado (libsecret).")
        proc = subprocess.run(
            ["secret-tool", "store", "--label=Korvetlia Suite",
             "service", self.SERVICE, "account", name],
            input=value, capture_output=True, text=True, timeout=30)
        if proc.returncode != 0:
            raise SecureStorageUnavailable(
                f"secret-tool store falhou: {proc.stderr.strip()[:200]}")

    def get_secret(self, name: str) -> str | None:
        if not self._available():
            return None
        proc = subprocess.run(
            ["secret-tool", "lookup", "service", self.SERVICE, "account", name],
            capture_output=True, text=True, timeout=30)
        return proc.stdout if proc.returncode == 0 else None

    def delete_secret(self, name: str) -> None:
        if self._available():
            subprocess.run(
                ["secret-tool", "clear", "service", self.SERVICE, "account", name],
                capture_output=True, timeout=30)


class MacOSKeychainStorage:
    """macOS Keychain via CLI `security`."""

    SERVICE = "korvetlia-suite"

    def set_secret(self, name: str, value: str) -> None:
        proc = subprocess.run(
            ["security", "add-generic-password", "-U", "-a", name,
             "-s", self.SERVICE, "-w", value],
            capture_output=True, text=True, timeout=30)
        if proc.returncode != 0:
            raise SecureStorageUnavailable(
                f"security add-generic-password falhou: {proc.stderr.strip()[:200]}")

    def get_secret(self, name: str) -> str | None:
        proc = subprocess.run(
            ["security", "find-generic-password", "-a", name,
             "-s", self.SERVICE, "-w"],
            capture_output=True, text=True, timeout=30)
        return proc.stdout.rstrip("\n") if proc.returncode == 0 else None

    def delete_secret(self, name: str) -> None:
        subprocess.run(
            ["security", "delete-generic-password", "-a", name, "-s", self.SERVICE],
            capture_output=True, timeout=30)


def get_default_storage():
    """Melhor adaptador disponivel; erro explicito se nenhum for seguro."""
    try:
        return KeyringStorage()
    except Exception:
        pass
    if sys.platform.startswith("linux"):
        storage = SecretToolStorage()
        if storage._available():
            return storage
    elif sys.platform == "darwin":
        return MacOSKeychainStorage()
    raise SecureStorageUnavailable(
        "Nenhum armazenamento seguro disponivel (keyring/secret-tool nao "
        "encontrados). A chave privada da instalacao NAO foi salva em texto "
        "puro. Em desenvolvimento, defina "
        "KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1 e use FileSecureStorage "
        "explicitamente (modo documentado como inseguro).")
