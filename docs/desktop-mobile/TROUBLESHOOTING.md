# Solução de problemas — 0.1.0

| Sintoma | Causa provável | Solução |
|---|---|---|
| `cargo build` falha em `include_str!`/`include_dir!` (arquivo ou diretório não encontrado) | `frontend/dist` ou `shared/dashboard/*.json` ausentes | Compile a UI antes (`cd frontend && pnpm install && pnpm build`) e confirme os arquivos em `shared/dashboard/`. Ver `BUILD.md` §2. |
| `pnpm: command not found` / `node: command not found` | Node/pnpm não instalados globalmente | Use instalação local (ex.: baixar Node 22 em `/tmp/opencode/node` e `npm install -g pnpm@9` com prefixo local) e ajuste o `PATH`. |
| Porta 7878 em uso | Outra instância ou serviço | O app tenta automaticamente as 19 portas seguintes; ou use `--port N`. A URL real é impressa ao iniciar. |
| Navegador não abre | Ambiente headless/sem `xdg-open` | Acesse manualmente a URL impressa (`http://127.0.0.1:<porta>`). Use `--no-open` para evitar tentativas. |
| Página em branco / "Não foi possível falar com o servidor local" | Backend encerrado ou porta errada | Verifique `curl http://127.0.0.1:<porta>/api/health`; reinicie o binário e recarregue. |
| Gráficos não aparecem | Canvas bloqueado por política do navegador/extensão | Use Chrome/Chromium/Firefox atualizados; a CSP permite `script-src 'self'` e `canvas` sem restrição adicional. |
| Licença em "Modo compatibilidade" | `uol-agent` não encontrado | Instale o binário `uol-agent` no `PATH` ou defina `KORVETLIA_UOL_AGENT=/caminho/absoluto/uol-agent` antes de iniciar; clique em "Atualizar status". Ver `LICENSING.md`. |
| Licença em `ERROR` | Agente respondeu algo diferente de JSON válido | Teste no terminal: `uol-agent status --product korvetlia-suite --json`. Confira se o binário é o cliente UOL correto e tem permissão de execução. |
| "Verificação de atualizações ainda não habilitada nesta build" | Comportamento esperado | Não há cliente de rede nesta versão. O modo `desativada` não faz verificação; `assistida`/`manual` só reportam a pendência. Ver `UPDATER.md`. |
| Restauração recusada com 422 "confirmação explícita" | Falta `confirm: true` (UI: caixa de confirmação) | Marque a confirmação na UI ou envie `{"confirm": true}` na API. |
| Restauração recusada com "SHA-256 divergente" | Backup corrompido ou editado | O arquivo não é confiável; use outro backup listado como "íntegro". Nada foi alterado. |
| "Operação bloqueada … registro referenciado por outros cadastros" (409) | Exclusão bloqueada por FK (`ON DELETE RESTRICT`) | Exclua/desvincule primeiro os registros dependentes (ex.: itens do pedido, liquidações do título, instâncias do template). Kits com execuções devem ser arquivados em vez de excluídos. |
| "Modelo integrado não pode ser editado/excluído" (409) | Proteção do catálogo integrado | Use "Duplicar como modelo personalizado" / "Derivar" e edite a cópia. |
| Importação acusa "Referência inexistente" | FK aponta para ID que não existe (ex.: `id_cliente` errado) | Importe primeiro a entidade referenciada ou corrija o ID; use a simulação para ver a linha e o campo. |
| Importação rejeita coluna desconhecida | Cabeçalho CSV fora do padrão de chaves | Exporte o JSON da entidade como modelo de colunas; cabeçalhos usam as chaves (`nome`, `preco_custo`, …), não os rótulos. |
| Valores monetários multiplicados/fracionados ao importar | CSV com separador decimal ambíguo | Prefira `1234.56` (ponto) ou `1.234,56` (pt-BR). Evite `1,234.56`. |
| Percentual aparece como 0,15 em vez de 15% | `percent` é fração no banco/API | Na UI o campo é editado em % (15 → 0,15). Em CSV/JSON use fração (0.15). |
| Calculadora mostra aviso "abaixo do mínimo recomendado" | Entrada fora dos limites do schema | É apenas aviso (validação branda, igual à planilha); o cálculo prossegue. Texto não numérico gera erro 422. |
| Execução não conclui ("obrigatórios pendentes") | Componentes obrigatórios sem conclusão | Conclua todos os itens obrigatórios (checklist: marcar subitens; formulário: enviar respostas; demais: botão de concluir). Componentes opcionais podem ficar pendentes. |
| "Esta execução já foi concluída…" (409) | Execução concluída/cancelada é imutável | Inicie nova execução do kit ou use execuções em andamento. |
| Banco de dados em local inesperado | `--data-dir`/`KORVETLIA_DATA_DIR`/`XDG_DATA_HOME` | A página Backup exibe o diretório em uso; o log de inicialização também. |
| Precisa recuperar dados após erro | — | Ver `BACKUP_RECOVERY.md` §5 (restauração manual de `korvetlia.db` ou `pre-restauração`). |

Para problemas não listados, verifique o log do processo (`<data-dir>` não guarda log por padrão; redirecione `stdout/stderr` ao iniciar) e o `audit_log` em `/auditoria`.
