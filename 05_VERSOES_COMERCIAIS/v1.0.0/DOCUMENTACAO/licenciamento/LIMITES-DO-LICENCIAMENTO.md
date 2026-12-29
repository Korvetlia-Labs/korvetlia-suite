# LIMITES DO LICENCIAMENTO EM AMBIENTES NÃO SUPORTADOS

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Matriz de capacidade de licenciamento

| Ambiente | Painel `LICENCA` | Verificação criptográfica | Observação |
|---|---|---|---|
| Excel Desktop Windows + adaptador + UOL Agent | Sim, atualizado pela macro | Sim (via Agent) | Ambiente suportado; macro não testada em execução neste ambiente |
| LibreOffice Calc Windows/Linux + adaptador + UOL Agent | Sim, atualizado pela macro | Sim (via Agent) | Ambiente suportado; adaptador dependente de macros/homologação |
| Excel/LibreOffice sem macros ou sem Agent | Informativo (estado padrão `NÃO VERIFICADO`) | Não | **Modo compatibilidade** |
| OnlyOffice / WPS Office | Informativo | Não | Sem suporte a macros/Agent; valide também fórmulas/gráficos |
| Excel Mobile / Google Sheets / apps móveis | Informativo | Não | Edição/visualização pode variar; painéis `MOB_*` para telas pequenas |
| Visualizadores/PDF | Não aplicável | Não | PDF é somente leitura |

## 2. O que o produto não afirma

- Não afirma que o arquivo seja criptografado ou imune a cópia/edição.
- Não afirma que o licenciamento impeça uso não autorizado em aplicativos móveis, visualizadores ou planilhas sem macros/Agent.
- Não afirma conformidade com uma especificação UOL externa que não foi fornecida no ambiente (o contrato implementado está documentado e é a referência desta versão).
- Não afirma que suspensão/revogação se propague on-line a clientes offline.

## 3. Comportamento esperado em modo compatibilidade

1. Abrir o workbook normalmente (sem macros) em Excel, LibreOffice, OnlyOffice, WPS ou mobile.
2. O painel `LICENCA` exibe `NÃO VERIFICADO`, `LIC_VALIDO=NAO` e mensagem explicativa.
3. Todas as funcionalidades de gestão permanecem disponíveis; nenhuma depende do licenciamento para calcular.
4. Para ativar/validar no desktop suportado, siga `ATIVACAO-PASSO-A-PASSO.md`.

## 4. Riscos e mitigação

- **Cópia não autorizada:** use controles contratuais, acesso restrito a arquivos e, se necessário, criptografia de disco/pasta.
- **Perda de dispositivo:** substituição de licença depende de caso de suporte; mantenha o `.uollic` e o ID da licença guardados.
- **Keyring de produção:** o Agent distribuído deve ser compilado/empacotado com a chave pública de produção gerada em ambiente seguro; o pacote de cliente desta versão não contém chave pública de produção (use `--keyring` em desenvolvimento/testes).
- **Macros bloqueadas por política:** o administrador de TI pode liberar a pasta/arquivo confiável ou usar o Agent manualmente (`uol-agent status --format kv`, conferir e digitar os valores no painel, se a política permitir).
