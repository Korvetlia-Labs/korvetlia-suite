# LICENCIAMENTO — KORVETLIA SUITE E UOL (Universal Offline Licensing)

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Visão geral

O licenciamento do Korvetlia Suite usa o mecanismo **UOL — Universal Offline
Licensing**, proprietário, sem dependência de servidor. A arquitetura é composta
por dois lados:

| Lado | Componente | Onde está | Função |
|---|---|---|---|
| Cliente | **UOL Agent** (`uol-agent`), keyring público, adaptadores Excel/LibreOffice, painel `LICENCA` | produto (`02_BUILD/packages/` e `01_PRODUCAO/UOL_LICENSING/`) | Gera solicitação, ativa licença, valida assinatura/dispositivo/validade, informa status |
| Administrativo | **Korvetlia Suite License Manager** (UOL Core/Storage/Protocol/Hardware, UI local, SQLite) | repositório separado e privado `korvetlia-suite-license-manager/` | Cadastra titulares/produtos, importa solicitações, emite/gerencia licenças, chaves, backup, auditoria |

O License Manager **não** é distribuído ao cliente final; chaves privadas **nunca**
são incluídas no produto, no Agent ou nos adaptadores.

> **Referência externa ausente:** o arquivo `UOL-ESPECIFICACAO-REFERENCIA.txt` não
> foi fornecido no ambiente. A implementação segue o contrato técnico consolidado
> a partir dos requisitos explícitos do prompt, disponível em
> `00_REFERENCIAS/LICENCIAMENTO/UOL-CONTRATO-TECNICO.md` e
> `01_PRODUCAO/UOL_LICENSING/docs/UOL-PROTOCOLO.md`. Consulte
> `04_DOCUMENTACAO/engenharia/PENDENCIAS-REFERENCIA.md`.

## 2. Política de licença

- **Uma compra = uma licença = um único serial do titular = todos os dispositivos do titular, sem limite quantitativo, em Windows, Linux, macOS, Android e iOS/iPadOS.** A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada.
- **Licença vitalícia oficial:** sem prazo de expiração, concedida mediante pagamento único pelo licenciamento contratado; sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente. Não há modalidade temporária comercializada. O protocolo mantém `expires_at` e o estado `EXPIRED` para compatibilidade/legado e testes, sem uso para limitar novas licenças comerciais.
- **Sem vinculação obrigatória a um Computer ID:** o mesmo serial é reutilizável em todos os dispositivos do titular e após reinstalação, sem novo pagamento; o Computer ID local é apenas identificação de suporte.
- **Estados:** `PENDING`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `REPLACED`, `EXPIRED`, `CANCELLED`.
- **Titularidade:** Korvetlia. **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
- **Contato oficial:** jonathandebritolabs@gmail.com.
- **Condição comercial (nova):** pagamento único + licença vitalícia; preço total definido por negociação e informado na proposta. Ver `../juridico/LICENCA-VITALICIA-E-SERVICOS.md` e `../comercial/POLITICA-COMERCIAL.md`. Observação: a versão congelada `v1.0.0` mantém em seus artefatos a redação histórica sobre modalidade temporária; a política vigente para novas contratações é a licença vitalícia.

## 3. Fluxo oficial de ativação (serial textual no Dashboard)

> **Fluxo vigente para o cliente:** a ativação ocorre **exclusivamente no Dashboard**, por **serial textual KVS1** emitido pelo License Manager privado para o titular (`*` / `uol-any-device-v1`), válido em todos os seus dispositivos e plataformas, sem limite quantitativo. O cliente não importa `.uolreq`/`.uollic`. Os formatos de arquivo e o `uol-agent` permanecem para administração, backup e compatibilidade legada.

1. O Dashboard pode exibir o **Computer ID** local (`COPIAR CÓDIGO DO DISPOSITIVO`), calculado sem IP/MAC, apenas como identificação de suporte — não é obrigatório para ativar.
2. O administrador registra titular/cliente, produto `korvetlia-suite`, modalidade e componentes no License Manager privado e emite **um único serial do titular** (escopo `*`/`uol-any-device-v1`).
3. O serial único é entregue ao titular pelo canal oficial (`jonathandebritolabs@gmail.com`).
4. O titular cola o serial na tela **Ativar Korvetlia Suite** em cada dispositivo desejado e seleciona **ATIVAR LICENÇA**.
5. O Dashboard valida offline: formato `KVS1.<payload_base64url>.<assinatura_base64url>`, payload canônico (`uol-canon-v1`), assinatura **Ed25519**, `key_id` conhecido/não revogado (keyring público), `product_id`, titular, escopo do titular/legado, modalidade `PERPETUAL`, `status=ACTIVE`, `expires_at` nulo e componentes. A ativação é gravada em `<data-dir>/license/activation.json` (`0600` no Unix).
6. A tela **Minha Licença** exibe Produto, Status, Titular, Número, Modalidade Vitalícia, Expiração sem expiração, Pagamento único, Atualizações vitalícias gratuitas, Componentes, Computador autorizado, Data de ativação e versões. Não há renovação.

