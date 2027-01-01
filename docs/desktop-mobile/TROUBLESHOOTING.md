# Solução de problemas — 0.3.0

| Sintoma | Causa provável | Solução |
|---|---|---|
| `cargo build` falha em `include_str!`/`include_dir!` (arquivo ou diretório não encontrado) | `frontend/dist` ou `shared/dashboard/*.json` ausentes | Compile a UI antes (`cd frontend && pnpm install && pnpm build`) e confirme os arquivos em `shared/dashboard/`. Ver `BUILD.md` §2. |
| `pnpm: command not found` / `node: command not found` | Node/pnpm não instalados globalmente | Use instalação local (ex.: baixar Node 22 em `/tmp/opencode/node` e `npm install -g pnpm@9` com prefixo local) e ajuste o `PATH`. |
| Porta 7878 em uso | Outra instância ou serviço | O app tenta automaticamente as 19 portas seguintes; ou use `--port N`. A URL real é impressa ao iniciar. |
| Navegador não abre | Ambiente headless/sem `xdg-open` | Acesse manualmente a URL impressa (`http://127.0.0.1:<porta>`). Use `--no-open` para evitar tentativas. |
| Página em branco / "Não foi possível falar com o servidor local" | Backend encerrado ou porta errada | Verifique `curl http://127.0.0.1:<porta>/api/health`; reinicie o binário e recarregue. |
| Gráficos não aparecem | Canvas bloqueado por política do navegador/extensão | Use Chrome/Chromium/Firefox atualizados; a CSP permite `script-src 'self'` e `canvas` sem restrição adicional. |
| Tela "Ativar Korvetlia Suite" na abertura | Dispositivo ainda sem ativação local válida (gate de primeira execução) | Copie o Computer ID, solicite o serial ao suporte oficial e cole em **Ativar Korvetlia Suite** → **ATIVAR LICENÇA**. Ver `LICENSING.md`. |
| Serial rejeitado (WRONG_DEVICE/FORMAT/BAD_SIGNATURE/UNKNOWN_KEY/NOT_LIFETIME) | Serial de outro dispositivo, alterado, chave desconhecida ou não vitalício | Confira se copiou o serial completo sem editar; gere o Computer ID atual e solicite novo serial ao suporte. A mensagem mostra o código do erro. |
| Exportação/Importação retorna 403 `LICENSE_REQUIRED` | Licença não está ativa neste dispositivo | Ative por serial em `/licenca`; a planilha já exportada continua funcionando sem segunda ativação. |
| Exportação ODS retorna 503 | LibreOffice (`soffice`) não instalado localmente | Instale o LibreOffice para conversão ODS nativa ou exporte em XLSX. |
| Importação recusa planilha (422) | IDs duplicados, valores inválidos ou arquivo fora do template/mapeamento | Veja os erros na pré-visualização, corrija a planilha e analise novamente; nada foi gravado. |
| Licença legada em modo compatibilidade | `uol-agent` opcional não encontrado | O fluxo principal é a ativação por serial no Dashboard; o agente legado só é consultado se não houver ativação local. |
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


## UNKNOWN_KEY — política 0.6.0

A mensagem atual explica em linguagem simples que o aplicativo não reconhece a chave que assinou a licença e lista as chaves confiáveis com status. Verifique:
1. Se está usando o Dashboard 0.6.0 (keyring embutido com `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED, `key_0d4fd685edbeda4f` RETIRED).
2. Se o License Manager 1.2.0 está usando a chave ACTIVE `key_995abcc12b90699f` para emitir os artefatos.
3. Se o keyring exportado pelo LM (`keyring export`) é idêntico ao `shared/dashboard/kva-keyring.json` embutido; divergência exige nova compilação/release do Dashboard.
4. Se o erro cita a chave revogada `key_e4b04fd4247805e9`, os artefatos antigos assinados por ela não são mais aceitos: emita novo KVS2/KVA com a chave ACTIVE. Não reative uma chave REVOKED.
5. `KORVETLIA_KVA_KEYRING` serve apenas para testes/diagnóstico; não é correção para instalações de usuários.

Outros erros: `REVOKED_KEY`/`REVOKED` (chave ou licença revogada; gere nova licença/KVA e importe a KRL mais recente), `WRONG_INSTALLATION`/`WRONG_DEVICE`/`NO_INSTALLATION` (gere novo KVR neste dispositivo e peça nova KVA), `LEGACY_FORMAT` (KVS1/ACT/LIC/REQ não ativam; use KVS2), `BAD_SIGNATURE`/`CORRUPT` (arquivo alterado; peça nova cópia), `EXPIRED`, `KRL_ROLLBACK` (use KRL mais recente). A Ajuda integrada possui busca, solução de problemas e glossário.
