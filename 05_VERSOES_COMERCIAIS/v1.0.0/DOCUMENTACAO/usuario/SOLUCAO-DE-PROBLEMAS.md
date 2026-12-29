# SOLUÇÃO DE PROBLEMAS — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Consulte também `00_AJUDA` na planilha e o `MANUAL-COMPLETO.md`.

## 1. Perguntas frequentes de operação

| Sintoma | Causa provável | Solução |
|---|---|---|
| Célula de fórmula não aceita digitação | Coluna calculada e protegida (cinza-prata) | Não digite nela. Altere os dados de entrada ou desproteja conscientemente em Revisão → Desproteger Planilha (sem senha) |
| ID fica vermelho | ID duplicado ou vínculo estrangeiro inexistente | Verifique se o ID já existe ou se o cadastro referenciado (cliente, produto, conta etc.) foi cadastrado com o mesmo código |
| Campo fica amarelo | Campo obrigatório vazio em linha iniciada | Preencha o campo ou remova a linha |
| Pedido não aparece nas vendas/dashboard | Status diferente de `Faturado`/`Entregue` | Altere o status após faturar/entregar; confira se há itens vinculados e datas dentro do período do filtro |
| Pedido não baixou estoque | Status não faturado/entregue, item tipo `Serviço`, ou código de produto inexistente | Confira status, tipo do item e cadastro `VEN_PRODUTOS`; a coluna `DESCRICAO` mostra "NÃO ENCONTRADO" se o código estiver errado |
| Compra não entrou no estoque | Status diferente de `Recebida` | Marque `Recebida` e informe `DATA_RECEBIMENTO`; confira o produto |
| Compra não gerou conta a pagar | Status `Solicitada`, `Em cotação` ou `Cancelada`; parcelas/1º vencimento vazios | Use `Aprovada`, `Enviada` ou `Recebida` e preencha `PARCELAS` (1–12) e `PRIMEIRO_VENCIMENTO` |
| Recebimento/pagamento não baixa o título | `ID_TITULO` digitado diferente do gerado; valor zero | Copie o ID exato de `FIN_RECEBER`/`FIN_PAGAR` (ex.: `PED-0001-01`) ou do avulso; confira `TITULO_VALIDO = Sim` |
| Títulos automáticos parecem "sumir" | Pedido/compra cancelado, status alterado para não faturado ou exclusão de dados | Comportamento esperado: as parcelas são derivadas dos pedidos/compras elegíveis |
| Data aparece como número (ex.: 46123) | Célula perdeu formato de data | Aplique formato `DD/MM/AAAA`; prefira digitar datas no formato da sua localidade |
| Número com vírgula/ponto não é aceito | Separador decimal incompatível com o locale | No Excel/LibreOffice pt-BR use vírgula decimal; na CLI CSV, vírgula ou ponto são aceitos com heurística |
| Dashboard mostra zeros | Sem registros no período/filtros restritivos | Limpe os filtros opcionais (deixe em branco), amplie o período e confira `DATA_REFERENCIA` em `00_CONFIG` |
| "A vencer"/"Vencido" errado | `DATA_REFERENCIA` não é a data desejada | Ajuste `00_CONFIG!B5` (padrão =HOJE()) |
| Regra de vencimento do ABC diferente do esperado | Limites configuráveis | Ajuste `CFG_ABC_A` e `CFG_ABC_B`; a classe usa o acumulado anterior (o item que cruza o limite fecha a classe) |
| `#VALUE!` em alguma célula | Dado incompatível em campo de entrada (texto onde se espera número/data) | Corrija o campo de entrada; não edite células de fórmula |
| `#REF!` após inserir/excluir linhas/colunas | Estrutura de referências alterada | Restaure o arquivo de backup ou o template oficial; não insira colunas no meio das tabelas |
| Arquivo lento em computador modesto | 121 abas e ~300 mil fórmulas | Feche outros arquivos pesados; use Excel/LibreOffice 64 bits; evite filtros em tabelas derivadas gigantes; considere aumentar RAM |
| Planilha protegida impede autofiltro/ordenação | Proteção sem senha | A proteção permite autofiltro/ordenação; se necessário, desproteja em Revisão. Não é criptografia |
| Adaptador de licença não atualiza | Macro desabilitada, Agent ausente ou caminho errado | Habilite macros, instale o `uol-agent`, confira o caminho em `%LOCALAPPDATA%\Korvetlia\UOL\` ou `~/.local/bin/`; teste `uol-agent status --product korvetlia-suite --format kv` no terminal |
| Painel de licença `NÃO VERIFICADO` | Nenhuma macro/adaptador executado | Isso é o modo compatibilidade; execute o adaptador em desktop suportado. Em mobile/visualizadores não há verificação criptográfica |

## 2. Importação (CLI)

| Erro | Significado | Ação |
|---|---|---|
| `Coluna(s) obrigatória(s) ausente(s)` | Cabeçalho CSV diferente do modelo | Use o arquivo `interfaces/modelos/modelo_<modelo>.csv` como cabeçalho |
| `campo obrigatório vazio` | Linha sem campo requerido | Preencha ou remova a linha |
| `CPF/CNPJ inválido` | Dígitos verificadores não conferem | Corrija o documento; a CLI normaliza pontuação para somente dígitos |
| `referência inexistente em ...` | FK não encontrada no arquivo | Importe primeiro o cadastro referenciado (ex.: clientes antes de pedidos) |
| `chave já existente` / `documento já cadastrado` | Duplicidade | Use a política de atualização manual (não há upsert automático); remova a linha duplicada |
| `Capacidade insuficiente` | Tabela sem linhas livres | Amplie a capacidade com apoio técnico ou divida a base em outro arquivo |
| `Arquivo não está em UTF-8` | Codificação diferente | Salve o CSV como UTF-8 |

A importação **nunca** exclui dados existentes. Se houver qualquer erro, nada é gravado. Use `--validar` antes de `--aplicar` e `--backup-dir` para backup automático.

## 3. Backup e restauração

- Backup: ZIP com `KORVETLIA-SUITE.xlsx` + `manifest.json` (SHA-256, tamanho, data).
- Restauração: verifica SHA-256 e integridade do XLSX; não sobrescreve destino existente sem `--forcar`; com `--forcar`, preserva o anterior como `.pre-restore-<timestamp>`.
- Erro `hash SHA-256 não confere`: backup corrompido/alterado — descarte e use outro backup.

## 4. Compatibilidade

- **LibreOffice Calc:** abrir, recalcular, salvar e reabrir funciona; o ODS oficial foi gerado pelo próprio LibreOffice.
- **Excel:** o XLSX usa funções consolidadas (sem funções dinâmicas modernas). O teste prático em Excel Desktop **não foi executado** neste ambiente; valide no seu computador antes de uso crítico.
- **OnlyOffice/WPS/mobile:** suporte parcial; valide fórmulas/gráficos. Macros/agente não funcionam nesses ambientes.
- Se um recurso aparecer diferente após conversão, prefira o formato nativo do aplicativo (`.xlsx` no Excel, `.ods` no LibreOffice).

## 5. Como relatar um problema

Envie para **jonathandebritolabs@gmail.com**:
1. Versão do produto (1.0.0), arquivo/formato (`.xlsx`/`.ods`) e aplicativo/versão/SO.
2. Aba e célula (ou comando) onde ocorreu, passos para reproduzir e mensagem exata.
3. Se possível, uma cópia **com dados fictícios** que reproduza o problema — **não envie dados pessoais/financeiros reais sem necessidade**.

**Contato oficial:** jonathandebritolabs@gmail.com
