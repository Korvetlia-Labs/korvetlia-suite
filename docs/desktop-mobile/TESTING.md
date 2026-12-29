# Testes e evidências de verificação — 0.1.0

Todos os resultados abaixo foram obtidos executando os comandos nesta máquina (Linux x86_64), em 29/12/2026. Nenhum teste faz chamadas de rede.

## 1. Backend Rust — 37 testes, 8 suítes

Pré-requisito: `frontend/dist` existente (o binário embute a UI com `include_dir!`). Comandos:

```bash
cd apps/korvetlia-suite-dashboard/frontend && pnpm install && pnpm build
cd ../src-tauri
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
```

| Suíte | Testes | O que cobre |
|---|---|---|
| `tests/backup.rs` | 3 | roundtrip de backup/restauração com cópia pré-restauração; detecção de backup adulterado (SHA-256) e recusa de restauração; consistência do manifesto |
| `tests/calculators.rs` | 6 | 45/45 calculadoras com valores de referência (>55 verificações numéricas + 4 textuais); casos-limite (markup negativo, deduções ≥100%, taxa zero, fluxo zero, quantidades zero, ABC B/C); memória/interpretação/avisos; validação de entradas; ausência de avisos de fórmula |
| `tests/crud_domain.rs` | 9 | migrações e seed; CRUD + validações (obrigatório, tipo, data, opção, e-mail, FK, ID duplicado, campo derivado, update/delete, auditoria, listagem/filtros/paginação, opções); dinheiro em centavos e arredondamento; totais de pedidos/itens; saldo de estoque derivado; CRM (probabilidade ponderada, pipeline, dias em aberto); financeiro (parciais, situação, aging, juros/multa, contas, cancelamento); dashboard com dados reais e séries |
| `tests/http_api.rs` | 2 | roteamento completo da API sem socket (health, meta, CRUD, dashboard, calculadoras, templates, kits, execuções, licença, updates, export/import, backups, auditoria, 404/405/422); seed de demonstração e consistência do dashboard |
| `tests/interchange.rs` | 3 | parser CSV (aspas, `;`, `,`, BOM, quebras de linha); CSV dry-run/confirmação/backup/upsert/erros; roundtrip JSON e CSV; exportação total |
| `tests/library.rs` | 5 | catálogo de templates (16) e filtros; instalar/personalizar/duplicar/desinstalar/rebase com preservação e descarte de personalizações; catálogo de kits (11) e integridade de componentes; builder (criar/derivar/adicionar/editar/reordenar/remover/versionar); execução ponta a ponta (formulário validado, checklist com evidência, conclusão bloqueada, relatório) e detecção de atraso com data de referência |
| `tests/license.rs` | 4 | modo compatibilidade sem agente; agente falso ACTIVE + argumentos exatos; NOT_ACTIVATED (exit 2); saída inválida/JSON sem state/ACTIVE com valid=false |
| `tests/updater.rs` | 5 | base64 e `key_id`; manifesto válido; adulterações (conteúdo, hash, assinatura, chave errada, produto, formato); hash de artefato divergente; modos e `status_json` |

Saída resumida da última execução: `test result: ok` em todas as suítes; `cargo clippy --all-targets -- -D warnings` sem avisos; `cargo fmt --check` ok.

## 2. Frontend

```bash
cd apps/korvetlia-suite-dashboard/frontend
pnpm build        # tsc --noEmit && vite build
```

- TypeScript strict com `noUnusedLocals`/`noUnusedParameters`/`noFallthroughCasesInSwitch` — sem erros.
- Build Vite: `dist/index.html`, CSS (~39 kB) e JS (~906 kB, ~286 kB gzip), logos locais. Nenhum recurso remoto no HTML final.

## 3. Smoke de API + UI (`scripts/smoke.sh`)

```bash
bash scripts/smoke.sh ../../docs/desktop-mobile/screenshots
```

O script cria um diretório temporário, roda `demo-data`, sobe o binário em porta livre, executa **38 verificações de API** (health, meta, dashboard, CRUD/validação, pedido derivado, saldo derivado, calculadoras C01/T02, templates instalar/personalizar, kits derivar/adicionar/versionar, execução + formulário + bloqueio de conclusão + relatório, licença, updates + verify, backups criar/listar/baixar/recusar restauração sem confirmação, export CSV, import simular/confirmar, index HTML, CSP/cabeçalhos) e, havendo Chrome + Node, roda o smoke visual.

Resultado registrado: **38/38 verificações de API OK** e **16/16 telas OK**.

### 3.1 Smoke visual (`scripts/ui-smoke.mjs`)

- Dirige o Chrome headless via CDP (WebSocket nativo do Node 22, sem dependências npm adicionais).
- Para cada rota: aplica viewport (desktop 1440×1000/1100; mobile 390×844 com touch), navega, aguarda os textos esperados (comparação case-insensitive), coleta `Runtime.exceptionThrown`, `console.error` e `Log.entryAdded` de nível error, verifica overflow horizontal (`scrollWidth > innerWidth + 2`) e captura screenshot (página inteira no desktop; viewport no mobile).
- Saída: `docs/desktop-mobile/screenshots/ui-smoke-report.json` e 16 PNGs (`01-…` a `16-…`).

Rotas cobertas: `/`, `/calculadoras/C01`, `/templates`, `/kits/KIT-MEI-ABERTURA`, `/execucoes`, `/execucoes/EXE-0001`, `/dados/clients`, `/dados/orders`, `/licenca`, `/backup`, `/atualizacoes` (desktop) e `/`, `/dados/clients`, `/calculadoras/C06`, `/execucoes/EXE-0001`, `/kits` (mobile).

## 4. O que NÃO foi testado automaticamente
- Cliques/formulários E2E interativos (o smoke visual valida renderização e dados; as mutações foram exercitadas via API/curl e pelos testes Rust).
- Builds Windows/macOS/Android/iOS e shell Tauri.
- Testes com agente UOL real (apenas scripts falsos; não há licença/chave real no ambiente).
- Carga/estresse, concorrência pesada, fuzzing e auditoria de segurança externa.
- `cargo audit` / `pnpm audit` (não executados).
