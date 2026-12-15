# Catálogo de Erros e Diagnósticos

Fonte: `app/domain/errors.py` (códigos permanentes). Todo erro exibido ao
usuário mostra: código, descrição, módulo, entidade, registro, causa
provável, local exato e ação recomendada. Logs locais, sem dados sensíveis;
diagnóstico exportável somente por ação explícita.

| Código | Módulo | Significado | Ação |
|---|---|---|---|
| DB-REL-001 | banco | Violação de integridade referencial | Criar o registro pai; verificar tabela/coluna |
| DB-CON-001 | banco | Banco bloqueado/indisponível | Fechar outros acessos; restaurar backup |
| DB-MIG-001 | banco | Migração/schema incompatível | Backup + migrar na ordem |
| VAL-REQ-001 | validação | Campo obrigatório ausente | Preencher o campo |
| VAL-FMT-001 | validação | Formato/enum inválido | Corrigir conforme o campo |
| VAL-INJ-001 | validação | Formula injection (=,+,-,@) | Valor neutralizado/bloqueado |
| VAL-DOC-001 | validação | CPF/CNPJ inválido (pacote BR) | Conferir documento |
| CRM-CLI-001 | crm | Cliente/registro não encontrado | Pesquisar por nome/código |
| CRM-OPP-001 | crm | Transição de pipeline/orçamento inválida | Usar etapa/status válido |
| FIN-PAG-001 | financeiro | Liquidação excede o título | Reduzir/estornar antes |
| FIN-TRF-001 | financeiro | Transferência inválida | Origem≠destino, valor>0 |
| EST-MOV-001 | estoque | Movimentação inválida | Verificar produto/quantidade |
| EST-SAL-001 | estoque | Saldo insuficiente p/ saída | Lançar entrada/ajuste antes |
| IMP-XLSX-001 | importação | Arquivo/ZIP inválido | Usar formatos da Korvetlia |
| IMP-MAP-001 | importação | Mapeamento incompleto | Mapear obrigatórios e rever prévia |
| TPL-FLD-001 | templates | Campo dinâmico inválido | Corrigir limites do template |
| KIT-EXEC-001 | kits | Estado de execução incompatível | Verificar pendências/estado |
| LIC-001/002/003 | licenciamento | Ausente/assinatura inválida/expirada | Ativar/reemitir; dados nunca bloqueados |
| API-LOCAL-001 | api-local | REST local indisponível/token | Habilitar no desktop ou usar API interna |

Na planilha, o "local exato" é aba/célula/linha/coluna/campo/fórmula;
no Python, módulo/classe/função; no SQLite, tabela/coluna/constraint.
