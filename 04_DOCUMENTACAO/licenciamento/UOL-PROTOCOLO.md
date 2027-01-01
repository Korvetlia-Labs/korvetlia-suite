# CONTRATO TÉCNICO UOL — UNIVERSAL OFFLINE LICENSING

> **Nota de referência:** o arquivo `00_REFERENCIAS/LICENCIAMENTO/UOL-ESPECIFICACAO-REFERENCIA.txt`
> não foi fornecido no ambiente. Este contrato consolida os requisitos explícitos do
> prompt mestre e do adendo. Nenhuma alegação de conformidade com um documento externo
> ausente deve ser feita. A ausência está registrada em `PENDENCIAS-REFERENCIA.md`.

## 1. Princípios

- Offline First: nenhuma operação essencial depende de rede, servidor, API ou nuvem.
- Uma compra = uma licença = uma licença do titular com autorizações KVA individuais por instalação = os dispositivos do titular autorizados por KVA individual, até o limite finito e configurável de instalações da licença, em Windows, Linux, macOS, Android e iOS/iPadOS; licença individual, não compartilhável/revendável/sublicenciável.
- `device_fingerprint = "*"` com `fingerprint_algorithm = "uol-any-device-v1"` identifica licença do titular sem vínculo obrigatório a um Computer ID. Licenças legadas `uol-hw-v1` continuam aceitas e não bloqueiam outros dispositivos.
- Licença comercial oficial: **vitalícia, sem prazo de expiração, mediante pagamento único**, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.** O campo técnico `expires_at` e o estado `EXPIRED` permanecem no protocolo por compatibilidade/legado e testes, não sendo utilizados para limitar novas licenças comerciais.
- O Computer ID local (`uol-hw-v1`) é informativo/suporte; a ativação é offline por Ed25519 e não depende de autorização por dispositivo.
- Chave privada Ed25519 nunca é embarcada no workbook, no Agent, no instalador do cliente
  ou em repositório Git. Apenas chaves públicas confiáveis são distribuídas ao Agent.
- Apenas chaves de desenvolvimento são usadas em testes automatizados; nunca uma chave de produção.

## 2. Criptografia

- Assinatura: **Ed25519** sobre o JSON canônico do payload.
- Integridade: **SHA-256** do JSON canônico do payload (`payload_sha256`, hex minúsculo).
- Canonicalização (`uol-canon-v1`): JSON UTF-8 sem espaços, chaves de objeto ordenadas
  lexicograficamente por code point, arrays preservando ordem, strings com escapes JSON
  mínimos (`\"`, `\\`, `\b`, `\f`, `\n`, `\r`, `\t`, `\u00XX` para demais controles),
  caracteres não-ASCII emitidos como UTF-8 literal, sem barra final. Números inteiros sem
  `.0`. Implementar em `uol-protocol::canonical` e cobrir com vetores de teste fixos.
- `key_id`: `"key_" + primeiros 16 hex de SHA-256(public_key_bytes_32)`.
- Base64 padrão (com padding) para chaves/assinaturas/ciphertext.
- Segredos em memória devem usar `zeroize` quando razoável; nunca logar chaves ou senhas.

## 3. Formatos de arquivo (JSON UTF-8)

### 3.1 `.uolreq` — solicitação de ativação
```json
{
  "format": "uol-request",
  "version": 1,
  "request_id": "REQ-<uuid-v4>",
  "created_at": "2026-12-29T12:00:00Z",
  "product_id": "korvetlia-suite",
  "product_version": "1.0.0",
  "customer": {"name": "Nome do Titular", "email": "titular@exemplo.com"},
  "device": {"fingerprint": "<64 hex>", "algorithm": "uol-hw-v1", "platform": "linux"},
  "nonce": "<32 hex aleatórios>",
  "request_sha256": "<sha256 do JSON canônico sem este campo>"
}
```
- Não é assinado. O admin valida formato, hash, duplicidade por `request_id` e por
  `(product_id, device.fingerprint)` com solicitação aberta, e consistência do fingerprint.

### 3.2 `.uollic` — licença assinada
```json
{
  "format": "uol-license",
  "version": 1,
  "payload": {
    "license_id": "LIC-XXXXXXXXXXXX",
    "product_id": "korvetlia-suite",
    "product_name": "KORVETLIA SUITE",
    "holder": {"name": "...", "email": "..."},
    "device_fingerprint": "*",
    "fingerprint_algorithm": "uol-any-device-v1",
    "license_type": "PERPETUAL",
    "issued_at": "2026-12-29T12:00:00Z",
    "expires_at": null,
    "status": "ACTIVE",
    "activation_id": "ACT-<uuid>",
    "seat": 1,
    "features": ["suite"],
    "key_id": "key_<16hex>",
    "issued_by": "KORVETLIA SUITE LICENSE MANAGER"
  },
  "payload_sha256": "<sha256(canonical(payload))>",
  "signature": {"alg": "Ed25519", "key_id": "key_<16hex>", "value": "<base64 64 bytes>"}
}
```
- A assinatura cobre exatamente `canonical(payload)` (bytes UTF-8).
- `key_id` do payload e da assinatura devem coincidir e corresponder à chave pública confiável.
- O Verifier deve rejeitar: assinatura inválida/adulterada, `payload_sha256` divergente,
  chave desconhecida, chave revogada, produto diferente do solicitado (o campo de fingerprint não restringe mais a ativação a um único dispositivo)
  do dispositivo, algoritmo de fingerprint desconhecido, `license_type` inválido,
  `seat != 1`, status diferente de `ACTIVE`, expiração vencida (`EXPIRED`), campos ausentes,
  format/version inválidos.

