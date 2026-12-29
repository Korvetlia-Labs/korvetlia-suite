# KORVETLIA SUITE v1.0.0 — Pacote Comercial

**KORVETLIA SUITE — Gestão Empresarial Integrada**  
Titularidade: Korvetlia · Contato oficial: jonathandebritolabs@gmail.com  
Licença: **PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.**

## Conteúdo

- `KORVETLIA-SUITE.xlsx` — planilha oficial para Microsoft Excel (121 abas).
- `KORVETLIA-SUITE.ods` — planilha oficial para LibreOffice Calc (mesmo modelo lógico, recalculada no LibreOffice).
- `MANUAL.pdf` — Manual Completo (também disponível em Markdown em `DOCUMENTACAO/usuario/`).
- `DOCUMENTACAO/` — manual, guia rápido, dicionário de dados, fórmulas e calculadoras, arquitetura, compatibilidade, segurança/privacidade, licenciamento, política comercial, termos, suporte, instalação, solução de problemas, testes e histórico.
- `EULA.md`, `LICENSE-PROPRIETARIA.md`, `CHANGELOG.md`, `ROADMAP.md`.
- `EXEMPLOS/` — arquivo de demonstração com **dados fictícios** (não é o produto oficial).
- `FERRAMENTAS/` — CLI offline de importação/exportação/backup (`intercambio.py`), 14 modelos CSV UTF-8, openpyxl vendorizado (MIT) e schema.
- `LICENCIAMENTO/` — adaptadores Excel/LibreOffice, esquemas JSON, documentação UOL e binário cliente `uol-agent` Linux x86_64 (sem chave privada).
- `REFERENCIAS/IDENTIDADE_VISUAL/` — logotipos originais e tokens.
- `MANIFESTO.json` e `SHA256SUMS.txt` — inventário, tamanhos e hashes SHA-256.

## Primeiros passos

1. Verifique a integridade: `sha256sum -c SHA256SUMS.txt` (ou `Get-FileHash`/`certutil` no Windows).
2. Abra `KORVETLIA-SUITE.xlsx` (Excel) ou `KORVETLIA-SUITE.ods` (LibreOffice).
3. Leia `DOCUMENTACAO/usuario/GUIA-RAPIDO.md` e a aba `00_AJUDA`.
4. Ajuste `00_CONFIG`, cadastros `00_*`, produtos/serviços e comece a operar.
5. Para treinar, use os arquivos de `EXEMPLOS/` (dados fictícios).
6. Backup: `python3 FERRAMENTAS/interfaces/intercambio.py backup --planilha KORVETLIA-SUITE.xlsx --destino BACKUPS/`.
7. Licenciamento: consulte `LICENCIAMENTO/README.md` e `DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md`.

## Avisos importantes

- Software proprietário; uso conforme EULA. Não é software livre.
- Offline First: sem telemetria, sem envio automático de dados, sem conta em nuvem.
- O arquivo de planilha não é criptografado; proteção de planilha não é criptografia. Faça backups.
- Testado com recálculo real no LibreOffice Calc 26.2 (Linux). Excel Desktop, OnlyOffice, WPS e aplicativos móveis não foram testados neste ambiente; consulte `DOCUMENTACAO/compatibilidade/COMPATIBILIDADE.md`.
- O controle fiscal é gerencial (não emite documentos fiscais nem transmite declarações); pessoas não substitui folha oficial; DRE é gerencial.
- O License Manager (administrativo) e chaves privadas NÃO fazem parte deste pacote.

Contato oficial: **jonathandebritolabs@gmail.com**.
