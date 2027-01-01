# Licenciamento offline KVS2 → KVR → KVA (Dashboard 0.6.0)

> **Política comercial (2027-01-01):** a licença do Korvetlia Suite é do titular, mediante pagamento único, com atualizações gratuitas do mesmo produto. Cada licença possui um **limite finito e configurável de instalações autorizadas simultaneamente** (padrão 1; 1 a 100, definido explicitamente pelo administrador). A licença continua individual e não pode ser compartilhada, revendida ou sublicenciada. A planilha completa ODS/XLSX/PDF está incluída na mesma licença e não exige segunda ativação.

## 1. Princípio

O serial comercial **KVS2** identifica a licença e a cota, mas **não ativa sozinho**. A ativação exige uma **autorização KVA individual**, assinada com Ed25519 pelo License Manager para uma instalação específica. Copiar o serial ou uma KVA para outro dispositivo não contorna a cota.

- **KVS** (formato `KVS2.<payload_b64url>.<assinatura_b64url>`): licença comercial assinada pela chave ativa do License Manager (license_id, produto, titular, modalidade, expiração, recursos, `max_installations`, emissão, `key_id`).
- **KVR** (`kvr-installation-request` v2, JSON `.kvr`): solicitação gerada pelo Dashboard, assinada pela chave Ed25519 da instalação. Contém `request_id`, `installation_id` (16 bytes de SHA-256 da chave pública da instalação), chave pública, hardware (plataforma, fingerprint `uol-hw-v1`, SHA-256 de machine-id/product-uuid), `license_id`, SHA-256 do serial, nonce, versão.
- **KVA** (`kva-authorization` v2, JSON `.kva`): autorização individual assinada pelo License Manager, vinculada a `installation_id`, chave pública da instalação, hardware, licença, produto, titular, recursos, limite de instalações, expiração e `authorization_id` `KVA-<uuid>`.
- **KRL** (`kvr-revocation-list-file` v2): lista assinada de autorizações revogadas e licenças suspensas/revogadas/canceladas/substituídas, com `sequence` monotônica.

## 2. Fluxo obrigatório

1. **Dashboard** gera a identidade exclusiva da instalação em `<data-dir>/license/installation.json` (semente Ed25519 de 32 bytes, chave pública, `installation_id`; diretório 0700 e arquivo 0600 no Unix).
2. Cliente informa o **serial KVS2** obtido no License Manager (`Licenças → Detalhes → Serial KVS2`) e clica em **GERAR SOLICITAÇÃO KVR** (`POST /api/license/request`).
3. O Dashboard valida a assinatura KVS2 contra o keyring embutido, produto `korvetlia-suite`, modalidade/expiração e gera o `.kvr`. O serial não é incluído no KVR nem persistido.
4. Administrador importa o `.kvr` no License Manager (`Autorizações KVA → Importar KVR`). O LM valida a autoassinatura da instalação, a licença (deve estar `ACTIVE` e não expirada), o produto, duplicidade e o limite de instalações.
5. Ao aprovar/emitir (`POST /api/installation-requests/{id}/issue`), o LM executa uma transação SQLite `IMMEDIATE`: revalida a solicitação e a licença, bloqueia instalação já autorizada, conta autorizações `ACTIVE` contra `max_installations`, assina a KVA com a chave ativa e registra autorização, evento e auditoria atomicamente. Falha na cota não consome cota nem altera a solicitação.
6. Administrador entrega o arquivo `.kva` ao cliente (arquivo, mídia ou texto). Cliente importa no Dashboard (`POST /api/license/activate-kva`).
7. O Dashboard valida localmente: estrutura/hash, assinatura Ed25519 contra o keyring público embutido, `key_id` conhecido/não revogado, `product_id == korvetlia-suite`, licença e recursos, modalidade/expiração, `installation_id` e chave pública iguais aos locais, hardware (fingerprint exato ou tolerância controlada), revogação na KRL local e integridade do vínculo local.
8. A ativação é gravada em `<data-dir>/license/activation.json` (0600) com a KVA, `kva_sha256` e assinatura de vínculo pela chave da instalação. **O serial comercial não é armazenado.**

