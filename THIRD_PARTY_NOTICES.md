# Avisos de Componentes de Terceiros — Korvetlia Suite

O produto Korvetlia Suite é proprietário (ver `LICENSE-COMMERCIAL.md`).
As dependências abaixo são de terceiros e mantêm suas próprias licenças.
Nenhuma licença abaixo se aplica ao código/material original Korvetlia.

## Dependências diretas (produção)

| Componente | Versão utilizada | Licença | Uso na Korvetlia |
|---|---|---|---|
| Python | 3.12 (interpretador) | PSF License | Runtime |
| SQLite | 3.45 (embutido no CPython) | Domínio público | Persistência local |
| Kivy | 2.3.2 | MIT | Framework de UI multiplataforma |
| openpyxl | 3.1.5 | MIT | Leitura/escrita XLSX (planilha) |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause | Assinatura Ed25519 de licenças |

> Nota de auditoria: `cryptography` **não** é MIT; sua licença (Apache-2.0/BSD)
> é compatível com distribuição proprietária mediante preservação destes avisos.
> Registrado conforme seção 2.3 da especificação (identificação explícita).

## Dependências de desenvolvimento/testes

| Componente | Versão | Licença | Uso |
|---|---|---|---|
| pytest | 9.x | MIT | Testes automatizados |

## Ferramentas externas (não incorporadas)

| Ferramenta | Papel | Observação |
|---|---|---|
| LibreOffice Calc 24.2 | Conversão XLSX→ODS no build | Não é dependência de runtime do app |
| GitHub Actions | CI/CD | Runners oficiais; Actions fixadas por major (ver workflow) |

## Identidade visual

Logos oficiais Korvetlia em `assets/brand/original/` são propriedade da
Korvetlia Suite (não são assets de terceiros). Versões `CP_*` são cópias
otimizadas fornecidas pelo proprietário; originais preservados sem alteração.

## Referências de benchmarking

Repositórios estudados apenas como referência (sem cópia de código, telas,
assets ou documentos): ver `docs/benchmark/LICENSE_AUDIT.md`. Dois deles
não possuem licença declarada (`sanneel/Inventory-Management-System`,
`MEolh/simpleinventory`) — tratados somente como leitura conceitual.

## Atualização deste arquivo

Toda nova dependência (direta, transitiva ou asset incorporado) deve ser
auditada (licença, versão, origem, restrições comerciais) e registrada
aqui antes da distribuição.
