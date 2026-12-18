# Referência de módulos e entidades

Gerado a partir de `app/ui/modules.py` e `app/domain/schema_def.py`.
Não editar à mão: reexecute o gerador se o schema mudar.

Total: **40 módulos** na interface, **78 entidades** no contrato canônico.

| Módulo (chave i18n) | Entidade | Rótulo | Campos | Obrigatórios | Relações FK |
|---|---|---|---|---|---|
| `nav.dashboard` | (tela especial) | Dashboard | - | - | - |
| `nav.clients` | `CLIENTES` | Clientes | 27 | 4 | EQUIPE, CLIENTES |
| `nav.contacts` | `CONTATOS` | Contatos | 12 | 4 | CLIENTES |
| `nav.leads` | `LEADS` | Leads | 19 | 3 | CAMPANHAS, EQUIPE, CLIENTES |
| `nav.opportunities` | `OPORTUNIDADES` | Oportunidades (pipeline) | 22 | 4 | CLIENTES, CONTATOS, LEADS, EQUIPE, CAMPANHAS, ORCAMENTOS |
| `nav.interactions` | `INTERACOES` | Interacoes / historico | 14 | 5 | CLIENTES, CONTATOS, OPORTUNIDADES, LEADS, EQUIPE |
| `nav.loyalty` | `FIDELIDADE` | Fidelidade e pontos | 10 | 3 | CLIENTES |
| `nav.products` | `PRODUTOS` | Produtos | 26 | 3 | FORNECEDORES, LOCAIS_ESTOQUE |
| `nav.services` | `SERVICOS` | Servicos | 17 | 3 | EQUIPE |
| `nav.packages` | `PACOTES` | Pacotes e combos | 7 | 3 | — |
| `nav.sales` | `VENDAS` | Vendas | 19 | 3 | CLIENTES, OPORTUNIDADES, EQUIPE, ORCAMENTOS, CAMPANHAS |
| `nav.quotes` | `ORCAMENTOS` | Orcamentos | 17 | 3 | CLIENTES, OPORTUNIDADES, EQUIPE, BRIEFINGS |
| `nav.orders` | `PEDIDOS` | Pedidos | 12 | 3 | CLIENTES, VENDAS, COMPRAS |
| `nav.finance` | `TITULOS_FINANCEIROS` | Titulos financeiros | 25 | 6 | CLIENTES, FORNECEDORES, VENDAS, COMPRAS, CATEGORIAS_FINANCEIRAS, CENTROS_CUSTO, CONTAS_FINANCEIRAS, TITULOS_FINANCEIROS |
| `nav.accounts` | `CONTAS_FINANCEIRAS` | Contas financeiras | 8 | 4 | — |
| `nav.cashflow` | `LIQUIDACOES_FINANCEIRAS` | Liquidacoes financeiras | 15 | 6 | TITULOS_FINANCEIROS, CONTAS_FINANCEIRAS |
| `nav.inventory` | `MOVIMENTACOES_ESTOQUE` | Movimentacoes de estoque | 15 | 6 | PRODUTOS, LOCAIS_ESTOQUE, VENDAS, COMPRAS, EQUIPE |
| `nav.purchases` | `COMPRAS` | Compras | 12 | 4 | FORNECEDORES, TITULOS_FINANCEIROS |
| `nav.suppliers` | `FORNECEDORES` | Fornecedores | 18 | 3 | — |
| `nav.agenda` | `AGENDAMENTOS` | Agendamentos e ordens | 21 | 4 | CLIENTES, CONTATOS, SERVICOS, EQUIPE |
| `nav.team` | `EQUIPE` | Equipe | 17 | 3 | — |
| `nav.tasks` | `TAREFAS` | Tarefas | 17 | 3 | EQUIPE, CLIENTES, PROJETOS, KIT_EXECUCOES |
| `nav.projects` | `PROJETOS` | Projetos | 17 | 3 | CLIENTES, EQUIPE |
| `nav.goals` | `METAS` | Metas e indicadores-alvo | 13 | 5 | EQUIPE, PROJETOS |
| `nav.marketing` | `CAMPANHAS` | Campanhas de marketing | 14 | 3 | — |
| `nav.aftersales` | `POS_VENDA` | Pos-venda | 13 | 3 | CLIENTES, VENDAS |
| `nav.documents` | `DOCUMENTOS_MODELOS` | Modelos de documento | 10 | 5 | — |
| `nav.templates` | `TEMPLATES` | Templates | 28 | 4 | — |
| `nav.kits` | `KITS` | Kits operacionais | 14 | 4 | — |
| `nav.forms` | `FORMULARIOS_MODELOS` | Modelos de formulario | 8 | 3 | — |
| `nav.checklists` | `CHECKLIST_MODELOS` | Modelos de checklist | 8 | 3 | — |
| `nav.procedures` | `POPS` | Procedimentos operacionais (POPs) | 20 | 3 | — |
| `nav.briefings` | `BRIEFINGS` | Briefings | 11 | 5 | CLIENTES, OPORTUNIDADES, ORCAMENTOS |
| `nav.manuals` | `MANUAIS` | Manuais | 8 | 3 | — |
| `nav.training` | `TREINAMENTOS` | Treinamentos | 11 | 3 | — |
| `nav.reports` | `__reports__` | Tela especial | - | - | - |
| `nav.io` | `__io__` | Tela especial | - | - | - |
| `nav.licensing` | `__licensing__` | Tela especial | - | - | - |
| `nav.calculators` | `__calculators__` | Tela especial | - | - | - |
| `nav.settings` | `__backup__` | Tela especial | - | - | - |

## Entidades fora da navegação principal

O contrato tem entidades técnicas (tabelas de apoio, itens, execuções, históricos) acessadas por serviços e pela planilha, além das 34 telas de entidade da navegação. Consulte `schema/*.json` para a lista completa.
