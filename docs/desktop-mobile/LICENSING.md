# Licenciamento UOL no Dashboard (cliente) — ativação por serial textual (0.4.0)

> **Política comercial aplicável (29/12/2026):** a licença comercial do Korvetlia Suite é **vitalícia, sem prazo de expiração, mediante pagamento único**, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente, e inclui **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite que forem efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional**. Suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.** O Dashboard é cliente do mesmo produto (`product_id = "korvetlia-suite"`) e compartilha a mesma licença única do titular, utilizável em todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo; a planilha completa ODS/XLSX é componente incluído gratuitamente na mesma licença e **não exige segunda ativação nem serial próprio**.

## 1. Regra absoluta do cliente

- O cliente ativa o Korvetlia Suite **exclusivamente digitando um serial textual** no Dashboard.
- **Não há importação de arquivos de licença no fluxo do cliente**: o Dashboard não pede `.uollic`, `.uolreq`, chave pública, comando ou acesso ao License Manager.
- O serial é emitido pelo **Korvetlia Suite License Manager** (repositório privado, administrativo) para o titular/produto; o Computer ID local é apenas identificação de suporte e **não é obrigatório** nem vincula o serial a um único aparelho.
- Formatos internos `.uolreq`/`.uollic` e o `uol-agent` permanecem apenas como compatibilidade administrativa/legado; quando um agente legado reporta `ACTIVE`, o Dashboard aceita o status, mas o caminho principal é a ativação por serial local.
- Nenhuma chave privada, keyring de produção ou código do License Manager é embarcado no Dashboard ou no repositório público.

## 2. Fluxo por serial (KVS1)

1. **Identificação local (opcional):** `GET /api/license/device` calcula o Computer ID local `uol-hw-v1` (SHA-256 versionado; sem IP e sem MAC), exibido para suporte/diagnóstico. Ele não é uma licença e não é obrigatório para ativar.
2. **Emissão administrativa:** o operador registra titular/cliente, licença comercial, produto `korvetlia-suite`, modalidade vitalícia (`PERPETUAL`) e componentes no License Manager privado e gera **um único serial do titular** (escopo `device_fingerprint="*"`, `fingerprint_algorithm="uol-any-device-v1"`).
3. **Obtenção do serial:** no License Manager, em **Licenças → Detalhes da licença** (ou na linha da licença), clicar em **Copiar serial KVS1** / **Serial KVS1**. O texto começa com `KVS1.` e contém payload + assinatura Ed25519. O **ID de ativação (`ACT-…`)** e o **ID da licença (`LIC-…`)** são identificadores administrativos e **não são o serial**; o arquivo `.uollic` destina-se apenas ao `uol-agent` legado. Pela CLI: `korvetlia-license-manager license serial LIC-... [--out serial.txt]`. O serial é enviado ao titular pelo canal oficial (`jonathandebritolabs@gmail.com`) e pode ser usado em todos os dispositivos do titular.
4. **Ativação:** o cliente cola o serial `KVS1.…` e seleciona **ATIVAR LICENÇA**. `POST /api/license/activate-serial` valida formato, payload canônico (`uol-canon-v1`), assinatura Ed25519 contra o keyring público, `key_id` conhecido/não revogado, `product_id == korvetlia-suite`, titular, modalidade `PERPETUAL`, `status == ACTIVE`, `expires_at` nulo e componentes não vazios. IDs `ACT-…`, `LIC-…` ou `REQ-…` colados por engano são rejeitados com mensagem específica orientando a obter o serial KVS1. O escopo do titular (`*`/`uol-any-device-v1`) e licenças legadas (`uol-hw-v1`) são aceitos em qualquer dispositivo do titular; o Computer ID local não bloqueia a ativação.
5. **Registro local:** a ativação aprovada é gravada em `<data-dir>/license/activation.json` (diretório `0700`, arquivo `0600` no Unix) de forma atômica. `GET /api/license/status` revalida o serial a cada consulta, offline.
6. **Liberação:** o Dashboard só abre as telas principais e só exporta/importa a planilha completa com licença válida (`valid == true`). Não há internet obrigatória após a ativação.

## 3. Formato do serial

```
KVS1.<base64url-sem-padding(payload_canônico)>.<base64url-sem-padding(assinatura_ed25519_64_bytes)>
```

- O payload é exatamente o objeto `payload` do `.uollic` (reaproveita o contrato UOL existente), serializado em JSON canônico `uol-canon-v1`; a assinatura Ed25519 cobre os bytes canônicos do payload.
- Campos validados: `license_id`, `activation_id`, `key_id`, `product_id`, `license_type` (`PERPETUAL`), `status` (`ACTIVE`), `issued_at`, `holder`, `features`, `expires_at` (deve ser nulo) e o par de escopo: `device_fingerprint="*"` com `fingerprint_algorithm="uol-any-device-v1"` (licença única do titular, padrão atual) ou `device_fingerprint` de 64 hex com `fingerprint_algorithm="uol-hw-v1"` (legado aceito, sem bloquear outros dispositivos).
- A decodificação é determinística e tolera apenas espaços/quebras acidentais e aspas externas; não há "correção" de caracteres ambíguos.
- `key_id` = `key_` + 16 primeiros hex de SHA-256 da chave pública Ed25519.
- O serial completo **não** é gravado na auditoria do License Manager; é registrado apenas o SHA-256 do serial.

### 3.1 Keyring

