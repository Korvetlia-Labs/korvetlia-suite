# Auditoria de Aceite da Versão 0.1.0 — Korvetlia Suite (2026-12-15)

Base auditada: repositório privado `Korvetlia-Labs/korvetlia-suite`, branch
`main`, commit `5a2592d` (87 arquivos). Método: leitura integral dos docs,
reexecução da suíte, sondas executáveis (schema, planilha, segurança, UI,
REST, backup) e confronto requisito a requisito (`ACCEPTANCE_MATRIX.md`).
**Nenhuma afirmação da entrega anterior foi aceita sem evidência.**

## Resumo quantitativo (70 requisitos)

| Estado | Qtde |
|---|---|
| Implementado e Testado (IT) | 38 |
| Implementado, Teste Incompleto (ITI) | 14 |
| Implementado Parcialmente (IP) | 15 |
| Não Implementado (NI) | 0 |
| Bloqueado por Recurso Externo (BRE) | 3 |
| Não Aplicável | 0 |

> Atualização (2026-12-16): R65 (CI) e R69 (Android) subiram para IT com
> runs verdes; R68/R70 ficam ITI porque assinatura/notarização de
> distribuição depende de Secrets e não foi testada; R67 segue IP
> (Windows ARM64 com viabilidade comprovada no runner nativo, mas
> empacotamento final pendente); R48 (OFX) implementado e testado.
> O billing do GitHub Actions no repositório privado voltou a bloquear
> jobs (ação do proprietário).

Resultado da suíte após as correções: **54 passed** (39 herdados + 15 novos),
`ruff` (E9,F) limpo, `--check` íntegro, recálculo LibreOffice conferido.

## O que já estava funcional na 0.1.0 (confirmado por execução)

- Contrato canônico coerente (78/1.114/124 recontados dos JSONs; contrato×SQLite testado).
- Planilha ODS/XLSX independente, 106 abas, fórmulas recalculando no LibreOffice.
- Núcleo CRM/ERP transacional: conversão orçamento→venda com snapshot, baixa de
  estoque com bloqueio de saldo negativo, liquidação parcial com overpay recusado,
  transferência neutra, comissões, recebimento parcial.
- 31 calculadoras em `Decimal` (zero `float(` no domínio), backup ZIP restaurável,
  licenciamento Ed25519, REST loopback, i18n, catálogo de erros, CI configurado.

## Lacunas encontradas e **corrigidas nesta etapa**

| # | Lacuna (evidência) | Correção | Teste |
|---|---|---|---|
| 1 | `insert/update` ignoravam normalização do validador: bool `"NAO"` (planilha) gravava como verdadeiro | Persistência usa valor normalizado (`database.py`) | `test_bool_string_normalized` |
| 2 | UI: 20 de ~39 módulos; sem busca, editar, arquivar, relatórios, IO, gráfico | 39 módulos, busca global, editar/arquivar (2 passos), filtrar, relatórios (DRE/inadimplência/orçamento), tela Importar/Exportar, gráfico mensal | `test_ui_smoke` |
| 3 | Serviços ausentes: DRE, inadimplência, orçamento×realizado, custo médio, curva ABC, gerar documento, resposta de formulário c/ revisão, busca global, montador de kits, duplicar/versionar template, importação aplicada c/ conflitos | Implementados em `services.py` | 10 testes novos |
| 4 | Curva ABC classificava pelo acumulado *após* o item (item dominante virava C) | Classifica pelo acumulado *anterior* | `test_custo_medio_e_curva_abc` |
| 5 | Kits sem componente `PLANO_ACAO`; 20 templates / 10 kits, especializações escassas | 30 templates (Salões, Oficinas, Alimentação, E-commerce, Educação, Eventos, Transporte, Locadoras, Infoprodutores, Beleza) + 12 kits (Qualidade 5W2H/GUT, Jornada do cliente) | `test_catalogs_expanded_counts` |
| 6 | Planilha sem indicador de inadimplência | Linha com data de referência editável + COUNTIFS (recalculado no LO = 0/1 corretos na DEMO) | sonda LO em TEST_EVIDENCE |
| 7 | Sem OpenAPI; CI sem lint/SBOM e Actions por tag mutável | `docs/api/openapi.json` (+teste de contrato), ruff no CI, `scripts/release/sbom.py`, SHAs completos | `test_openapi_matches_rest_routes` |
| 8 | Sem benchmark reproduzível | `scripts/validation/benchmark.py` (3.000 clientes: 1,27 ms/reg; dashboards ~1 ms) | evidência em TEST_EVIDENCE |

Limitações intencionais **não** foram "corrigidas" com simulação: conectores
externos, entrega de webhooks, builds móveis e editores não-LibreOffice
permanecem declarados pendentes/bloqueados.

## Qualidade (dimensões auditadas)

- **Correção/integridade**: FKs reais, transações por operação, saldo derivado
  de movimentações, snapshots imutáveis, duplicados rejeitados na importação.
- **Segurança**: grep por segredos nos 87 arquivos versionados = 0 achados;
  chave dev fora do Git; SQL com placeholders (f-strings só p/ nomes allowlisted);
  REST recusa host não-loopback; backup adulterado recusado por checksum.
- **Usabilidade**: estados vazios, erros com código+ação, confirmação em 2 passos
  p/ arquivar, busca global; **pendente**: auditoria com usuários/tecnologias assistivas.
- **Desempenho**: benchmark registrado; volumes grandes/multiusuário fora de escopo.

## Gate de conclusão (seção 20 da especificação) — recomendação

Critérios **atendidos com evidência**: 1, 2, 3 (LibreOffice), 4, 5, 6, 7, 10, 11,
12, 13, 16 (técnico), 17, 18, 22, 24. **Atendidos parcialmente**: 8 (templates úteis,
cobertura incompleta), 9 (kits executáveis, montador visual mínimo), 14 (Hub sem
simulações, 1 conector real), 15 (licenciamento dev; produção pendente), 19 (CI
configurado, **sem execução remota** nesta etapa — push não autorizado), 23
(matriz com 23 requisitos não-IT, nenhum silencioso).

**Não atendidos**: 21 (builds validados apenas no Linux; Win/Mac/Android/iOS
bloqueados por runners/certificados/dispositivos) e a perna "plataformas
declaradas" para os demais editores de planilha (R44).

### Recomendação fundamentada: **NÃO aprovar ainda como software concluído integral**

Motivos objetivos: (a) CI remoto nunca executado sobre a versão corrigida;
(b) 4 plataformas sem build/teste real; (c) chave de produção + revisão jurídica
pendentes; (d) 15 requisitos IP + 1 NI (OFX) + 12 ITI com teste incompleto.

**Caminho curto para aprovação** (qualquer uma das vias, decisão do proprietário):
1. Autorizar push → CI verde; **e** declarar formalmente escopo 1.0 = Linux desktop
   (+ planilha), adiando móveis/Win/Mac para 1.1; **e** gerar chave de produção.
2. Ou prover runners/certificados e validar as demais plataformas antes do Gate.

O site público permanece intocado até decisão formal do proprietário.
