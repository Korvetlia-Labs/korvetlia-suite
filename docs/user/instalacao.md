# Instalação e primeiro uso

## Requisitos

- Python 3.11+ (desktop). LibreOffice apenas se você for **gerar** o ODS
  (o arquivo já distribuído abre em qualquer editor de planilhas).
- Espaço em disco modesto; banco SQLite local (um por dispositivo).

## Desktop (Linux validado nesta etapa)

```bash
cd korvetlia-suite
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m app.main --check   # valida banco/schema sem abrir janela
python -m app.main           # abre o aplicativo
```

O banco é criado automaticamente no primeiro uso:
`~/.local/share/korvetlia-suite/korvetlia.db` (Linux).
Defina `KORVETLIA_DB=/caminho/arquivo.db` para usar outro local.

## Planilha without o aplicativo

Abra `workbook/ods/korvetlia-suite.ods` (LibreOffice Calc) ou o `.xlsx`
(Excel/Sheets/ONLYOFFICE/WPS). Comece por **INICIO** → **ASSISTENTE_CONFIG**.
As linhas marcadas **DEMO** são fictícias e podem ser apagadas.

## Primeiro uso sugerido

1. Configure a empresa (EMPRESA_CONFIG / aba CONFIGURACOES).
2. Cadastre contas financeiras, categorias, equipe e fornecedores.
3. Cadastre produtos/serviços e movimente o estoque por entradas.
4. Registre clientes/contatos e oportunidades no pipeline.
5. Faça um backup ZIP antes de importações grandes.

Modo simples × avançado: o campo `modo_avancado` (EMPRESA_CONFIG) alterna
as orientações; iniciantes usam Dashboard/visões, avançados trabalham
direto nas tabelas técnicas.
