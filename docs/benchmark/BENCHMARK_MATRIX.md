# Matriz de Benchmarking — referências externas (verificação 2026-12-15)

> Todas as referências foram **apenas estudadas** (existência, licença, branch).
> Nenhum código, template, tela, asset ou documento foi copiado para a
> Korvetlia. Implementações são originais, com identidade própria.

| Referência | Licença (repo) | Branch padrão | Uso como referência Korvetlia |
|---|---|---|---|
| planoranest/excel-template | MIT | main | Amplitude de catálogo de planilhas (12 categorias, 268 arquivos) → categorias próprias em `app/catalogs/` |
| ColorlibHQ/gentelella | MIT | master | Dashboard/sidebar/topbar/cards KPI → padrões de composição da shell Kivy |
| adminkit/adminkit | MIT | main | Layout administrativo, tabelas, formulários, responsividade |
| ColorlibHQ/AdminLTE | MIT | master | Dashboards, cards, gráficos, organização de módulos |
| xttrust/Vectra-UI-KIT | MIT | main | Design tokens, temas claro/escuro, componentes |
| mmrahmanbappi/100-free-admin-dashboards | MIT | main | Variedade de layouts/páginas (leitura ampla) |
| fatiboams/dashboard-ui-kit | MIT | main | KPI cards, filtros, estados (referência auxiliar) |
| kivy/kivy | MIT | master | **Framework principal adotado** (dependência real, não cópia) |
| TomSchimansky/CustomTkinter | MIT | master | Comparativo UX desktop (não adotado) |
| farzadnikfam/TkinterGUI-Template | MIT | main | CRUD/validação/importação (comparativo, não adotado) |
| zauberzeug/nicegui | MIT | master | Alternativa web avaliada (não adotada como principal) |
| IslandCodeGod/CRM | MIT | main | Conceitos CRM: leads, pipeline, interações |
| devranjeet/Inventory-Management-System | MIT | main | Conceitos de estoque/compras/vendas |
| sanneel/Inventory-Management-System | **nenhuma** | main | Somente leitura conceitual (sem licença = sem uso de código) |
| MEolh/simpleinventory | **nenhuma** | main | Somente leitura conceitual (sem licença = sem uso de código) |

## Decisões derivadas

1. **Kivy** como stack visual (desktop+móvel), dependência MIT auditada.
2. **openpyxl** (MIT) para XLSX; ODS via LibreOffice no build.
3. Padrões de dashboard (sidebar+topbar+cards+estados vazios) recriados
   originalmente em `app/ui/` com identidade prata/grafite da marca.
4. Catálogos de templates/kits com metadados completos (inspirado na
   amplitude do PlanoraNest, conteúdo 100% Korvetlia).
