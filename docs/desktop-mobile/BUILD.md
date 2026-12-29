# Build e execução — 0.3.0

## 1. Pré-requisitos

- **Rust estável** (testado com 1.101.0) e Cargo. O SQLite é compilado junto (`rusqlite` com feature `bundled`) — não é necessário SQLite do sistema.
- **Node.js 22 LTS** e **pnpm 9** para compilar o frontend. (Neste ambiente nada foi instalado globalmente: Node foi baixado para `/tmp/opencode/node` e pnpm para `/tmp/opencode/npm-global`.)
- **Google Chrome/Chromium** (opcional) apenas para o smoke visual.
- Nenhum header GTK/WebKitGTK é necessário nesta build (não há Tauri).

## 2. Ordem de build (importante)

O backend embute `frontend/dist` em tempo de compilação (`include_dir!`). Portanto **compile o frontend antes do Rust**:

```bash
cd apps/korvetlia-suite-dashboard/frontend
pnpm install --frozen-lockfile
pnpm build                      # gera dist/ (index.html + assets)

cd ../src-tauri
cargo build                     # debug
# ou: cargo build --release     # otimizado (não executado nesta máquina)
```

Se `frontend/dist` não existir, o `cargo build` falha com erro de leitura do diretório embutido (`include_dir!`). Isso é intencional: não há UI de fallback remota.

### 2.1 Metadados compartilhados (`shared/dashboard/`)

Já versionados:
- `calculators.json` e `entities.json` — gerados de `01_PRODUCAO/KORVETLIA_SUITE/data_model/schema.json` por `python3 apps/korvetlia-suite-dashboard/scripts/extract_schema.py` (executar na raiz do repositório `korvetlia-suite`).
- `library.json` — catálogo autoral de templates/kits/componentes gerado por `python3 apps/korvetlia-suite-dashboard/scripts/build_library.py`.

Reexecute os scripts apenas se alterar o schema ou o catálogo; os arquivos gerados são embutidos no binário.

## 3. Execução

```bash
./src-tauri/target/debug/korvetlia-suite-dashboard            # abre navegador em http://127.0.0.1:7878
./src-tauri/target/debug/korvetlia-suite-dashboard --no-open --port 7900 --data-dir /tmp/kv-data
./src-tauri/target/debug/korvetlia-suite-dashboard demo-data --data-dir /tmp/kv-demo   # dados fictícios (banco sem clientes)
./src-tauri/target/debug/korvetlia-suite-dashboard version
```

| Opção / variável | Descrição |
|---|---|
| `--port N` / `KORVETLIA_PORT` | Porta local (padrão 7878; se ocupada, tenta as 19 seguintes) |
| `--data-dir DIR` / `KORVETLIA_DATA_DIR` | Diretório de dados (padrão `~/.local/share/korvetlia-suite-dashboard` ou `$XDG_DATA_HOME/...`) |
| `--no-open` / `KORVETLIA_NO_BROWSER=1` | Não tenta abrir o navegador |
| `KORVETLIA_UOL_AGENT` | Caminho do binário `uol-agent` legado (opcional; senão procura no `PATH`) |
| `KORVETLIA_UOL_KEYRING` | Caminho de keyring público alternativo para verificação do serial (padrão: keyring dev embutido) |
| `KORVETLIA_UPDATER_MODE` | `assistida` \| `manual` \| `desativada` (padrão `desativada`) |
| `KORVETLIA_UPDATER_PUBLIC_KEY` | Chave pública Ed25519 em hex (padrão: chave de desenvolvimento) |

O binário escuta **somente** `127.0.0.1`. Para encerrar: `Ctrl+C`.

## 4. Desenvolvimento do frontend

```bash
cd frontend
pnpm dev     # http://localhost:5173 com proxy /api -> http://127.0.0.1:7878
```
Suba o backend em `--port 7878 --no-open` em outro terminal. Para desenvolvimento dentro de ambientes sem Node global, use os caminhos locais (ex.: `export PATH=/tmp/opencode/node/bin:/tmp/opencode/npm-global/bin:$PATH`).

## 5. CI

`.github/workflows/dashboard-ci.yml` (permissões `contents: read`; sem release/deploy):
1. checkout; setup Node 22 + pnpm 9; `pnpm install --frozen-lockfile`; `pnpm build` no frontend;
2. setup Rust estável com `rustfmt` e `clippy`; `cargo fmt --check`; `cargo clippy --all-targets -- -D warnings`; `cargo test --locked` em `src-tauri/`;
3. `bash scripts/smoke.sh` (API; smoke visual é pulado se Chrome não existir no runner).

## 6. Limpeza / artefatos

Não versionar: `frontend/node_modules`, `frontend/dist`, `src-tauri/target`, bancos `*.db*`, `backups/`, diretórios de dados. Versionar: `Cargo.lock`, `pnpm-lock.yaml`, `shared/dashboard/*.json`, fontes e docs. O `.gitignore` do app cobre esses itens.
