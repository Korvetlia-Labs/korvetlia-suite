# Instalação e primeiro uso

## Requisitos

- Python 3.11+ (desktop). LibreOffice apenas se você for **gerar** o ODS
  (o arquivo já distribuído abre em qualquer editor de planilhas).
- Espaço em disco modesto; banco SQLite local (um por dispositivo).

## Builds publicados (release v0.1.0, pré-release)

Artefatos disponíveis em
https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.1.0
(todos não assinados; verificar SHA256 com o `SHA256SUMS.txt` de cada
pacote de CI).

| Plataforma | Arquivo |
|---|---|
| Linux x86_64 | `.deb`, `.rpm`, `.AppImage` |
| Linux ARM64 | `.deb`, `.rpm`, `.AppImage` |
| Windows x64 | portátil (ZIP), instalador (Inno Setup) |
| macOS ARM64 | `.dmg`, `app.zip` |
| macOS x86_64 | `.dmg`, `app.zip` |
| macOS Universal2 | `.dmg` |
| Android | APK debug, AAB release |
| iOS | IPA não assinado, simulador app |

Windows ARM64, iOS assinado e macOS assinado/notarizado **não** estão
disponíveis nesta release.

## Verificação de integridade

Cada pacote de CI inclui um `SHA256SUMS.txt`. Para verificar:

```bash
cd diretorio-do-pacote
sha256sum -c SHA256SUMS.txt
```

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

## Planilha sem o aplicativo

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

## Desinstalação

- Remova o diretório da aplicação e o banco de dados
  (`~/.local/share/korvetlia-suite/` no Linux).
- Backups ZIP gerados pelo usuário devem ser removidos manualmente
  (o software não apaga dados do usuário automaticamente).
- Licenças ativas permanecem válidas para a instalação original; para
  transferir, use o fluxo de transferência documentado em
  `docs/user/licenciamento.md`.
