# IMPORTAÇÃO E EXPORTAÇÃO — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

A central de intercâmbio é composta pela aba `IMP_EXPORT` e pela CLI offline
`01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py` (sem dependências externas
além do openpyxl vendorizado). Formatos prioritários: **CSV UTF-8**, **XLSX**, **ODS**,
**PDF** e **JSON**.

## 1. Formatos e finalidades

| Formato | Uso | Como gerar |
|---|---|---|
| CSV UTF-8 | Intercâmbio tabular (cadastros, transações, modelos) | `exportar --aba ... --formato csv` / modelos em `interfaces/modelos/` |
| XLSX | Arquivo oficial Excel e intercâmbio | build oficial ou `exportar --formato xlsx` |
| ODS | Arquivo oficial LibreOffice Calc | build oficial (LibreOffice) ou `exportar --formato ods` |
| PDF | Relatórios, dashboards, manual, envio | `exportar --formato pdf --saida relatorio.pdf` (LibreOffice) ou exportação direta do aplicativo |
| JSON | Intercâmbio estruturado/backup de dados | `exportar --tudo --formato json --saida dados.json` |

## 2. Modelos CSV UTF-8 (14)

Arquivos em `01_PRODUCAO/KORVETLIA_SUITE/interfaces/modelos/`:

| Modelo | Planilha destino | Chave única | Cuidados de validação |
|---|---|---|---|
| `modelo_clientes.csv` | `CRM_CLIENTES` | `ID_CLIENTE` | CPF/CNPJ válidos; e-mail válido; duplicidade de chave/documento/e-mail |
| `modelo_fornecedores.csv` | `COM_FORNECEDORES` | `ID_FORNECEDOR` | CNPJ/CPF válido; e-mail válido |
| `modelo_produtos.csv` | `VEN_PRODUTOS` | `CODIGO` | Preços/custo numéricos; FK fornecedor opcional |
| `modelo_servicos.csv` | `VEN_SERVICOS` | `CODIGO_SERVICO` | Preço/custo |
| `modelo_leads.csv` | `CRM_LEADS` | `ID_LEAD` | Origem/estágio/situação nas listas; FK campanha/cliente |
| `modelo_pedidos.csv` | `VEN_PEDIDOS` | `ID_PEDIDO` | Cliente existente; parcelas 1–12; listas de condição/forma/status |
| `modelo_itens_pedido.csv` | `VEN_ITENS` | `ID_ITEM` | Pedido existente; código existente em produto/serviço conforme `TIPO_ITEM` |
| `modelo_compras.csv` | `COM_COMPRAS` | `ID_COMPRA` | Fornecedor/produto existentes; categoria/centro/empresa/filial válidos |
| `modelo_movimentos_estoque.csv` | `EST_MOVIMENTOS` | `ID_MOVIMENTO` | Produto e depósitos existentes; tipo na lista |
| `modelo_receber_avulso.csv` | `FIN_RECEBER_AVULSO` | `ID_TITULO` | Cliente/categoria/centro/conta válidos |
| `modelo_pagar_avulso.csv` | `FIN_PAGAR_AVULSO` | `ID_TITULO` | Fornecedor/categoria/centro/conta válidos |
| `modelo_recebimentos.csv` | `FIN_RECEBIMENTOS` | `ID_RECEBIMENTO` | Conta existente; ID_TITULO deve existir em FIN_RECEBER ou FIN_RECEBER_AVULSO (validar após recálculo) |
| `modelo_pagamentos.csv` | `FIN_PAGAMENTOS` | `ID_PAGAMENTO` | Conta existente; ID_TITULO em FIN_PAGAR ou FIN_PAGAR_AVULSO |
| `modelo_documentos.csv` | `DOC_DOCUMENTOS` | `ID_DOCUMENTO` | Cliente/fornecedor opcionais válidos |

Formato: primeira linha = cabeçalho com as chaves exatas; linhas seguintes = registros; separador vírgula; codificação UTF-8; números aceitam vírgula ou ponto decimal; datas `DD/MM/AAAA` ou `AAAA-MM-DD`; percentuais como `0,05` ou `5%`; documentos podem vir formatados (a CLI normaliza para dígitos).

