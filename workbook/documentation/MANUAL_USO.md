# Manual de Uso — Planilha Universal Korvetlia

## Abertura

1. Abra `korvetlia-suite.ods` (LibreOffice) ou `.xlsx` (Excel/Sheets/etc.).
2. Leia a aba **INICIO** (navegação, legenda de cores, convenções).
3. Em **ASSISTENTE_CONFIG**, confira a empresa; edite em `EMPRESA_CONFIG`.
4. Apague as linhas **DEMO** quando for usar dados reais (seleção → excluir linhas).

## Cadastro (tabelas técnicas)

- Uma linha por registro; cabeçalho técnico na linha 1; sem células mescladas.
- `id`: UUID de texto (pré-alocado/gerado). `codigo`: legível único.
- FKs (`cliente_id` etc.) devem apontar para `id` existentes.
- `*_cents`: centavos inteiros (ex.: R$ 99,90 = `9990`).
- Datas reais (AAAA-MM-DD); listas suspensas nas colunas de enum.
- Para excluir: `arquivado=SIM` (não apague a linha; preserva referências).

## Visões

DASHBOARD, FINANCEIRO_RESUMO, FLUXO_CAIXA_VIEW, ESTOQUE_RESUMO,
CENTRAL_ALERTAS etc. são **somente leitura por fórmulas** — não digite
nelas. Para detalhar, filtre as tabelas técnicas correspondentes.

## Calculadoras

Na aba CALCULADORAS, edite **somente** as células amarelas (linhas 12+).
Os resultados recalculam automaticamente com as premissas exibidas.

## Impressão

As visões têm áreas/títulos de impressão definidos. Tabelas técnicas
imprimem com o cabeçalho repetido (configurar na página, se necessário).
