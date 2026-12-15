# Padrões de UX estudados (implementação original Korvetlia)

Padrões observados nas referências de dashboard e recriados de forma
original na shell Kivy (`app/ui/app_shell.py`) e na planilha (abas visíveis):

1. **Sidebar de navegação por módulos** com destaque do módulo ativo;
   em telas < 720px vira barra superior (nunca "desktop comprimido").
2. **Topbar** com título/contexto da seção atual.
3. **Cards KPI** no topo do Dashboard (receita, títulos abertos,
   estoque baixo, tarefas vencidas) com definição/fonte documentadas.
4. **Tabelas com busca, filtros e ordenação** (planilha: autofiltro +
   cabeçalho fixo; app: listagem paginada com formulário de cadastro).
5. **Formulários com validação inline** e mensagens de erro por código
   permanente (catálogo de erros), nunca falha silenciosa.
6. **Estados vazios explícitos** ("Nenhum registro ainda.") em vez de
   telas em branco.
7. **Temas claro/escuro/automático** com tokens prata/grafite da marca e
   cores funcionais discretas (sucesso/atenção/erro/info).
8. **Confirmação em ações destrutivas** e arquivamento lógico (sem apagar
   histórico silenciosamente).
9. **Hierarquia visual**: título > KPI > ações > conteúdo; respiro e
   alinhamento consistentes (inspirado em AdminKit/Gentelella, sem cópia).

## O que NÃO foi copiado

- Nenhum layout HTML/CSS, classe, imagem, ícone, fonte ou texto das
  referências. A implementação Kivy e a paleta são próprias.
- Nenhuma funcionalidade é apresentada como existente sem estar ligada a
  serviço real (sem botões inertes, sem placeholders "concluídos").
