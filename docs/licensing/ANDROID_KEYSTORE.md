# Android Keystore — Proteção da Identidade da Instalação

Adaptador: `AndroidKeystoreStorage` em `app/infrastructure/secure_storage.py`.

## Estratégia (envelope encryption)

O Android Keystore **não** gera/assina Ed25519 diretamente de forma
portátil em todas as versões; por isso usamos criptografia de envelope:

1. A identidade Ed25519 da instalação é gerada em Python (`cryptography`),
   como nas demais plataformas — o formato da licença não muda.
2. Uma chave **AES-256-GCM** é gerada pelo `KeyGenerator` do
   `AndroidKeyStore` (alias `korvetlia-identity-envelope-key`, nunca exportada).
3. O material privado Ed25519 (PEM) é criptografado com essa chave
   (IV+AES-GCM) e gravado **somente como ciphertext base64** no
   `filesDir` privado do app (`korvetlia-secrets/<conta>.enc`).
4. A descriptografia acontece em memória, somente ao assinar `.req`/usar
   a identidade. O plaintext nunca é gravado em disco.
5. Corrupção/perda da chave → `SecureStorageUnavailable` (falha fechada;
   recuperação por reemissão — ver `TRANSFER_AND_RECOVERY.md`).

Requisitos: Android API 24+ (minapi do spec), Pyjnius (recipe incluída no
spec), Keystore disponível (padrão desde o Android 4.3+ para AES-GCM;
hardware-backed quando o aparelho oferece — **não afirmamos** hardware
onde não há).

## Validação

- Lógica de envelope testada off-device (`_AesGcmEnvelopeProvider` fake):
  round-trip, persistência entre instâncias, detecção de corrupção e de
  chave errada (`tests/licensing/test_secure_storage_mobile.py`).
- No CI Android: APK sobe no emulador (`am start` + PID vivo). O exercício
  do Keystore real dentro do emulador (abrir a tela de licenciamento) não
  é automatizado — limitação registrada, não declarada como validada em
  aparelho físico.
