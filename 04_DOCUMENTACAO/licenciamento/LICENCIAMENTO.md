# LICENCIAMENTO — KORVETLIA SUITE (KVS2 → KVR → KVA)

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Visão geral

O Korvetlia Suite usa licenciamento proprietário **100% offline** em duas camadas:

| Camada | Componente | Função |
|---|---|---|
| Cliente | **Dashboard** (runtime Rust local + UI React + shell Tauri 2) | Gera solicitação KVR exclusiva da instalação, valida a autorização KVA com chave pública embutida e guarda a ativação local |
| Administrativo | **Korvetlia Suite License Manager** (Rust, SQLite, UI local 127.0.0.1) | Cadastra licenças/titulares, emite KVS2, importa KVR, controla cota e emite/revoga KVA, exporta KRL, faz backup e auditoria |

O License Manager **não** é distribuído ao cliente final. Chaves privadas nunca são incluídas no Dashboard, no produto ou em artefatos públicos.

## 2. Política de licença

- **Licença do titular, pagamento único, atualizações gratuitas do mesmo produto**, sem prazo de expiração. Modalidade temporária permanece no protocolo apenas para compatibilidade/testes.
- **Limite finito e configurável de instalações** por licença (padrão 1; 1 a 100), definido explicitamente pelo administrador. Cada instalação autorizada recebe uma **KVA individual**; a mesma KVA não ativa outra instalação.
- **Uso em dispositivos do titular:** o titular pode autorizar instalações em Windows, Linux, macOS, Android e iOS/iPadOS até o limite da licença, mediante nova KVR + KVA por instalação. Não há cobrança por plataforma/arquitetura.
- **Individual e intransferível:** compartilhamento, revenda e sublicenciamento vedados. Transferência de dispositivo é feita pelo administrador (revogar KVA antiga, liberar cota, emitir nova KVA; exportar KRL).
- **Planilha completa ODS/XLSX/PDF incluída** na mesma licença, sem segunda ativação; painel `LICENCA` da planilha é informativo.
- **Contato oficial:** jonathandebritolabs@gmail.com. Preço/condições definidos por negociação (ver `../comercial/POLITICA-COMERCIAL.md`).

## 3. Fluxo oficial de ativação

1. No License Manager, o administrador gera o **Serial KVS2** (`Licenças → Detalhes → Serial KVS2`), assinado pela chave ativa (atual `key_995abcc12b90699f`). O serial identifica licença, titular, produto e `max_installations`; **não ativa sozinho**.
2. No Dashboard, o cliente informa o KVS2 e clica em **GERAR SOLICITAÇÃO KVR**. O Dashboard valida a assinatura Ed25519 contra o keyring público embutido e cria um arquivo `.kvr` com a chave pública/identificador da instalação, hashes de hardware, licença, nonce e SHA-256 do serial (sem incluir o serial).
3. O administrador importa o `.kvr` no License Manager (**Autorizações KVA → Importar KVR**), confere licença `ACTIVE` e cota e emite a **KVA** individual assinada com Ed25519 em transação atômica (`POST /api/installation-requests/{id}/issue`).
4. O cliente importa o `.kva` no Dashboard e clica em **ATIVAR COM KVA**. O Dashboard valida localmente assinatura, hash, `key_id` conhecido/não revogado, produto, licença, `installation_id`/chave pública, hardware (fingerprint exato ou tolerância de 1 componente), expiração, integridade do vínculo local e KRL de revogação.
5. A ativação é gravada em `<data-dir>/license/activation.json` (`0600` no Unix) sem o serial comercial. **Minha Licença** mostra autorização, instalação, cota, chave, modalidade, pagamento único, atualizações e status da KRL.

**Revogação/transferência offline:** o LM marca a autorização como `REVOKED` (libera cota), revoga autorizações ao suspender/revogar/cancelar a licença e exporta uma **KRL** assinada e monotônica. O cliente importa a KRL no Dashboard; listas antigas (rollback) e adulteradas são rejeitadas. A revogação **não é instantânea** sem internet.

