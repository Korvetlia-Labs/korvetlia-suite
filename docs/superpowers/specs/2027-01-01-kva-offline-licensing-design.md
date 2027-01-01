# Korvetlia Suite 0.5.0 — Licenciamento offline KVS/KVA (design)

## Objetivo e contexto
Substituir a ativação por serial único reutilizável (KVS1) por um fluxo 100% offline
em que uma licença comercial (KVS2) descreve o produto, o titular e um **limite
finito de instalações**, e cada instalação recebe uma **autorização criptográfica
individual (KVA)** assinada pelo License Manager. O serial vazado deixa de ativar
dispositivos por si só: não contém autorização de instalação.

## Formatos
- **KVS2**: `KVS2.<b64url(canonical(payload))>.<b64url(ed25519_sig)>`. Payload assinado
  pela chave ativa do LM: license_id, product_id, product_name, holder, license_type,
  expires_at, features, max_installations (1..=100), issued_at, key_id, issued_by.
- **KVR** (`.kvr` / JSON `kvr-installation-request` v2): solicitação gerada pelo
  Dashboard, assinada pela chave Ed25519 da instalação (prova de posse). Contém
  request_id `KVR-<uuid>`, installation_id (16 bytes de SHA-256 da chave pública da
  instalação), installation_public_key, hardware (platform, fingerprint uol-hw-v1,
  hashes SHA-256 de machine_id e product_uuid), license_id, license_serial_sha256,
  nonce, product_version, app_version, created_at, key_id.
- **KVA** (`.kva` / JSON `kva-authorization` v2): autorização individual assinada
  pelo LM com a chave ativa. Copia a identidade da instalação e do hardware do KVR,
  além de license_id, holder, features, max_installations, expires_at, issued_at,
  authorization_id `KVA-<uuid>`, key_id. Envelope com `payload_sha256` + `signature`.
- **KRL** (JSON `kvr-revocation-list` v2): lista assinada de autorizações revogadas
  e licenças suspensas/revogadas/canceladas/substituídas. Importável no Dashboard
  para revogação offline diferida (não é revogação instantânea).

## Fluxo
1. Dashboard cria identidade de instalação (seed Ed25519 + installation_id, 0600).
2. Cliente informa KVS2 → Dashboard valida assinatura contra keyring embutido
   (somente chave nova de produção; KVS1 e chaves antigas são rejeitados) e gera KVR.
3. Administrador importa o KVR no License Manager (UI/API local 127.0.0.1).
4. LM verifica solicitação, licença (ACTIVE, produto, validade), instalação e em
   transação `IMMEDIATE` valida a cota (`max_installations`) e emite a KVA assinada.
5. Cliente importa a KVA no Dashboard. Dashboard valida assinatura, key_id, hash,
   produto, licença, installation_id/chave pública, hardware com tolerância
   controlada (1 dos 2 componentes de hardware pode mudar), expiração, integridade
   e lista de revogação; grava ativação local 0600 sem guardar o KVS.
6. Reutilizar o arquivo KVA em outro dispositivo falha (chave/ID de instalação e
   hardware divergem). Revogar/transferir = LM marca a autorização antiga como
   REVOKED (libera cota) e emite nova KVA para o novo KVR; a lista KRL pode ser
   importada offline no cliente antigo.

## Armazenamento administrativo
- Migração SQLite v2: `licenses.max_installations` (default 1, 1..=100),
  `installation_requests`, `issuance_authorizations` com índices únicos parciais
  (uma ACTIVE por licença+instalação) e eventos/auditoria.
- Emissão atômica: checagem de cota + gravação + FULFILLED + eventos na mesma
  transação; falha faz rollback sem consumir cota.
- Backup `.uolbackup` existente cobre o banco inteiro; restauração valida hash,
  integridade, tabelas obrigatórias conforme versão e preserva o banco anterior.
- Rotação: nova chave ACTIVE gerada no LM de produção; keyring embutido no
  Dashboard contém apenas a chave nova. Chaves antigas não verificam KVS2/KVA.

## Migração e limites
- Licenças existentes no banco do LM são preservadas e recebem `max_installations=1`
  (explícito, editável pelo administrador, nunca ilimitado). Ativações KVS1 antigas
  em dispositivos não são aceitas na v0.5.0; o titular gera KVR e recebe KVA.
- Sem internet não há revogação instantânea: KRL precisa ser entregue e importada.
  Administrador local do dispositivo pode manipular arquivos locais; a assinatura
  impede forjar autorizações, mas não impede cópia de dados locais nem edição do
  próprio binário. Clonagem de disco idêntico preserva a chave de instalação; a
  vinculação a hardware reduz (não elimina) esse risco.
- Certificados comerciais/lojas e homologação física permanecem externos.
