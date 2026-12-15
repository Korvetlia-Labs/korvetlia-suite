"""Adaptadores moveis de armazenamento seguro (logica com backends falsos).

O envelope AES-GCM e a logica SecItem sao testados aqui; o hardware-backed
Keystore/Keychain reais so existem nos aparelhos (ver docs/licensing/).
"""

import base64
import os

import pytest

from app.infrastructure import secure_storage as ss


class FakeSecItemBackend:
    ERR_NOT_FOUND = -25300
    ERR_DUPLICATE = -25299

    def __init__(self):
        self.items: dict[str, bytes] = {}
        self.accessible_seen: list[str] = []

    def add(self, account, accessible, data):
        self.accessible_seen.append(accessible)
        if account in self.items:
            raise ss._SecItemError(self.ERR_DUPLICATE)
        self.items[account] = data

    def copy(self, account, accessible):
        self.accessible_seen.append(accessible)
        if account not in self.items:
            return None
        return self.items[account]

    def delete(self, account, accessible):
        self.items.pop(account, None)


def test_ios_keychain_roundtrip_with_fake_backend():
    storage = ss.IosKeychainStorage(_backend=FakeSecItemBackend())
    assert storage.get_secret("conta") is None
    storage.set_secret("conta", "segredo-ios")
    assert storage.get_secret("conta") == "segredo-ios"
    # sobrescrita exercita o caminho duplicate -> delete+add
    storage.set_secret("conta", "segredo-novo")
    assert storage.get_secret("conta") == "segredo-novo"
    # classe de acessibilidade ThisDeviceOnly em todas as chamadas
    assert set(storage._backend.accessible_seen) == {ss.IosKeychainStorage.ACCESSIBLE}
    storage.delete_secret("conta")
    assert storage.get_secret("conta") is None


def test_ios_keychain_error_mapping():
    class BrokenBackend(FakeSecItemBackend):
        def copy(self, account, accessible):
            raise ss._SecItemError(-25308)  # erro generico do Keychain

    storage = ss.IosKeychainStorage(_backend=BrokenBackend())
    with pytest.raises(ss.SecureStorageUnavailable):
        storage.get_secret("conta")


def test_android_envelope_roundtrip_and_persistence(tmp_path):
    key = os.urandom(32)
    store1 = ss.AndroidKeystoreStorage(
        tmp_path, _provider=ss._AesGcmEnvelopeProvider(key))
    assert store1.get_secret("identidade") is None
    store1.set_secret("identidade", "material-ed25519-secreto")
    # somente ciphertext base64 em disco (nunca o valor em claro)
    raw = (tmp_path / "korvetlia-secrets" / "identidade.enc").read_text()
    assert "material-ed25519" not in raw
    base64.b64decode(raw)  # formato valido
    # nova instancia (reinicializacao do app) com a mesma chave do Keystore
    store2 = ss.AndroidKeystoreStorage(
        tmp_path, _provider=ss._AesGcmEnvelopeProvider(key))
    assert store2.get_secret("identidade") == "material-ed25519-secreto"


def test_android_envelope_corruption_detected(tmp_path):
    key = os.urandom(32)
    store = ss.AndroidKeystoreStorage(
        tmp_path, _provider=ss._AesGcmEnvelopeProvider(key))
    store.set_secret("identidade", "valor")
    path = tmp_path / "korvetlia-secrets" / "identidade.enc"
    data = bytearray(base64.b64decode(path.read_text()))
    data[-1] ^= 0xFF  # corrompe o ciphertext
    path.write_text(base64.b64encode(bytes(data)).decode())
    with pytest.raises(ss.SecureStorageUnavailable):
        store.get_secret("identidade")


def test_android_wrong_key_fails_closed(tmp_path):
    store1 = ss.AndroidKeystoreStorage(
        tmp_path, _provider=ss._AesGcmEnvelopeProvider(os.urandom(32)))
    store1.set_secret("identidade", "valor")
    store2 = ss.AndroidKeystoreStorage(
        tmp_path, _provider=ss._AesGcmEnvelopeProvider(os.urandom(32)))
    with pytest.raises(ss.SecureStorageUnavailable):
        store2.get_secret("identidade")


def test_platform_detection_on_this_host():
    # Desktop Linux do CI/dev: nunca deve resolver para android/ios.
    plat = ss._platform_name()
    assert plat not in ("android", "ios")