## 3. Importação com validação

```bash
# 1) Validar sem gravar (gera relatório de erros)
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar \
  --planilha 02_BUILD/excel/KORVETLIA-SUITE.xlsx --modelo clientes \
  --arquivo clientes.csv --validar --relatorio erros.json

# 2) Aplicar (com backup automático antes de gravar)
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar \
  --planilha 02_BUILD/excel/KORVETLIA-SUITE.xlsx --modelo clientes \
  --arquivo clientes.csv --aplicar --backup-dir 06_BACKUPS/
```

O que a CLI faz:
1. Lê o CSV UTF-8 e confere cabeçalhos (colunas desconhecidas/obrigatórias ausentes).
2. Valida tipos, listas, CPF/CNPJ (dígitos verificadores), e-mail, obrigatórios e capacidade livre.
3. Detecta duplicidades: chave única; documento e e-mail (clientes/fornecedores) contra o arquivo e dentro do CSV.
4. Valida chaves estrangeiras contra o arquivo; para itens de pedido, valida o produto/serviço conforme `TIPO_ITEM`.
5. Se houver qualquer erro: **aborta sem gravar** e lista linha/campo/erro (stdout e `--relatorio` JSON).
6. Se `--aplicar`: cria backup ZIP (quando `--backup-dir` informado), grava os registros na primeira linha vazia de cada tabela e salva o arquivo. **Nunca exclui ou sobrescreve registros existentes.**

Ordem recomendada: `00_*` e fornecedores → produtos/serviços → clientes → leads → pedidos → itens → compras → movimentos → recebimentos/pagamentos/documentos. Registros de títulos automáticos (`FIN_RECEBER`/`FIN_PAGAR`) não são importados: são gerados pelos pedidos/compras.

## 4. Exportação

```bash
# Aba para CSV (por padrão exporta valores; use --valores-calculados se o arquivo estiver recalculado)
python3 .../intercambio.py exportar --planilha arquivo.xlsx --aba CRM_CLIENTES --formato csv --saida clientes.csv

# Todo o arquivo em JSON (estrutura: format, version, exported_at, sheets{aba:[[linhas]]})
python3 .../intercambio.py exportar --planilha arquivo.xlsx --tudo --formato json --saida dados.json

# PDF/ODS via LibreOffice
python3 .../intercambio.py exportar --planilha arquivo.xlsx --formato pdf --saida relatorio.pdf
```

Observações:
- A exportação CSV ignora linhas vazias e formata datas como `DD/MM/AAAA`; por padrão lê os valores armazenados (fórmulas aparecem como fórmulas se não houver cache). Para exportar resultados calculados, recalcule o arquivo no aplicativo (ou use `--valores-calculados` após recálculo no LibreOffice).
- Para exportar apenas dados de uma tabela, `--aba` + `--formato csv` é o caminho recomendado.
- PDF/ODS exigem LibreOffice (`soffice`) instalado localmente; nada é enviado à internet.

## 5. Backup e restauração

Ver `BACKUP-E-RESTAURACAO.md`. Comandos:

```bash
python3 .../intercambio.py backup --planilha arquivo.xlsx --destino 06_BACKUPS/
python3 .../intercambio.py restaurar --backup 06_BACKUPS/korvetlia-backup-AAAAMMDD-HHMMSS.zip --destino restaurado.xlsx
```

## 6. Política de integridade

- Importação **não** exclui dados automaticamente; não há "substituir tudo".
- Toda gravação com `--aplicar` deve ser precedida de backup; recomenda-se validar em cópia antes.
- Registros importados podem ser auditados pela própria planilha (IDs, valores) e pelo relatório JSON.
- Limites: as capacidades das tabelas são as do dicionário de dados; ao atingi-las, a importação é recusada.
- Formatos compatíveis: CSV UTF-8, XLSX, ODS (via LibreOffice), JSON, PDF.