## 3. Controles implementados

- **Limite finito:** coluna `licenses.max_installations` (default 1; CHECK 1..100); emissão bloqueada ao atingir a cota (`409`); redução abaixo das autorizações ativas é bloqueada por validação e trigger SQLite.
- **Uma autorização por instalação:** índice único parcial `uq_auth_active_installation` e `uq_auth_active_license_installation`; reemitir para a mesma instalação ativa exige revogar antes.
- **Reutilização:** KVA em outra instalação falha (`WRONG_INSTALLATION`); sem identidade local falha (`NO_INSTALLATION`); fingerprint/hardware divergente falha (`WRONG_DEVICE`).
- **Tolerância de hardware:** exige mesma plataforma e fingerprint exato **ou** ao menos um dos componentes (machine-id ou product-uuid) igual ao emitido — cobre troca legítima de um componente e rejeita outro computador. Em mobile, a identidade é um ID aleatório persistido no sandbox (sem IMEI/MAC/Android ID/IDFA/IDFV).
- **Atomicidade e integridade:** transação imediata na emissão; triggers append-only em eventos/auditoria; unique/FKs; backup `.uolbackup` criptografado cobre todo o banco; restauração valida senha, hash, `PRAGMA integrity_check`, tabelas obrigatórias por versão e contagens, preservando o banco anterior.
- **Revogação e transferência (offline):** administrador revoga a KVA (`REVOKED`, libera cota), emite nova KVA para novo KVR e exporta a KRL assinada; cliente importa a KRL no Dashboard (`POST /api/license/import-revocation-list`). O Dashboard rejeita sequência anterior (rollback) e mesma sequência com conteúdo diferente. Revogar/suspender/cancelar licença também revoga autorizações ativas e inclui a licença na KRL.
- **Rotação e política de confiança (0.6.0):** o keyring embutido é idêntico ao exportado pelo License Manager 1.2.0 e contém: `key_995abcc12b90699f` **ACTIVE** (nova chave do ambiente operacional reinicializado; assina KVS2/KVA/KRL; privada cifrada no LM), `key_e4b04fd4247805e9` **REVOKED** (rejeitada pelo Dashboard), `key_3214d5173b4664b9` **RETIRED** (chave ativa anterior, privada inacessível após a reinicialização sem senha antiga; somente verificação histórica) e `key_0d4fd685edbeda4f` **RETIRED** (âncora pública histórica do Dashboard 0.5.0; sem chave privada). Uniformidade obrigatória: `keyring export` do LM = `shared/dashboard/kva-keyring.json`. KVS1 é rejeitado explicitamente (`LEGACY_FORMAT`).
- **Migração:** licenças existentes do LM são preservadas na migração SQLite v2 e recebem `max_installations=1` (explicitamente finito; editável). Ativações antigas `activation.json` (KVS1) não são aceitas (`INVALID`); o cliente gera novo KVR e recebe KVA.

## 4. Limites reais da segurança offline

- **Sem revogação instantânea:** um dispositivo sem internet só aplica revogação após receber e importar uma KRL mais recente. Não há servidor, telemetria ou validação remota.
- **Administrador local:** quem controla o computador pode editar arquivos locais, relaxar o relógio ou substituir o binário. A assinatura Ed25519 impede forjar KVS2/KVA/KRL, alterar cota ou transformar uma KVA em licença universal sem a chave privada administrativa. Não é proteção inviolável contra root/admin local.
- **Clonagem:** a KVA é vinculada à chave Ed25519 da instalação e ao hardware. Clonar o disco inteiro (incluindo `installation.json` e `activation.json`) preserva a identidade; a tolerância de hardware reduz, mas não elimina, esse risco. Guardar a chave privada da instalação no armazenamento seguro do SO é uma evolução futura.
- **Perda do dispositivo/reinstalação:** gera nova identidade local; exige novo KVR + nova KVA (o administrador revoga a anterior se necessário).
- **Chaves:** o Dashboard contém apenas chaves públicas. A chave privada fica cifrada (Argon2id + ChaCha20-Poly1305) no banco do License Manager; revogar uma chave exige nova release do Dashboard (keyring embutido).

