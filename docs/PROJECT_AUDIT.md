# Auditoria do Projeto — Korvetlia Suite (2026-12-15)

## Ambiente auditado

- Workspace OpenCode: `Projetos/Korvetlia/` (pasta-mãe, **sem** Git próprio — correto).
- `korvetlia-suite/`: pasta **vazia**, sem `.git` local. Remoto
  `Korvetlia-Labs/korvetlia-suite` existe e é **PRIVATE** (vazio).
- `korvetlia-website/`: pasta **vazia**, sem `.git` local. Remoto
  `Korvetlia-Labs/korvetlia-suite-website` existe e é **PUBLIC** (vazio).
  **Não tocado** nesta fase (site somente após o Gate + aprovação).
- Logos oficiais encontrados em `~/Documentos/Korvetlia Suite/`
  (`logo com tipografia.png`, `logo sem tipografia.png` + variantes `CP_*`).
  Copiados preservando checksum para `assets/brand/original/`.
- `Korvetlia Suite.odt` na mesma pasta = o próprio Prompt Mestre em documento
  (sem assets adicionais reaproveitáveis).

## Ferramentas

- Git 2.43, GitHub CLI autenticado (conta do proprietário).
- Python 3.12.3; `uv` disponível (venv do projeto em `.venv/`, ignorado pelo Git).
- LibreOffice 24.2.7.2 (conversão ODS validada).
- `cryptography` 41 (sistema) / 51 (venv) — Ed25519 disponível.

## Ações da Fase 0

1. `git init -b main` **somente** em `korvetlia-suite/` + `remote origin`
   para o repositório privado. Pasta-mãe sem Git; website intocado.
2. Preservação dos logos (originais + `CP_*`), checksums conferidos.
3. Verificação dos 15 repositórios de benchmarking via API do GitHub:
   13 com licença MIT; 2 **sem licença** (`sanneel/Inventory-Management-System`,
   `MEolh/simpleinventory`) — apenas leitura conceitual.
   `planoranest/excel-template`: 268 arquivos, 12 categorias (referência de
   amplitude de catálogo, sem cópia).

## Riscos registrados

- Escopo muito amplo para uma única sessão: entrega progressiva com
  `EXECUTION_STATUS.md` como registro permanente (sem memória implícita).
- Kivy em plataformas móveis exige toolchains/runners específicos
  (Android SDK/NDK, Xcode) — bloqueios externos documentados, não simulados.
- Compatibilidade de editores de planilha além do LibreOffice não pode ser
  afirmada sem teste real (registrado como pendência).

## Conclusão da auditoria

Repositório limpo, pronto para construção do zero com preservação total do
pouco existente (workspaces vazios + logos). Nenhum arquivo foi sobrescrito.
