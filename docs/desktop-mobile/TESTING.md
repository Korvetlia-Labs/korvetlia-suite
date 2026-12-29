# Testes e evidências de verificação — Dashboard 0.3.0

Resultados obtidos nesta máquina (Linux x86_64) em 29/12/2026. Nenhum teste faz chamadas de rede.

## 1. Backend Rust — 49 testes de integração (11 suítes) + 8 unitários

```bash
cd apps/korvetlia-suite-dashboard/frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
```

| Suíte | Testes | O que cobre |
|---|---|---|
| `tests/backup.rs` | 3 | roundtrip de backup/restauração com cópia pré-restauração; adulteração SHA-256; manifesto |
| `tests/calculators.rs` | 6 | 45/45 calculadoras com valores de referência, casos-limite, memória/interpretação/avisos |
| `tests/crud_domain.rs` | 9 | migrações/seed; CRUD e validações; dinheiro em centavos; totais; estoque; CRM; financeiro; dashboard |
| `tests/http_api.rs` | 2 | roteamento completo da API sem socket, incluindo licença/device/keyring/serial/ativar e export/import planilha |
| `tests/interchange.rs` | 3 | parser CSV; CSV dry-run/confirmação/backup/upsert; JSON roundtrip e exportação total |
| `tests/library.rs` | 5 | templates (16), kits (11), builder, execução ponta a ponta e atraso |
| `tests/license.rs` | 4 | modo compatibilidade sem agente; agente falso ACTIVE/NOT_ACTIVATED/saída inválida |
| `tests/serial_activation.rs` | 3 | keyring embutido somente público; ativação por serial ponta a ponta + campos de Minha Licença; rejeição de serial inválido/adulterado/dispositivo errado/produto errado/não vitalício/expirado/suspenso/revogado/chave desconhecida |
| `tests/updater.rs` | 5 | base64/key_id; manifesto válido; adulterações; hash de artefato; modos |
| `tests/parity.rs` | 4 | novos módulos (cotações, depósitos, inventário, BOM, produção, fiscal, pessoas, caixa/transferências/orçamento, apontamentos), relatórios/CSV/PDF nativos, modelos CSV, exportação das novas abas e efeitos automáticos idempotentes de pedidos/compras |
| `tests/workbook.rs` | 5 | estrutura 139 abas e modo vazio sem dados; exportação com dados (clientes, pedidos/itens, templates, kits, POPs, data real com estilo DD/MM/AAAA); ODS nativo reaberto no LibreOffice; roundtrip de importação com preview/aplicação/backup automático/reimportação idempotente/arquivo inválido; rejeição de IDs duplicados |
| unitários (`lib`) | — | fingerprint `uol-hw-v1` vetor fixo/componentes; serial KVS1; helpers de planilha/data |

Saída: `test result: ok` em todas as suítes; `cargo clippy --all-targets -- -D warnings` sem avisos; `cargo fmt --check` ok.

## 2. Frontend

```bash
cd apps/korvetlia-suite-dashboard/frontend
pnpm build   # tsc --noEmit && vite build
```

TypeScript strict sem erros; Vite 6.4.6 gera `dist/` (CSS ~45 kB, JS ~961 kB / ~299 kB gzip). Nenhum recurso remoto no HTML final.

## 3. Smoke de API + UI (`scripts/smoke.sh`)

```bash
bash scripts/smoke.sh /caminho/para/screenshots
```

O script cria diretório temporário, roda `demo-data`, instala um **agente falso de teste** (fixture ACTIVE) para exercitar as telas protegidas e a exportação/importação, sobe o binário em porta livre e executa **44 verificações de API**: health, meta, dashboard, CRUD/validações, pedido/saldo derivados, calculadoras C01/T02, templates, kits, execução/relatório, licença (fixture legado ACTIVE + política vitalícia), device (Computer ID `uol-hw-v1`), keyring público, workbook info (137 abas/38 entidades), export XLSX completo vazio, import preview roundtrip, import sem confirmação recusado, updates/verify, backups criar/listar/baixar/recusar restauração, CSV export/import, HTML/CSP/cabeçalhos.

