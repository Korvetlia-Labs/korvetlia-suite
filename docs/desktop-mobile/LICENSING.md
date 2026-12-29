# Licenciamento UOL no dashboard (cliente) — 0.1.0

> **Política comercial aplicável (29/12/2026):** a licença comercial do Korvetlia Suite é **vitalícia, sem prazo de expiração, mediante pagamento único**, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente, e inclui **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite que forem efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional** (não há obrigação de periodicidade/quantidade mínima nem de desenvolvimento; mudança de numeração, arquitetura, interface ou tecnologia não é considerada automaticamente produto novo; produtos independentes não estão incluídos). Suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.** O Dashboard é cliente do mesmo produto (`product_id = korvetlia-suite`) e compartilha a mesma licença/ativação no dispositivo licenciado; `expires_at` permanece apenas por compatibilidade/legado/testes.

## 1. Princípios

- O dashboard é **cliente** do UOL (Universal Offline Licensing) e usa exatamente o mesmo produto: `product_id = "korvetlia-suite"` (nome `KORVETLIA SUITE`). Nenhuma licença nova, produto novo ou chave é criada por este app. A licença comercial é **vitalícia, sem prazo de expiração, mediante pagamento único**, compartilhada entre as interfaces incluídas na contratação no dispositivo licenciado, com **atualizações vitalícias e gratuitas do mesmo produto** (ver Termo Particular de Licença de Uso Vitalícia e `04_DOCUMENTACAO/juridico/LICENCA-VITALICIA-E-SERVICOS.md`).
- **Nenhuma chave privada, keyring de produção ou código do License Manager** (repositório privado) é embarcado ou copiado. O contrato público seguido é `01_PRODUCAO/UOL_LICENSING/docs/UOL-PROTOCOLO.md`.
- O dashboard **não ativa** licença, não gera `.uolreq`, não importa `.uollic` e não faz verificação criptográfica própria. Quem faz isso é o binário cliente `uol-agent`.
- 100% offline: a consulta executa apenas o processo local do agente e lê a saída JSON. Sem rede, sem telemetria.

## 2. Como o status é obtido (`GET /api/license/status`)

1. **Localização do agente:**
   - variável de ambiente `KORVETLIA_UOL_AGENT` (caminho de um arquivo executável); se ausente ou inválida,
   - procura `uol-agent` (ou `uol-agent.exe`) no `PATH`.
   - No Linux o arquivo precisa ter permissão de execução.
2. **Execução sem shell:** `Command::new(agente).args(["status", "--product", "korvetlia-suite", "--json"])` — nenhum comando é interpretado por shell.
3. **Parsing:** extrai o objeto JSON da saída (tolera texto ao redor), lê `state`, `valid`, `license_id`, `holder_name`, `holder_email`, `expires_at`, `key_id`, `device_fingerprint`, `message`, `checked_at`. `valid` só é verdadeiro se `valid == true` **e** `state == "ACTIVE"`.
4. **Resposta da API:** campos normalizados + `mode` (`"uol-agent"` ou `"compatibilidade"`), `agent_available`, `agent_path`, `agent_source` (`env`/`PATH`), `product_id`, `state`, `state_known`, `valid`, `exit_code`, `activated_by_app: false`, `limitations` (no modo compatibilidade).

### 2.1 Modo compatibilidade (agente ausente)
Quando o binário não é encontrado, a resposta é explícita e **não** simula licença:
`mode: "compatibilidade"`, `state: "AGENT_INDISPONIVEL"`, `valid: false`, mensagem "UOL Agent não encontrado: exibindo modo compatibilidade (informativo). Nenhuma licença foi verificada." e lista de limitações. A página `/licenca` mostra um painel explicando o que não é verificado.

### 2.2 Erros do agente
- Saída não-JSON, JSON sem `state`, falha de execução ou código de saída inesperado → `state: "ERROR"`, `valid: false`, `mode: "uol-agent"`, mensagem com o motivo e trecho da saída (até 300 caracteres).
- Código de saída 2 (não ativado) com JSON válido → `state: "NOT_ACTIVATED"`, `exit_code: 2`.
- Estados reconhecidos: `ACTIVE`, `NOT_ACTIVATED`, `INVALID`, `EXPIRED`, `SUSPENDED`, `REVOKED`, `REPLACED`, `CANCELLED`, `WRONG_DEVICE`, `UNKNOWN_KEY`, `ERROR`. Em licenças comerciais vitalícias não há data de expiração; `EXPIRED`/`expires_at` permanecem por compatibilidade/legado/testes.

## 3. Limitações honestas desta build

- O status é **informativo**: o dashboard não bloqueia nem libera funcionalidades com base na licença (não há "modo trial" nem bloqueio). A decisão de bloquear pertence ao produto/agente, não a esta build.
- O dashboard não revalida a assinatura da licença; confia no veredito do `uol-agent` instalado na máquina.
- Não há timeout configurável para a execução do agente (um agente travado prenderia a thread da requisição até ser encerrado).
- Sem agente, não há como ativar pelo dashboard: use `uol-agent request` / `uol-agent activate` conforme o contrato UOL e depois clique em "Atualizar status".

## 4. Testes (`tests/license.rs`, 4 testes, sem chaves reais)

| Cenário | Verificação |
|---|---|
| Sem agente (env apontando para caminho inexistente e PATH vazio) | `mode = compatibilidade`, `state = AGENT_INDISPONIVEL`, `valid = false`, limitações presentes |
| Agente falso com `state=ACTIVE` e `valid=true` (script shell) | Campos parseados; argumentos exatos `status --product korvetlia-suite --json`; `activated_by_app=false` |
| Agente falso com `NOT_ACTIVATED` e saída 2 | `state=NOT_ACTIVATED`, `valid=false`, `exit_code=2` |
| Saída inválida / JSON sem `state` / `ACTIVE` com `valid=false` | `state=ERROR` ou `valid=false`; nunca marca válido indevidamente |

Os scripts falsos são criados em diretório temporário com permissão `0755`; nenhuma chave ou licença real é usada.

## 5. Variáveis de ambiente relacionadas

| Variável | Efeito |
|---|---|
| `KORVETLIA_UOL_AGENT` | Caminho do executável do agente; tem prioridade sobre o PATH |
| `PATH` | Usado para localizar `uol-agent` quando a variável acima não é definida |
