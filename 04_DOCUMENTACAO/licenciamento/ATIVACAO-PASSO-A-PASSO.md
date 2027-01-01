# ATIVAÇÃO KVS2 → KVR → KVA — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Primeira execução do Dashboard

1. Abra o Dashboard; a tela **Ativar Korvetlia Suite** mostra identidade do dispositivo (Computer ID `uol-hw-v1`, sem IP/MAC) e o ID da instalação.
2. Obtenha o **Serial KVS2** no License Manager (`Licenças → Detalhes → Serial KVS2`).
3. Cole o KVS2 e clique em **GERAR SOLICITAÇÃO KVR**. Salve/copie o arquivo `.kvr` e envie ao administrador.
4. O administrador importa o KVR em **Autorizações KVA → Importar KVR**, confere licença/cota e emite a **KVA** (`.kva`).
5. No Dashboard, selecione o `.kva` (ou cole o conteúdo) e clique em **ATIVAR COM KVA**. A ativação é validada e gravada localmente; o Dashboard é liberado sem internet.

## 2. Emissão administrativa (License Manager)

- Cadastre/emita a licença com `max_installations` explícito (padrão 1, máximo 100). Licenças migradas recebem limite 1.
- Gere o serial **KVS2** (assinado pela chave ativa) — apenas identifica a licença; não ativa.
- Importe o **KVR** (`POST /api/installation-requests/import`), emita a **KVA** (`POST /api/installation-requests/{id}/issue`) e baixe/copie o `.kva`.
- Para revogar/transferir: `POST /api/authorizations/{id}/revoke`, emita nova KVA ao novo KVR e exporte a **KRL** (`GET /api/revocations/export`) para o cliente importar.

## 3. Validações locais do Dashboard

Assinatura Ed25519 da KVA/KVS2/KRL contra o keyring embutido; `key_id` conhecido e não revogado; hash canônico; produto `korvetlia-suite`; licença/recursos/modalidade/expiração; `installation_id` e chave pública da instalação; hardware (fingerprint exato ou tolerância de um componente); revogação na KRL local; integridade do vínculo local assinado pela chave da instalação. KVS1 e chaves antigas são rejeitados.

## 4. Minha Licença

Exibe Produto, Status, Autorização KVA, ID da instalação, limite de instalações, Titular, Número da licença, Modalidade, Expiração, Pagamento único, Atualizações gratuitas, Componentes, Computer ID, chave, datas e status da KRL. Permite importar nova KRL.

## 5. Planilha completa

A planilha ODS/XLSX/PDF é incluída na mesma licença, exportada pelo Dashboard (139 abas) e funciona offline sem segunda ativação.

## 6. Vários dispositivos, reinstalação e limites offline

- Cada instalação precisa de sua própria KVR e KVA até o limite da licença; reutilizar KVA em outro dispositivo falha.
- Reinstalação/troca de equipamento: gere nova KVR; o administrador revoga a KVA antiga (se necessário), libera cota e emite nova KVA.
- Revogação offline não é instantânea: depende de importar a KRL. Administrador local pode manipular arquivos locais; a assinatura impede forjar autorizações.
- Formatos `.uolreq`/`.uollic`/`uol-agent` são legado administrativo e não ativam o Dashboard 0.5.0+.


## Ativação guiada (Dashboard 0.6.0)

1. **Boas-vindas:** explica por que ativar e o que será necessário (sem jargão técnico).
2. **Obter licença:** orienta a pedir ao administrador o serial comercial KVS2 e, após gerar o KVR, a KVA individual.
3. **Solicitação KVR:** mostra Computer ID/ID da instalação, valida o KVS2 e gera o `.kvr` (copiar/baixar).
4. **Importar KVA:** seleciona o arquivo `.kva` ou cola o conteúdo.
5. **Conferir e ativar:** `POST /api/license/preview-kva` exibe produto, titular, licença, validade, limite de instalações e recursos sem gravar; o botão ATIVAR LICENÇA grava a ativação.
6. **Concluído:** confirma a ativação e direciona ao Dashboard. Erros mostram explicação simples, causa provável, orientação e código técnico (UNKNOWN_KEY, REVOKED_KEY, WRONG_INSTALLATION etc.).
