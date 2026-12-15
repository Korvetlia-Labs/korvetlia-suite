# Templates e Kits Operacionais (proprietários)

Conteúdo 100% original Korvetlia (licença proprietária; nunca MIT).
Seeds: `app/catalogs/templates_seed.json` (20 templates) e
`app/catalogs/kits_seed.json` (10 kits). Carregados ao banco em
`infrastructure/catalogs.seed_catalogs()` (idempotente por nome).

## Templates

Cada template tem: nome, finalidade, problema resolvido, categoria/
segmento, complexidade, pré-requisitos, módulos/entidades, fórmulas e
indicadores descritos, formato, versão, licença, instruções e limitações.

Campos dinâmicos (tipos): texto curto/longo, inteiro, decimal, moeda,
percentual, data, horário, data/hora, sim/não, listas, referência de
entidade, calculado, observação, endereço, link. O template original
nunca é alterado: personaliza-se a **instância**
(`TEMPLATE_INSTANCIAS` + `TEMPLATE_INSTANCIA_DADOS`), com versão/histórico.

Catálogo inicial (20): administrativo, CRM (autônomo/B2B), pipeline por
vendedor, planejamento/SWOT, financeiro MEI, DRE+fluxo, precificação de
produtos/serviços, estoque/ABC, compras/mapacomparativo, marketing/ROI,
agenda/OS, equipe/comissões, projetos EAP/RACI, documental, e os sistemas
compostos MEI, CRM+venda, comércio completo e prestador de serviços.

## Kits operacionais

Kits são conjuntos executáveis (documentos, formulários, checklists,
POPs, briefings, roteiros, mensagens, manuais, treinamentos, tarefas)
com grupos, etapas, dependências, responsáveis, prazos e critérios.

Estados de execução: NÃO_INICIADO, PREPARACAO, EM_ANDAMENTO,
AGUARDANDO_INFORMACAO/APROVACAO, BLOQUEADO, PENDENTE, CONCLUIDO,
CANCELADO, ARQUIVADO. Registram-se pendências, evidências e decisões.

**Exemplo obrigatório implementado** — Kit prestação de serviços:
formulário de solicitação → cliente → briefing → orçamento → checklist
de preparação → ordem de serviço → POP de execução → materiais/horas →
checklist de qualidade → entrega → satisfação → pós-venda/rentabilidade.

POPs incluem objetivo, escopo, responsáveis, pré-requisitos, etapas,
critérios de qualidade, riscos, controles, exceções e revisão — sem
representar certificação normativa. Documentos gerenciais não são
apresentados como fiscais/contábeis/jurídicos oficiais.

## Personalização e versionamento

Templates/kits próprios podem ser criados, duplicados, arquivados e
versionados (`TEMPLATE_VERSOES`, `POP_REVISOES`) sem sobrescrever
instâncias existentes (migrações controladas).