Resultado registrado: **45/45 verificações de API OK** e **25/25 telas OK** (após adicionar `/relatorios`) (desktop + mobile, sem erros de console, sem overflow horizontal). Relatório em `docs/desktop-mobile/screenshots/ui-smoke-report.json`.

### 3.1 Smoke visual (`scripts/ui-smoke.mjs`)

Chrome headless via CDP (WebSocket nativo do Node 22, sem npm adicional). Rotas cobertas (desktop 1440×1000): `/`, `/calculadoras/C01`, `/templates`, `/kits/KIT-MEI-ABERTURA`, `/execucoes`, `/execucoes/EXE-0001`, `/dados/clients`, `/dados/orders`, `/licenca` (Minha Licença ativa), `/backup`, `/atualizacoes`, `/planilha/exportar`, `/planilha/importar`, `/documentos`, `/ajuda`, `/configuracoes`. Mobile 390×844: `/`, `/dados/clients`, `/calculadoras/C06`, `/execucoes/EXE-0001`, `/kits`, `/licenca`, `/planilha/exportar`, `/ajuda`.

### 3.2 Fluxo real de ativação por serial (verificação manual em Chrome headless/CDP)

Servidor local sem agente sobre banco demo, com serial dev emitido pelo License Manager privado para o Computer ID desta máquina:
1. Gate `Ativar Korvetlia Suite` exibiu `COPIAR CÓDIGO DO DISPOSITIVO` e código de 64 hex (`589d418e9cad…`). A ativação foi subsequentemente validada também com a chave UOL de **produção** `key_3b2af21d4909fc85` (backup `.uolbackup` de produção restaurado em ambiente limpo → emissão → serial KVS1 → ativação no Dashboard).
2. Preenchimento do serial e clique em `ATIVAR LICENÇA` → dashboard liberado (`Visão executiva`).
3. `/api/license/status` retornou `state=ACTIVE`, `valid=true`, `mode=serial`, `modality=Vitalícia`, `expiration_label=Sem expiração`, `payment_policy=Pagamento único`, componentes e `activated_at`.
4. `/licenca` exibiu Minha Licença com `LIC-661C978529AD`, Vitalícia, Sem expiração, Pagamento único, Atualizações vitalícias gratuitas.
5. `activation.json` com permissão `0600` (diretório `0700`); `POST /api/export/workbook` com dados retornou XLSX válido (5.724.843 bytes).

## 4. License Manager privado

`cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace` e `cargo build --release --locked` executados com sucesso (commit `87e3250`). Testes específicos: serial KVS1 (uol-protocol), CLI/HTTP de emissão de serial com auditoria (`license.serial_issued`), permissão `0600` do backup externo `--out`, ausência de resíduos `.restore-candidate-*` após restauração, e salvaguardas de backup/restauração existentes (12 testes de serviço + 5 unitários de criptografia + E2E). Auditoria manual do `.uolbackup`: restauração em instalação limpa, chaves/seriais/ativações/histórico preservados e emissão de nova licença após restauração.

## 5. O que NÃO foi testado
- Cliques/formulários E2E de todas as telas (apenas fluxo crítico de ativação/exportação e API/scripts).
- Builds Windows/macOS/Android/iOS, shell Tauri, empacotamento e assinatura de código.
- Excel Desktop, OnlyOffice, WPS e apps móveis de planilha; a planilha foi homologada em LibreOffice Calc 26.2 (Linux) + calamine.
- Chave/keyring UOL de produção já gerada e testada; a chave privada permanece apenas em `.korvetlia-private/lm-prod/`.
- Atualizador com rede/download/instalação/rollback.
- Carga/estresse, concorrência pesada, fuzzing, testes de penetração e `cargo audit`/`pnpm audit`.
- Testes adicionais do License Manager: múltiplos administradores/alteração de senha, backup com linhas em `activation_requests`/`support_cases`, banco próximo de 512 MiB, restauração em Windows.