- O Dashboard carrega o keyring público embutido `shared/dashboard/uol-keyring.json` (chaves públicas **ACTIVE** `key_3b2af21d4909fc85`, de produção em `.korvetlia-private/lm-prod/`, e `key_d5e54f40a3eafc6c`, do License Manager local do titular; somente chaves públicas são versionadas), ou um arquivo indicado por `KORVETLIA_UOL_KEYRING`. A chave de desenvolvimento anterior não é mais embutida nem usada pelo Dashboard.
- **Produção:** chave Ed25519 de produção `key_3b2af21d4909fc85` gerada no License Manager privado (`.korvetlia-private/lm-prod/`, credenciais e backup `.uolbackup` em arquivos `0600` fora dos repositórios). A chave privada nunca sai desse diretório; o repositório público contém apenas a chave pública. Restauração do backup de produção em instalação limpa e emissão/ativação de serial com essa chave foram testadas em ambiente controlado.
- Chaves `REVOKED` são rejeitadas; chaves `RETIRED` continuam aceitas para verificar licenças antigas.

## 4. Tela Minha Licença (`/licenca`)

Exibe: Produto, Status, Titular, Número de licença, Modalidade (Vitalícia), Expiração (Sem expiração), Pagamento (Único), Atualizações (vitalícias e gratuitas do mesmo produto), Componentes autorizados, Escopo da licença (todos os dispositivos do titular, sem limite quantitativo) e identificação local do dispositivo (informativa), Data de ativação, Versão instalada, Versão disponível e `key_id`/ID de ativação. Não há aviso de renovação.

Quando a licença não está válida, o Dashboard abre a tela **Ativar Korvetlia Suite** (gate de primeira execução) com identidade, Computer ID copiável, campo de serial, botão `ATIVAR LICENÇA`, instruções, contato oficial e aviso `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`.

## 5. Dispositivos, recuperação e limites offline

- **Regra fundamental:** uma compra = uma licença = um único serial do titular = utilização em todos os dispositivos do titular, sem limite quantitativo, em Windows, Linux, macOS, Android e iOS/iPadOS. Não há licenças, pagamentos ou seriais separados por sistema operacional, arquitetura ou dispositivo.
- **Titularidade:** a licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada a terceiros. A assinatura Ed25519 cobre titular, produto, modalidade e escopo.
- **Reinstalação/troca/novo dispositivo:** basta reativar o mesmo serial no Dashboard, offline, sem novo pagamento e sem emissão de novo serial. Cada instalação registra localmente sua própria ativação (`activation.json`), com identificação local informativa.
- **Identificação local:** `uol-hw-v1` continua disponível para suporte/auditoria (desktop: machine-id/MachineGuid/IOPlatformUUID; mobile: ID aleatório persistido no sandbox, sem IMEI/MAC/Android ID/IDFA/IDFV). Não há bloqueio por divergência de Computer ID.
- **Limitação offline:** suspensão ou revogação administrativa posterior não chega automaticamente a um dispositivo sem conexão; passa a valer em nova ativação/atualização autorizada.
- O Dashboard não faz telemetria nem bloqueio remoto; a verificação é local contra a chave pública.

## 6. Endpoints

| Método | Rota | Função |
|---|---|---|
| GET | `/api/license/status` | Status completo (serial local revalidado; fallback legado via agente) |
| GET | `/api/license/device` | Computer ID e metadados `uol-hw-v1` |
| GET | `/api/license/keyring` | Chaves públicas carregadas (sem chaves privadas) |
| POST | `/api/license/activate-serial` | `{ "serial": "KVS1..." }` → valida e grava ativação local |

## 7. Testes

- `tests/serial_activation.rs` (3 testes): keyring embutido apenas público; ativação ponta a ponta e campos de Minha Licença (`license_scope=TITULAR_MULTI_DEVICE`, `device_binding=false`); mesmo serial aceito em outro Computer ID e serial novo `*`/`uol-any-device-v1`; rejeição de serial inválido, adulterado, produto errado, modalidade não vitalícia, expirado, suspenso/revogado e chave desconhecida.
- `tests/license.rs` (4 testes): compatibilidade com agente legado (modo compatibilidade honesto, ACTIVE, NOT_ACTIVATED, saída inválida).
- `tests/http_api.rs`: rotas de licença.
- Profile manual de UI (Chrome headless): gate de primeira execução → colar serial dev → Dashboard liberado → Minha Licença com campos exigidos → exportação XLSX com dados.
- License Manager: `cargo test --workspace` inclui geração de serial e auditoria de emissão (CLI e API).

## 8. Limitações desta build

- Chave pública de produção embutida; a chave privada permanece exclusivamente no License Manager privado.
- ODS e PDF do workbook são nativos em Rust (sem LibreOffice); XLSX também é nativo.
- Builds desktop/iOS continuam sem assinatura comercial; Android tem APK/AAB de release assinados no CI. Nenhum instalador/release comercial foi publicado em loja/GitHub Releases; o pipeline de release falha fechado enquanto faltarem credenciais externas.
- Em modo legado via agente, alguns campos (ex.: `activated_at`) podem não estar disponíveis; a UI indica "Ativada anteriormente neste dispositivo".
- O `uol-agent` legado não tem timeout configurável na consulta do Dashboard.
- A autenticação da API local usa token de sessão por processo (cookie HttpOnly/SameSite=Strict e header `X-Korvetlia-Token`), além de validação de `Host`/`Origin` locais.