## 4. Formatos

- **KVS2:** `KVS2.<base64url(canonical(payload))>.<base64url(ed25519_sig)>`.
- **KVR:** JSON `kvr-installation-request` v2, autoassinado pela chave Ed25519 da instalação.
- **KVA:** JSON `kva-authorization` v2, assinado pelo License Manager (payload + `payload_sha256` + assinatura).
- **KRL:** JSON `kvr-revocation-list-file` v2, assinado, com `sequence`.
- Canonicalização `uol-canon-v1` (JSON UTF-8 sem espaços, chaves ordenadas, inteiros). Formatos administrativos `.uolreq`/`.uollic`/`.uolbackup`/`.uolreport` permanecem no License Manager para administração/backup/legado.

## 5. Criptografia e chaves

- **Ed25519** para KVS2, KVR, KVA e KRL; **SHA-256** para integridade/`key_id`/fingerprint.
- `key_id = "key_" + 16 primeiros hex de SHA-256(chave pública Ed25519)`.
- Keyring público embutido no Dashboard (0.6.0) é idêntico ao exportado pelo License Manager 1.2.0: `key_995abcc12b90699f` **ACTIVE** (assina KVS2/KVA/KRL; privada cifrada no LM), `key_e4b04fd4247805e9` **REVOKED** (rejeitada), `key_3214d5173b4664b9` **RETIRED** (histórica, privada inacessível após reinicialização sem senha antiga) e `key_0d4fd685edbeda4f` **RETIRED** (histórica, sem privada). Seriais KVS1 são rejeitados (`LEGACY_FORMAT`).
- A chave privada administrativa fica cifrada em repouso no License Manager (Argon2id + ChaCha20-Poly1305). A chave privada da instalação fica localmente (`0600`) e nunca sai do dispositivo.
- Rotação: gerar nova chave ativa no LM, exportar keyring público, embutir apenas a chave nova em nova release do Dashboard. Chaves `REVOKED` são rejeitadas.

## 6. Limitações expressas

1. **Sem revogação instantânea:** depende de entregar/importar KRL atualizada; não há check-in online nem telemetria.
2. **Administrador local:** quem controla o computador pode alterar arquivos locais/binário; a criptografia impede forjar autorizações ou alterar cota, não é proteção inviolável.
3. **Clonagem:** cópia integral do disco (incluindo identidade e ativação) preserva a instalação; o vínculo de hardware reduz o risco sem eliminá-lo.
4. **Perda/reinstalação:** nova identidade local exige novo KVR + KVA emitidos pelo administrador.
5. **Backup/restauração:** cobre todo o banco do LM; restauração valida hash, integridade e tabelas por versão, preservando o banco anterior.
6. **Sem CNPJ/endereço inventados:** apenas o contato oficial é divulgado.

## 7. Testes

- License Manager: `cargo test --workspace` (protocolo KVS2/KVR/KVA/KRL, storage/cota/atomicidade/backup/restauração/KRL, HTTP/UI/CLI).
- Dashboard: `tests/kva_activation.rs` + testes unitários de `kva.rs` + E2E `scripts/e2e_lm_dashboard.py` com banco de produção copiado e **keyring embutido sem variáveis de ambiente**.
- `scripts/smoke.sh` (69 verificações de API + 25 telas reais) e `scripts/verify_acl.py`.


## Ativação guiada 0.6.0 e reset no License Manager 1.2.0

O Dashboard 0.6.0 apresenta o fluxo guiado Boas-vindas → Obter licença → KVR → Importar KVA → Conferir e ativar → Concluído, com `POST /api/license/preview-kva` para conferência sem gravação, mensagens de erro explicativas e ajuda integrada pesquisável. O License Manager 1.2.0 possui reset operacional controlado (`reset --confirm RESET-OPERATIONAL-DATA` / Configurações), que preserva administradores, Chave Mestra, chaves (incluindo as históricas/revogadas), configurações e produto padrão. Sempre faça e teste backup antes do reset.
