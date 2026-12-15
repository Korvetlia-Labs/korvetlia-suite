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


class _AesGcmEnvelopeProvider:
    """Provedor de envelope testavel: AES-GCM com chave em memoria (testes).

    Em producao Android o provedor real eh o Android Keystore (a chave AES
    nunca sai do hardware-backed store quando disponivel).
    """

    def __init__(self, key_bytes: bytes):
        if len(key_bytes) != 32:
            raise ValueError("chave AES deve ter 32 bytes (AES-256)")
        self._key = key_bytes

    def encrypt(self, data: bytes) -> bytes:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        import secrets as _secrets
        nonce = _secrets.token_bytes(12)
        return nonce + AESGCM(self._key).encrypt(nonce, data, None)

    def decrypt(self, payload: bytes) -> bytes:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        try:
            return AESGCM(self._key).decrypt(payload[:12], payload[12:], None)
        except Exception as e:
            raise SecureStorageUnavailable(
                "falha ao descriptografar (chave ausente/corrompido)") from e


class _AndroidKeystoreProvider:
    """Chave AES-GCM no Android Keystore via Pyjnius (nunca exportada)."""

    ALIAS = "korvetlia-identity-envelope-key"

    def _key(self, autoclass, mode: int, iv: bytes | None = None):
        KeyGenerator = autoclass("javax.crypto.KeyGenerator")
        spec_builder = autoclass("android.security.keystore.KeyGenParameterSpec$Builder")
        Cipher = autoclass("javax.crypto.Cipher")
        PURPOSE_ENCRYPT = 1
        PURPOSE_DECRYPT = 2
        spec = (spec_builder(self.ALIAS, PURPOSE_ENCRYPT | PURPOSE_DECRYPT)
                .setBlockModes(autoclass("android.security.keystore.KeyProperties").BLOCK_MODE_GCM)
                .setEncryptionPaddings(autoclass("android.security.keystore.KeyProperties").ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build())
        kg = KeyGenerator.getInstance("AES", "AndroidKeyStore")
        kg.init(spec)
        cipher = Cipher.getInstance("AES/GCM/NoPadding")
        return cipher, kg.generateKey(), Cipher

    def encrypt(self, data: bytes) -> bytes:
        from jnius import autoclass
        Cipher = autoclass("javax.crypto.Cipher")
        cipher, key, _ = self._key(autoclass, Cipher.ENCRYPT_MODE)
        cipher.init(Cipher.ENCRYPT_MODE, key)
        iv = bytes(cipher.getIV())
        ct = bytes(cipher.doFinal(data))
        return iv + ct

    def decrypt(self, payload: bytes) -> bytes:
        from jnius import autoclass
        Cipher = autoclass("javax.crypto.Cipher")
        GCMParameterSpec = autoclass("javax.crypto.spec.GCMParameterSpec")
        KeyStore = autoclass("java.security.KeyStore")
        store = KeyStore.getInstance("AndroidKeyStore")
        store.load(None)
        key = store.getKey(self.ALIAS, None)
        if key is None:
            raise SecureStorageUnavailable("chave do Android Keystore ausente")
        # IVs gerados pelo AndroidKeyStore para GCM tem 12 bytes.
        iv, ct = payload[:12], payload[12:]
        cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(128, iv))
        return bytes(cipher.doFinal(ct))