## 5. Endpoints do Dashboard

| Método | Rota | Função |
|---|---|---|
| GET | `/api/license/status` | Status revalidado da KVA local, KRL, hardware e expiração |
| GET | `/api/license/device` | Computer ID e metadados `uol-hw-v1` |
| GET | `/api/license/installation` | Identidade pública da instalação (sem semente) |
| GET | `/api/license/keyring` | Chaves públicas embutidas/carregadas (sem segredos) |
| POST | `/api/license/request` | `{ "serial": "KVS2..." }` → valida KVS2 e gera KVR |
| POST | `/api/license/activate-kva` | `{ "kva": "<json KVA>" }` → valida e grava ativação |
| POST | `/api/license/import-revocation-list` | `{ "content": "<json KRL>" }` → valida e importa KRL |
| POST | `/api/license/activate-serial` | Removido: retorna 422 `LEGACY_FLOW_REMOVED` |

## 6. Testes e evidências

- `tests/kva_activation.rs` (8 testes): fluxo completo, KVS2 inválido/adulterado/produto/chave desconhecida/revogada/expirado, KVS1 legado, KVA adulterada/chave desconhecida/outro produto/outra instalação/hardware divergente, KRL/rollback/licença revogada, corrupção local/recuperação/reinstalação, migração legada, preview de KVA sem gravar, keyring embutido com política ACTIVE/REVOKED/RETIRED e ausência de material privado.
- Testes unitários em `src-tauri/src/kva.rs`: canonicalização, tolerância de hardware (1 componente alterado permitido; 2 rejeitado; sem componentes exige fingerprint exato), validadores e keyring.
- `scripts/e2e_lm_dashboard.py`: E2E real License Manager ↔ Dashboard com banco operacional copiado e **keyring embutido** (sem `KORVETLIA_KVA_KEYRING`); verifica a política ACTIVE/REVOKED/RETIRED.
- Testes unitários em `kva.rs` (6): assinatura ACTIVE/RETIRED aceita, REVOKED/desconhecida rejeitada, assinatura inválida/tamanho errado, parser rejeita JSON/algoritmo/tamanho/key_id inválidos, `keyring_info` sem segredos.
- `scripts/smoke.sh`: 69 verificações de API (incluindo formatos XLSX/ODS/PDF, CSV/JSON, erros e KRL) e 25 telas reais em Chrome headless.
- `scripts/verify_acl.py`: valida a capability Tauri que corrige o erro de ACL do seletor nativo (origem remota local + `dialog:allow-save/open` + `fs` leitura/escrita).


## 7. Ativação guiada e ajuda (0.6.0)

- Fluxo: **Boas-vindas → Obter licença → Identificação/solicitação KVR → Importar KVA → Conferir e ativar → Concluído**, com progresso, Voltar/Avançar e opção para quem já possui a KVA.
- `POST /api/license/preview-kva` valida a assinatura/instalação/hardware e devolve resumo (produto, titular, licença, modalidade, validade, cota, recursos) **sem gravar** a ativação; a gravação só ocorre em `POST /api/license/activate-kva`.
- Erros exibem explicação simples, causa provável, orientação e código técnico (ex.: `UNKNOWN_KEY`: o aplicativo não reconhece a chave que assinou; atualize o app ou fale com o suporte).
- Minha Licença mostra estado, titular, validade, pagamento, atualizações, cota e guia de uso; IDs técnicos ficam em “Detalhes técnicos para suporte”.
- Ajuda integrada pesquisável com solução de problemas e glossário (KVS2/KVR/KVA/KRL/cota).
- O reset operacional é feito no License Manager 1.2.0; o Dashboard apenas consome os novos artefatos emitidos após o reset.