### 3.3 `.uolstate` — estado local de ativação
Armazenado no diretório de dados do Agent (por padrão `~/.local/share/korvetlia/uol/state/`
no Linux; `%APPDATA%\Korvetlia\UOL\state\` no Windows; `~/Library/Application Support/Korvetlia/UOL/state/`
no macOS), com permissão restrita quando possível. Um arquivo por produto: `<product_id>.uolstate`.
```json
{
  "format": "uol-state",
  "version": 1,
  "product_id": "korvetlia-suite",
  "license_id": "LIC-...",
  "activation_id": "ACT-...",
  "device_fingerprint": "<64 hex>",
  "activated_at": "2026-12-29T12:00:00Z",
  "last_verified_at": "2026-12-29T12:00:00Z",
  "license": { "...licença completa original..." }
}
```
- `status` sempre revalida a licença embutida (assinatura + dispositivo + expiração) a cada execução.

### 3.4 `.uolbackup` — backup administrativo criptografado
```json
{
  "format": "uol-backup",
  "version": 1,
  "created_at": "2026-12-29T12:00:00Z",
  "kdf": {"alg": "argon2id", "salt": "<base64 16 bytes>", "m_cost_kib": 19456, "t_cost": 2, "p_cost": 1},
  "cipher": {"alg": "chacha20poly1305", "nonce": "<base64 12 bytes>"},
  "ciphertext": "<base64>",
  "manifest": {"schema_version": 1, "db_sha256": "<hex do SQLite em claro>", "licenses": 0, "customers": 0, "keys": 0},
  "manifest_sha256": "<sha256 do JSON canônico de manifest>"
}
```
- O conteúdo em claro é o arquivo SQLite completo (checkpoint do WAL antes do backup).
- Restauração: decriptar com senha, verificar manifest, `PRAGMA integrity_check`, substituir
  apenas após validação, preservando o banco anterior com sufixo `.pre-restore-<timestamp>`.

### 3.5 `.uolreport` — relatório exportado
```json
{
  "format": "uol-report",
  "version": 1,
  "generated_at": "2026-12-29T12:00:00Z",
  "report_type": "licenses",
  "generated_by": "KORVETLIA SUITE LICENSE MANAGER",
  "rows": [],
  "row_count": 0,
  "content_sha256": "<sha256 do JSON canônico de rows>"
}
```

## 4. Estados da licença
`PENDING`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `REPLACED`, `EXPIRED`, `CANCELLED`.
Transições administrativas permitidas (todas registradas em `license_events`):
- PENDING → ACTIVE (ativação) | CANCELLED
- ACTIVE → SUSPENDED | REVOKED | REPLACED (substituição) | CANCELLED | EXPIRED (tempo)
- SUSPENDED → ACTIVE (reativação) | REVOKED | REPLACED | CANCELLED
- REVOKED / REPLACED / EXPIRED / CANCELLED são terminais para o mesmo `license_id`
  (exceto EXPIRED em licença legada/temporária de teste; não permitir extensão — emitir nova licença quando cabível).

## 5. Fingerprint `uol-hw-v1`

- Componentes: identificador de máquina do SO + UUID do produto (DMI/SMBIOS quando disponível)
  + plataforma (`linux`/`windows`/`macos`). **Nunca usar IP ou MAC.**
- Linux: `/etc/machine-id` (fallback `/var/lib/dbus/machine-id`); `/sys/class/dmi/id/product_uuid`.
- Windows: `HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid` via `reg query`; UUID via
  PowerShell CIM `Win32_ComputerSystemProduct.UUID`.
- macOS: `ioreg -rd1 -c IOPlatformExpertDevice` para `IOPlatformUUID`.
- Fallback determinístico quando componente ausente: cadeia vazia marcada, com aviso de
  menor entropia; nunca usar hostname mutável como âncora principal.
- Bytes canônicos: `b"uol-hw-v1\n" + "platform=" + platform + "\n" + "machine_id=" + machine_id_trim + "\n" + "product_uuid=" + uuid_trim + "\n"`.
- Resultado: SHA-256 hex minúsculo (64 chars). Implementar via função pura testável
  `fingerprint_from_components(platform, machine_id, product_uuid)`.
- Mineração de dados: apenas o hash é persistido; identificadores brutos não saem do processo.

## 6. UOL Agent — CLI (contrato consumido pelos adaptadores)

Binário: `uol-agent`. Saída legível por máquina em JSON; `status --format kv` emite pares
`CHAVE=valor` (uma linha por par) para macros de planilha. Códigos de saída: 0 sucesso;
2 licença inválida/não ativada; 3 erro de uso; 4 erro de I/O; 5 erro de hardware/criptografia.

Comandos:
- `uol-agent request --product <id> [--product-version <v>] --name <titular> --email <email> --out <arquivo.uolreq> [--store <dir>]`
- `uol-agent activate <arquivo.uollic> --product <id> [--store <dir>] [--keyring <arquivo.json>]`
- `uol-agent status --product <id> [--json | --format kv|text] [--store <dir>] [--keyring <arquivo.json>]`
- `uol-agent inspect <arquivo.uollic> [--json] [--keyring <arquivo.json>]`
- `uol-agent report --product <id> --out <arquivo.uolreport> [--store <dir>] [--keyring <arquivo.json>]`
- `uol-agent fingerprint [--json]`
- `uol-agent version`

`status --json` (formato estável):
```json
{
  "state": "ACTIVE|NOT_ACTIVATED|INVALID|EXPIRED|SUSPENDED|REVOKED|REPLACED|CANCELLED|WRONG_DEVICE|UNKNOWN_KEY|ERROR",
  "valid": true,
  "product_id": "korvetlia-suite",
  "license_id": "LIC-...",
  "holder_name": "Nome",
  "holder_email": "email",
  "expires_at": null,
  "key_id": "key_...",
  "device_fingerprint": "<64 hex>",
  "message": "Licença ativa e válida neste dispositivo.",
  "checked_at": "2026-12-29T12:00:00Z"
}
```
`status --format kv` emite as chaves: `LIC_ESTADO`, `LIC_VALIDO` (`SIM`/`NAO`),
`LIC_PRODUTO`, `LIC_ID`, `LIC_TITULAR`, `LIC_EMAIL`, `LIC_VALIDADE` (`PERPETUA` ou ISO),
`LIC_CHAVE`, `LIC_DISPOSITIVO`, `LIC_MENSAGEM`, `LIC_VERIFICADO_EM`.

Chaveiro confiável (`--keyring` ou embutido no build): JSON
```json
{"format":"uol-keyring","version":1,"keys":[{"key_id":"key_...","alg":"Ed25519","public_key":"<base64 32 bytes>","status":"ACTIVE|RETIRED|REVOKED"}]}
```
- `RETIRED` continua validando licenças antigas (vitalícias/legadas sem expiração); `REVOKED` rejeita.
- O Agent de produção usará keyring embutido no build a partir de arquivo gitignored
  (`UOL_TRUSTED_KEYS`); o repositório não contém chave pública de produção obrigatória.
  Em desenvolvimento/testes, `--keyring` aponta para o keyring de desenvolvimento.

## 7. Banco administrativo SQLite

Tabelas mínimas: `administrators`, `customers`, `products`, `signing_keys`,
`activation_requests`, `licenses`, `activations`, `support_cases`, `license_events`,
`audit_log`, `settings`. Chaves estrangeiras ativas (`PRAGMA foreign_keys=ON`),
`journal_mode=WAL`, índices em FKs/status/datas, `UNIQUE` em e-mails, IDs, `key_id`,
e índice único parcial garantindo no máximo uma ativação `ACTIVE` por licença:
`CREATE UNIQUE INDEX uq_activation_active ON activations(license_id) WHERE status='ACTIVE';`
Histórico nunca é apagado; eventos e auditoria são append-only.

## 8. Senhas e chaves

- Senha administrativa: Argon2id (sal 16 bytes) ou PBKDF2-HMAC-SHA256 ≥ 310k iterações;
  nunca armazenar em claro. Sessões por token aleatório em memória/cookie HttpOnly SameSite=Strict.
- Chave privada de assinatura: gerada pelo License Manager, armazenada cifrada
  (ChaCha20-Poly1305 com chave derivada por Argon2id da senha/segredo de proteção) em
  arquivo de chave fora do repositório OU campo BLOB cifrado no banco (nunca em claro).
  O teste usa chaves de desenvolvimento efêmeras em diretórios temporários.
- O License Manager (repositório privado) é o único componente que manipula chaves privadas.
- Backup `.uolbackup` sempre criptografado.

## 9. Limites offline (documentar no produto e no site)

- Suspensão/revogação não se propaga automaticamente a um cliente offline; passa a valer
  quando uma nova licença/lista assinada é importada ou quando o arquivo de licença é reemitido.
- Arquivos de planilha sem macros/adaptadores exibem apenas o painel informativo de licença;
  não há verificação criptográfica nesse ambiente (modo compatibilidade).
- Aplicativos móveis não executam o UOL Agent nem os adaptadores; a ativação deve ocorrer
  em desktop suportado (Windows/Linux) e o arquivo pode ser usado em modo compatibilidade.
- O mecanismo é dissuasório/técnico, não impede cópia do arquivo nem substitui DRM robusto.