class AndroidKeystoreStorage:
    """Android: material Ed25519 criptografado (envelope AES-GCM/Keystore).

    Grava somente ciphertext (base64) no filesDir privado do app.
    A chave AES fica no Android Keystore (hardware-backed quando disponivel;
    nao afirmamos hardware em aparelhos sem suporte).
    """

    def __init__(self, files_dir=None, *, _provider=None):
        self._provider = _provider or _AndroidKeystoreProvider()
        if files_dir is None:
            files_dir = self._default_files_dir()
        self.dir = Path(files_dir) / "korvetlia-secrets"
        self.dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _default_files_dir() -> str:
        from jnius import autoclass
        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        if activity is None:
            raise SecureStorageUnavailable("PythonActivity indisponivel")
        return str(activity.getFilesDir().getAbsolutePath())

    def _path(self, name: str) -> Path:
        safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
        return self.dir / f"{safe}.enc"

    def set_secret(self, name: str, value: str) -> None:
        import base64
        payload = self._provider.encrypt(value.encode("utf-8"))
        self._path(name).write_text(base64.b64encode(payload).decode(), encoding="utf-8")

    def get_secret(self, name: str) -> str | None:
        import base64
        p = self._path(name)
        if not p.exists():
            return None
        try:
            payload = base64.b64decode(p.read_text(encoding="utf-8"))
            return self._provider.decrypt(payload).decode("utf-8")
        except SecureStorageUnavailable:
            raise
        except Exception as e:
            raise SecureStorageUnavailable(
                "identidade Android ilegiveis/corrompida") from e

    def delete_secret(self, name: str) -> None:
        self._path(name).unlink(missing_ok=True)


class _SecItemError(Exception):
    def __init__(self, status: int):
        self.status = status
        super().__init__(f"SecItem status {status}")


class _CtypesSecItemBackend:
    """SecItemAdd/CopyMatching/Delete via ctypes (libSecurity/CoreFoundation)."""

    ERR_NOT_FOUND = -25300
    ERR_DUPLICATE = -25299

    def _libs(self):
        import ctypes
        sec = ctypes.CDLL("/usr/lib/libSecurity.dylib")
        cf = ctypes.CDLL(
            "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        return sec, cf

    def _cfstr(self, cf, value: str):
        import ctypes
        cf.CFStringCreateWithCString.restype = ctypes.c_void_p
        cf.CFStringCreateWithCString.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
        return cf.CFStringCreateWithCString(None, value.encode(), 0x08000100)

    def _query(self, cf, account: str, accessible: str, data: bytes | None):
        import ctypes
        cf.CFDictionaryCreateMutable.restype = ctypes.c_void_p
        cf.CFDictionaryCreateMutable.argtypes = [
            ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]
        cf.CFDictionarySetValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
        q = cf.CFDictionaryCreateMutable(None, 0, None, None)

        def set_kv(k, v):
            cf.CFDictionarySetValue(q, self._cfstr(cf, k), v)

        set_kv("class", self._cfstr(cf, "genp"))
        set_kv("acct", self._cfstr(cf, account))
        set_kv("svce", self._cfstr(cf, IosKeychainStorage.SERVICE))
        if accessible:
            set_kv("pdmn", self._cfstr(cf, accessible))
        if data is not None:
            cf.CFDataCreate.restype = ctypes.c_void_p
            cf.CFDataCreate.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long]
            set_kv("v_Data", cf.CFDataCreate(None, data, len(data)))
        return q

    def add(self, account: str, accessible: str, data: bytes) -> None:
        import ctypes
        sec, cf = self._libs()
        sec.SecItemAdd.restype = ctypes.c_int
        sec.SecItemAdd.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        status = sec.SecItemAdd(self._query(cf, account, accessible, data), None)
        if status != 0:
            raise _SecItemError(status)

    def copy(self, account: str, accessible: str) -> bytes | None:
        import ctypes
        sec, cf = self._libs()
        sec.SecItemCopyMatching.restype = ctypes.c_int
        sec.SecItemCopyMatching.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
        q = self._query(cf, account, accessible, None)
        cf.CFDictionarySetValue(q, self._cfstr(cf, "r_Data"), _cf_bool(cf, True))
        result = ctypes.c_void_p()
        status = sec.SecItemCopyMatching(q, ctypes.byref(result))
        if status == self.ERR_NOT_FOUND:
            return None
        if status != 0:
            raise _SecItemError(status)
        cf.CFDataGetBytePtr.restype = ctypes.c_char_p
        cf.CFDataGetBytePtr.argtypes = [ctypes.c_void_p]
        cf.CFDataGetLength.restype = ctypes.c_long
        cf.CFDataGetLength.argtypes = [ctypes.c_void_p]
        ptr = cf.CFDataGetBytePtr(result)
        return ctypes.string_at(ptr, cf.CFDataGetLength(result))

    def delete(self, account: str, accessible: str) -> None:
        import ctypes
        sec, cf = self._libs()
        sec.SecItemDelete.restype = ctypes.c_int
        sec.SecItemDelete.argtypes = [ctypes.c_void_p]
        sec.SecItemDelete(self._query(cf, account, accessible, None))


