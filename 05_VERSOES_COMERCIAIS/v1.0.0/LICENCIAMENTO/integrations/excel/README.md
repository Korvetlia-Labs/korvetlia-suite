# Adaptador de Licenciamento UOL para Microsoft Excel

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## Arquivos
- `KORVETLIA_UOL.bas` — módulo VBA (sem chave privada, sem rede, sem shell livre).
- O UOL Agent (`uol-agent.exe`) deve ser instalado no computador (ex.: `%LOCALAPPDATA%\Korvetlia\UOL\uol-agent.exe`).

## Como instalar
1. Instale o UOL Agent e ative a licença (`uol-agent activate ...`). Confira com `uol-agent status --product korvetlia-suite --format kv`.
2. Abra o workbook no Excel **habilitado para macros** (salve uma cópia como `.xlsm`; o `.xlsx` oficial não contém macros).
3. `Alt+F11` → Inserir → Módulo → Arquivo → Importar arquivo → selecione `KORVETLIA_UOL.bas`.
4. Salve como `.xlsm` em pasta confiável. Crie um botão na aba `LICENCA` apontando para `UOL_VerificarLicenca` (opcional).
5. Execute `UOL_VerificarLicenca`. O módulo chama o Agent, interpreta as linhas `LIC_*` e grava nas células nomeadas `LIC_ESTADO`, `LIC_VALIDO`, `LIC_PRODUTO`, `LIC_ID`, `LIC_TITULAR`, `LIC_EMAIL`, `LIC_VALIDADE`, `LIC_CHAVE`, `LIC_DISPOSITIVO`, `LIC_MENSAGEM`, `LIC_VERIFICADO_EM` (aba `LICENCA`, coluna C, linhas 6–16).

## Comportamento e segurança
- Se o Agent não existir, não retornar dados ou a macro estiver bloqueada, o painel fica em modo compatibilidade (`NÃO VERIFICADO`/`ERRO`) com mensagem explicativa.
- O módulo **não contém chaves**, não acessa a internet e não executa comandos arbitrários: apenas `"<caminho do agent>" status --product korvetlia-suite --format kv`.
- A macro desprotege a aba `LICENCA` apenas durante a escrita e a reprotege ao final (proteção sem senha, contra edição acidental).
- `UOL_MostrarStatus` exibe um resumo; `UOL_AbrirPainel` ativa a aba.

## Testes e limitações
- **Não executado em runtime neste ambiente** (sem Microsoft Excel). Revisão por inspeção sintática.
- Requer Excel desktop no Windows com `WScript.Shell` e política de macros permitindo o arquivo/pasta. Em macOS o `WScript.Shell` não está disponível; adapte ou use o Agent manualmente.
- O resultado depende do Agent e do keyring público confiável; a validação criptográfica é feita **pelo Agent**, nunca pela macro.
- O adaptador não substitui o Agent e não funciona em aplicativos móveis/visualizadores.

## Solução de problemas
- `ERRO`/`NÃO VERIFICADO`: confirme `uol-agent status --product korvetlia-suite --format kv` no Prompt de Comando; verifique o caminho do executável e se as macros estão habilitadas.
- Células não atualizam: confira se os nomes definidos `LIC_*` existem (Fórmulas → Gerenciador de Nomes) ou se a aba `LICENCA` foi renomeada.
- `WRONG_DEVICE`/`UNKNOWN_KEY`/`EXPIRED`: ver `04_DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md`.
