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

- **Uma licença = um produto = um dispositivo = uma ativação.**
- **Licença vitalícia oficial:** sem prazo de expiração, concedida mediante pagamento único pelo licenciamento contratado; sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente. Não há modalidade temporária comercializada. O protocolo mantém `expires_at` e o estado `EXPIRED` para compatibilidade/legado e testes, sem uso para limitar novas licenças comerciais.
- **Sem transferência automática de dispositivo**: substituição exige análise e aprovação do suporte, com registro de histórico.
- **Estados:** `PENDING`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `REPLACED`, `EXPIRED`, `CANCELLED`.
- **Titularidade:** Korvetlia. **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
- **Contato oficial:** jonathandebritolabs@gmail.com.
- **Condição comercial (nova):** pagamento único + licença vitalícia; preço total definido por negociação e informado na proposta. Ver `../juridico/LICENCA-VITALICIA-E-SERVICOS.md` e `../comercial/POLITICA-COMERCIAL.md`. Observação: a versão congelada `v1.0.0` mantém em seus artefatos a redação histórica sobre modalidade temporária; a política vigente para novas contratações é a licença vitalícia.

## 3. Fluxo de ativação offline

1. **Instalar o UOL Agent** no computador do cliente (Windows ou Linux desktop suportado) e obter o keyring público confiável (`uol-keyring.json`) junto ao suporte.
2. **Gerar solicitação** (`.uolreq`):
   ```bash
   uol-agent request --product korvetlia-suite --product-version 1.0.0 \
     --name "Nome do Titular" --email "titular@exemplo.com" --out minha-licenca.uolreq
   ```
3. **Enviar o `.uolreq`** ao suporte oficial ou importá-lo no License Manager. O administrador analisa, aprova e emite a licença `.uollic` vinculada ao fingerprint do dispositivo.
4. **Receber o `.uollic`** e ativar:
   ```bash
   uol-agent activate minha-licenca.uollic --product korvetlia-suite --keyring korvetlia-keyring.json
   ```
5. **Conferir o status**:
   ```bash
   uol-agent status --product korvetlia-suite --json
   uol-agent status --product korvetlia-suite --format kv   # usado pelos adaptadores
   ```
6. **Atualizar o painel da planilha**: no Excel, executar a macro `UOL_VerificarLicenca` (módulo `KORVETLIA_UOL.bas`); no LibreOffice, `UOL_VerificarLicenca` (módulo `KORVETLIA_UOL.bas`). O adaptador chama o Agent e grava os campos nomeados `LIC_*` / células C6:C16 da aba `LICENCA`.

O arquivo `.uollic` é assinado com **Ed25519**; o payload é canonicalizado (`uol-canon-v1`) e seu **SHA-256** é verificado. O Agent rejeita assinatura adulterada, payload alterado, chave desconhecida/revogada, produto incorreto, fingerprint diferente, licença expirada ou estado não ativo.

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

- Aba `LICENCA`: campos editáveis (desbloqueados) que o adaptador atualiza: `LIC_ESTADO`, `LIC_VALIDO`, `LIC_PRODUTO`, `LIC_ID`, `LIC_TITULAR`, `LIC_EMAIL`, `LIC_VALIDADE`, `LIC_CHAVE`, `LIC_DISPOSITIVO`, `LIC_MENSAGEM`, `LIC_VERIFICADO_EM` (células C6:C16 e intervalos nomeados).
- Adaptadores: `01_PRODUCAO/UOL_LICENSING/integrations/excel/KORVETLIA_UOL.bas` e `.../libreoffice/KORVETLIA_UOL.bas`. Ambos chamam `uol-agent status --product korvetlia-suite --format kv`, sem chave privada, sem rede e sem shell livre. Foram revisados por inspeção; **não foram executados** neste ambiente (sem Excel; o LibreOffice Basic não foi executado em ambiente gráfico). Consulte os READMEs das integrações.
- **Modo compatibilidade:** em aplicativos móveis, visualizadores sem macros ou ambientes sem o Agent, o painel `LICENCA` é apenas informativo e **não há verificação criptográfica**. O produto não afirma proteção de licenciamento nesses ambientes.

## 7. Limitações expressas

1. **Suspensão/revogação offline:** não se propaga automaticamente a um computador sem conexão; passa a valer quando uma nova licença/lista assinada é importada ou o arquivo de licença é reemitido.
2. **Sem DRM robusto:** o licenciamento é um mecanismo técnico/dissuasório; não impede cópia do arquivo de planilha nem edição por quem tem acesso ao arquivo (a proteção de planilha não é criptografia).
3. **Sem renovação/check-in online:** as licenças comerciais são vitalícias e não expiram; o campo `expires_at`/estado `EXPIRED` existem apenas para compatibilidade/legado e testes de protocolo. Não há validação remota nem renovação obrigatória.
4. **Sem transferência automática:** troca de computador depende de caso de suporte e emissão de nova licença (a antiga é marcada `REPLACED`/`REVOKED`).
5. **Chave pública de produção:** o pacote de cliente desta versão não contém chave pública de produção embutida; o Agent usa `--keyring` ou build com `UOL_TRUSTED_KEYS`. Procedimento documentado no License Manager.
6. **Testes:** a validação criptográfica do Core/Agent foi testada (124 testes Rust no repositório do License Manager); a execução das macros em Excel/LibreOffice não foi testada neste ambiente.
7. **Sem CNPJ/endereço inventados:** a documentação comercial usa apenas o contato oficial fornecido.