def _cf_bool(cf, value: bool):
    """Singleton kCFBooleanTrue/False do CoreFoundation (via handle da lib)."""
    import ctypes
    name = "kCFBooleanTrue" if value else "kCFBooleanFalse"
    handle = ctypes.c_void_p.in_dll(cf, name)
    return ctypes.cast(handle, ctypes.c_void_p)


class IosKeychainStorage:
    """iOS Keychain: item generico protegido (WhenUnlockedThisDeviceOnly).

    O material Ed25519 fica SOMENTE como item do Keychain (nunca arquivo),
    sem sincronizacao iCloud (classe ThisDeviceOnly). Backend real eh
    SecItem via ctypes; logica testavel com backend falso.
    """

    SERVICE = "korvetlia-suite"
    # Valor de kSecAttrAccessibleWhenUnlockedThisDeviceOnly (SecItem.h).
    ACCESSIBLE = "ckau"

    def __init__(self, _backend=None):
        self._backend = _backend  # None => ctypes na primeira utilizacao

    def _be(self):
        if self._backend is None:
            self._backend = _CtypesSecItemBackend()
        return self._backend

    def set_secret(self, name: str, value: str) -> None:
        be = self._be()
        data = value.encode("utf-8")
        try:
            be.add(name, self.ACCESSIBLE, data)
        except _SecItemError as e:
            if e.status == getattr(be, "ERR_DUPLICATE", -25299):
                be.delete(name, self.ACCESSIBLE)
                be.add(name, self.ACCESSIBLE, data)
            else:
                raise SecureStorageUnavailable(
                    f"Keychain add falhou (status {e.status})") from e
        except SecureStorageUnavailable:
            raise
        except Exception as e:
            raise SecureStorageUnavailable(f"Keychain indisponivel: {e}") from e

    def get_secret(self, name: str) -> str | None:
        be = self._be()
        try:
            data = be.copy(name, self.ACCESSIBLE)
        except _SecItemError as e:
            if e.status == getattr(be, "ERR_NOT_FOUND", -25300):
                return None
            raise SecureStorageUnavailable(
                f"Keychain copy falhou (status {e.status})") from e
        except SecureStorageUnavailable:
            raise
        except Exception as e:
            raise SecureStorageUnavailable(f"Keychain indisponivel: {e}") from e
        return data.decode("utf-8") if data is not None else None

    def delete_secret(self, name: str) -> None:
        try:
            self._be().delete(name, self.ACCESSIBLE)
        except Exception:
            pass


def _platform_name() -> str:
    try:
        from kivy.utils import platform as kivy_platform

        return kivy_platform
    except Exception:
        return "android" if sys.platform.startswith("android") else sys.platform


def get_default_storage():
    """Melhor adaptador disponivel; erro explicito se nenhum for seguro.

    Plataformas moveis vem primeiro (keyring desktop nao se aplica la):
    Android -> envelope AES-GCM com chave do Android Keystore;
    iOS -> item do Keychain via SecItem (ctypes).
    """
    plat = _platform_name()
    if plat == "android":
        return AndroidKeystoreStorage()
    if plat == "ios":
        return IosKeychainStorage()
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
