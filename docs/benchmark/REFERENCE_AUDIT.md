# Auditoria de Referências de Benchmarking (2026-12-15)

Método por referência: (1) existência via API do GitHub; (2) licença do
repositório; (3) branch padrão; (4) última atividade (pushed_at);
(5) papel na Korvetlia. Nenhum repositório foi clonado para dentro do
produto nem teve arquivos incorporados.

## Planilhas

- **planoranest/excel-template** (MIT, main, ativo em 2026): árvore com
  268 itens em 12 pastas categoriais (Investment_Finance … Productivity_Time).
  Lição adotada: catálogo amplo e organizado por categoria/setor.
  Não copiamos arquivos, fórmulas ou textos.

## Dashboards / admin

- **gentelella** (MIT, master): referência principal de composição
  (sidebar, topbar, KPI cards, tabelas, estados vazios).
- **adminkit** (MIT, main): responsividade e consistência de formulários.
- **AdminLTE** (MIT, master): amplitude de componentes administrativos.
- **Vectra UI Kit** (MIT, main): tokens de tema claro/escuro.
- **100-free-admin-dashboards** (MIT, main): índice de variedades.
- **dashboard-ui-kit** (MIT, main): auxiliar (KPI/filtros/estados).

## Python

- **kivy/kivy** (MIT, master): adotado como dependência (2.3.2 no venv).
- **CustomTkinter** (MIT): comparativo; não adotado (desktop-only).
- **TkinterGUI-Template** (MIT): comparativo de CRUD; não adotado.
- **nicegui** (MIT): alternativa web; não adotada como principal
  (o produto é offline-first local).

## CRM / estoque

- **IslandCodeGod/CRM** (MIT): conceitos de leads/pipeline/interações.
- **devranjeet/Inventory-Management-System** (MIT): conceitos de estoque.
- **sanneel/Inventory-Management-System** (**sem licença**): apenas
  leitura conceitual; nenhum código incorporado.
- **MEolh/simpleinventory** (**sem licença**): idem.

## Riscos e limitações das referências

- Licença do repositório (quando MIT) **não** se estende automaticamente a
  fontes/imagens internas de cada projeto — razão adicional para não copiar.
- Projetos pequenos (1-19 estrelas) têm manutenção incerta; usados só como
  inspiração conceitual, nunca como dependência.
- `fatiboams/dashboard-ui-kit` e `xttrust/Vectra-UI-KIT`: registrados como
  referência visual auxiliar, sem adoção de código.
