# Adaptador de Licenciamento UOL para LibreOffice Basic

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## Arquivos
- `KORVETLIA_UOL.bas` — módulo LibreOffice Basic (sem chave privada, sem rede).
- UOL Agent instalado (Linux: `~/.local/bin/uol-agent`; Windows: `%LOCALAPPDATA%\Korvetlia\UOL\uol-agent.exe`; ou `uol-agent` no PATH).

## Como instalar
1. Ative a licença com o UOL Agent (`uol-agent activate ...`) e confira `uol-agent status --product korvetlia-suite --format kv`.
2. Abra o workbook no LibreOffice Calc. Para macros, salve uma cópia como `.ods`/`.xlsm` habilitado para macros em pasta confiável.
3. `Ferramentas → Macros → Organizar macros → Editar` (no documento) → crie/abra um módulo `Standard` → cole o conteúdo de `KORVETLIA_UOL.bas` (ou importe).
4. Execute `UOL_VerificarLicenca`. O módulo grava as células **C6:C16** da aba `LICENCA` (estado, válido, produto, ID, titular, e-mail, validade, chave, dispositivo, mensagem, verificado em).
5. `UOL_MostrarStatus` exibe um resumo em caixa de diálogo (opcional).

## Comportamento e segurança
- O módulo cria um script temporário mínimo (`/tmp/kv_uol_status.sh` no Linux; `%TEMP%\kv_uol_status.bat` no Windows) contendo apenas a chamada ao Agent com argumentos fixos, redireciona a saída para um arquivo temporário, lê os pares `CHAVE=valor` e atualiza o painel.
- Se o Agent não existir/retornar vazio, o painel fica em modo compatibilidade (`NÃO VERIFICADO`).
- Não contém chaves, não acessa a rede e não recebe dados de usuário para a linha de comando.

## Testes e limitações
- **Não executado em runtime neste ambiente** (adaptador Basic não foi acionado em ambiente gráfico). Revisão por inspeção sintática.
- Requer macros habilitadas e permissão para executar `uol-agent`/scripts temporários. Em ambientes com política restritiva, use o Agent manualmente e preencha o painel se permitido.
- O layout das células C6:C16 é o da versão 1.0.0 do workbook; se a aba for alterada, ajuste o módulo. Os intervalos nomeados `LIC_*` continuam disponíveis para fórmulas.
- A validação criptográfica é feita **pelo Agent**; o adaptador apenas exibe o resultado.