A **planilha completa ODS/XLSX** é incluída gratuitamente na licença, é exportada pelo Dashboard (139 abas) e funciona offline e de forma independente, **sem segunda ativação nem serial próprio**. O painel `LICENCA` é informativo.

**Legado/interno:** o `uol-agent` (com `.uolreq`/`.uollic`/`.uolstate`) e o keyring `--keyring` seguem documentados no protocolo UOL e no repositório privado do License Manager; instalações legadas com agente `ACTIVE` ainda são aceitas pelo Dashboard como compatibilidade.

## 4. Arquivos e formatos

| Arquivo | Conteúdo |
|---|---|
| `.uolreq` | Solicitação de ativação (JSON UTF-8): produto, versão, titular, dispositivo (fingerprint/plataforma), nonce, `request_sha256` |
| `.uollic` | Licença assinada: payload + `payload_sha256` + assinatura Ed25519 + `key_id` |
| `.uolstate` | Estado local de ativação (diretório de dados do Agent; um por produto) |
| `.uolbackup` | Backup administrativo criptografado (Argon2id + ChaCha20-Poly1305) do banco SQLite do License Manager |
| `.uolreport` | Relatório exportado pelo Agent/License Manager com hash de conteúdo |

Esquemas JSON formais em `01_PRODUCAO/UOL_LICENSING/schemas/` e no repositório do License Manager. O protocolo completo está em `UOL-PROTOCOLO.md` nesta pasta.

## 5. Criptografia e chaves

- **Ed25519** para assinatura; **SHA-256** para integridade, `key_id` e fingerprint.
- `key_id = "key_" + 16 primeiros hex de SHA-256(chave pública Ed25519)`.
- O Agent valida usando **somente chaves públicas** (embutidas no build ou keyring `--keyring` de desenvolvimento/teste). Chaves `RETIRED` continuam aceitas para licenças antigas; `REVOKED` são rejeitadas.
- O License Manager gera e guarda a chave privada **cifrada em repouso** (ChaCha20-Poly1305 + Argon2id), nunca em claro no repositório. Produção: gerar chave em ambiente administrativo protegido, embutir apenas a pública no Agent e nunca versionar a privada.
- **Nenhuma chave de produção é incluída nesta versão.** Apenas chaves de desenvolvimento/teste efêmeras foram usadas nos testes automatizados.
- Consulte `00_REFERENCIAS/LICENCIAMENTO/`, `01_PRODUCAO/UOL_LICENSING/keys/README.md` e `docs/CHAVES-E-ROTACAO.md` do License Manager.

## 6. Integração com a planilha

- A planilha completa exportada pelo Dashboard (XLSX/ODS, 137 abas) **não exige ativação, serial ou verificação própria**; o painel `LICENCA` é informativo e descreve o fluxo de ativação por serial no Dashboard.
- Os adaptadores VBA/LibreOffice Basic históricos e o `uol-agent` permanecem apenas como legado administrativo/técnico e não fazem parte do fluxo do cliente; o template de exportação foi atualizado para não orientar importação de `.uolreq`/`.uollic`.
- A verificação criptográfica (Ed25519) do serial acontece no Dashboard, localmente e offline.

## 7. Limitações expressas

1. **Suspensão/revogação offline:** não se propaga automaticamente a um computador sem conexão; passa a valer quando uma nova licença/lista assinada é importada ou o arquivo de licença é reemitido.
2. **Sem DRM robusto:** o licenciamento é um mecanismo técnico/dissuasório; não impede cópia do arquivo de planilha nem edição por quem tem acesso ao arquivo (a proteção de planilha não é criptografia).
3. **Sem renovação/check-in online:** as licenças comerciais são vitalícias e não expiram; o campo `expires_at`/estado `EXPIRED` existem apenas para compatibilidade/legado e testes de protocolo. Não há validação remota nem renovação obrigatória.
4. **Uso em vários dispositivos:** o mesmo serial único do titular pode ser reativado em todos os seus dispositivos e plataformas, sem limite quantitativo e sem novo pagamento. Reemissões administrativas (`REPLACED`) permanecem disponíveis apenas para legado/correção.
5. **Chave pública de produção:** o Dashboard 0.3.0 embute a chave pública de produção `key_3b2af21d4909fc85` em `shared/dashboard/uol-keyring.json`; a chave privada, credenciais e backup `.uolbackup` ficam exclusivamente em `.korvetlia-private/lm-prod/` (permissões `0600`, fora dos repositórios). A restauração do backup de produção e a emissão/ativação de licença com essa chave foram testadas em ambiente controlado.
6. **Testes:** a validação criptográfica do Core/Agent foi testada (127 testes Rust no repositório do License Manager); a execução das macros em Excel/LibreOffice não foi testada neste ambiente.
7. **Sem CNPJ/endereço inventados:** a documentação comercial usa apenas o contato oficial fornecido.
