# Uso em telas pequenas e situação mobile (0.1.0)

## 1. O que funciona hoje (navegador)

A UI é responsiva e foi verificada em viewport mobile (390×844, Chrome headless) em Dashboard, Dados/Clientes, Calculadora, Execução de kit e Kits. Evidências: `screenshots/12-dashboard-mobile.png` a `16-kits-mobile.png` e `screenshots/ui-smoke-report.json` (sem erros de console e sem overflow horizontal).

- **≤ 900 px:** a sidebar vira **drawer** off-canvas (abre pelo botão ☰ na topbar ou pelo item "Mais" da barra inferior); a barra de navegação inferior fixa oferece Início, Dados, Calculadora, Kits e Mais; o conteúdo ganha padding inferior para não ficar sob a barra; tabelas rolam horizontalmente dentro do próprio card (a página não rola lateralmente).
- **≤ 640 px:** KPIs, gráficos, grids de cards e formulários passam a uma coluna; modais viram painéis inferiores (largura total, bordas arredondadas no topo); botões de ação ocupam a largura; filtros empilham.
- **Toques/alvos:** botões com altura mínima confortável (≈34 px ícone / 36–40 px botão), barra inferior com 64 px, `env(safe-area-inset-bottom)` respeitado.
- **Gráficos ECharts:** redimensionam via `ResizeObserver`; em telas estreitas ficam empilhados em largura total.
- **Execução de kit no celular:** checklist com evidência por item, formulário dinâmico e relatório foram exercitados no viewport mobile (tela 15).

## 2. Como acessar do celular

O servidor escuta **somente em `127.0.0.1`** (requisito de segurança). Portanto:
- No próprio dispositivo (desktop/tablet com navegador): abra `http://127.0.0.1:7878`.
- Em um celular na mesma rede: **não há acesso de rede nesta build** (não há opção para escutar em `0.0.0.0`, nem túnel). O uso móvel hoje é via navegador do próprio dispositivo (ex.: tablet 2-em-1, ou celular com o runtime Linux via Termux/proot — não testado).

## 3. O que NÃO existe (pendente)

- **App Android/iOS nativo** (Tauri mobile ou equivalente). Não foi compilado nem testado.
- **PWA instalável** (manifest + service worker + cache offline): não implementado; a UI já é 100% local quando servida pelo binário, mas não há instalação na tela inicial.
- **Escuta em rede local / pareamento**: não implementado (exigiria autenticação, TLS e política de firewall — fora do escopo desta build single-user).
- **Sincronização entre dispositivos**: inexistente; o banco é local por design.
- **Notificações push / câmera / upload de arquivos nativo**: inexistente.

## 4. Roadmap sugerido para mobile
1. Empacotar o frontend como PWA (manifest, ícones, service worker) mantendo o backend local embutido em um shell Tauri mobile.
2. Definir modelo de dados remoto/offline-sync **somente se** houver requisito de multi-dispositivo (hoje o produto é offline-first por dispositivo).
3. Testes em WebView Android (Chrome) e iOS (WKWebView) reais — não executados neste ambiente.

Ver também `PARITY_GAPS.md` §2.1.
