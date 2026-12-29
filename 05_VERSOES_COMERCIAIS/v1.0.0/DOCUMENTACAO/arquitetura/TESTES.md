# TESTES — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Como executar

```bash
# A partir da raiz do repositório korvetlia-suite
python3 03_TESTES/run_tests.py --report 03_TESTES/RELATORIO-TESTES.json
```

- `--skip-slow`: pula os recálculos adicionais no LibreOffice (mais rápido; não usar na verificação final).
- O script usa o openpyxl vendorizado e chama o LibreOffice (`soffice`) headless; requer os artefatos de `02_BUILD/` gerados por `build_all.py`.

Rebuild completo antes da verificação final:

```bash
python3 01_PRODUCAO/KORVETLIA_SUITE/generators/build_all.py
python3 03_TESTES/run_tests.py --report 03_TESTES/RELATORIO-TESTES.json
```

## 2. O que é testado

### 2.1 Estrutura e conteúdo do XLSX
- Integridade ZIP, 121 planilhas esperadas (68 tabelas + 11 dashboards + 3 demonstrativos + 4 relatórios + hub + 45 calculadoras + 7 institucionais), planilha ativa 00_INICIO.
- >250 mil fórmulas, >300 validações, >250 regras de formatação condicional, 25 gráficos, >250 hyperlinks internos, proteção em todas as abas, navegação alcançável, logotipo/imagem na capa, textos institucionais e painel `LICENCA`.
- Sem macros VBA, sem links externos de pasta de trabalho, sem URLs remotas em células/fórmulas, sem tokens/placeholders não resolvidos.

### 2.2 Fórmulas com recálculo real (LibreOffice Calc)
- O dataset sintético `03_TESTES/formulas/seed_dataset.py` preenche dados fictícios de todos os módulos; o LibreOffice recalcula e o teste lê os valores em cache.
- Zero erros de fórmula (`#VALUE!`, `#REF!`, `#DIV/0!`, `#NAME?`, `#N/A`, `Err:`) em todas as ~300 mil fórmulas.
- ~90 verificações de valores de módulos contra referência independente: produtos/estoque/custo médio; pedidos/itens/receita/custo/lucro/comissão; compras/prazos/atrasos; estoque/ABC/consumo/produção; CRM/clientes/pipeline/atividades; financeiro (recebíveis/pagáveis/avulsos/saldos); serviços/projetos; produção; marketing; pessoas; documentos/fiscal; metas/orçamento; DRE; fluxo de caixa; relatórios; dashboards.
- Valores conferidos incluem DRE (receita bruta 750, líquida 650, lucro bruto 230, despesas 1500, tributos 39, resultado −1309), fluxo (saldo inicial 15000, realizado final 11636,67, projetado 8615), aging (receber 978,33 / pagar 4000), KPIs de dashboards e top rankings.

### 2.3 Calculadoras
- 69 verificações de valores de referência independentes em Python cobrindo as 45 calculadoras (ex.: Price, VP/VF, ROI, payback, ponto de equilíbrio, custo médio, ABC, cenários tributários).
- Casos-limite: markup negativo; percentuais ≥100% em formação de preço/preço mínimo (resultado em branco, sem erro); taxa zero em juros compostos/parcelamento/financiamento; fluxo zero em payback; quantidade zero em custo médio; z zero em estoque de segurança.
- Cada calculadora possui memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas no schema.

### 2.4 ODS e compatibilidade
- Integridade ZIP e `mimetype` OpenDocument; 121 tabelas nativas; ~300 mil fórmulas nativas; 25 gráficos; validações; formatação condicional; hyperlinks internos; imagem; sem macros/scripts; metadados Korvetlia.
- ODS oficial vazio convertido para XLSX e recalculado: zero erros de fórmula.
- ODS da demonstração convertido para XLSX: equivalência de valores com o XLSX recalculado em pontos-chave (fórmulas, recebíveis, saldos, DRE, dashboard) e zero erros.
- Exportação PDF via CLI (LibreOffice) em arquivo de teste.

### 2.5 Intercâmbio, backup e segurança
- Validadores CPF/CNPJ/CEP/telefone/e-mail.
- Importação de clientes: validação sem gravar; aplicação com backup; normalização de documento; data; rejeição de duplicidades (chave/documento/e-mail); rejeição de documento/e-mail/data/lista inválidos; rejeição de FK inexistente.
- Exportação CSV (apenas linhas preenchidas) e JSON (121 abas).
- Backup + restauração com SHA-256; não sobrescrita sem `--forcar`; rejeição de backup adulterado.
- Proteção de planilha é declarada como não criptográfica; sem macros/URLs externas no XLSX.

### 2.6 Licenciamento (repositório separado)
- No repositório `korvetlia-suite-license-manager`: `cargo test --workspace` → 124 testes (protocolo/canonicalização, core/Ed25519, hardware/fingerprint, storage/SQLite/backup, agent/CLI, HTTP API, UI estática), `cargo clippy -D warnings`, `cargo fmt --check`, build release e `scripts/smoke-e2e.sh` (30 verificações). Resultados e limitações em `docs/TESTES.md` daquele repositório.
- Adaptadores Excel/LibreOffice: revisão sintática; **não executados** em runtime neste ambiente.

## 3. Testes NÃO executados e motivos

| Teste | Motivo |
|---|---|
| Abertura/recálculo no Microsoft Excel Desktop (Windows/macOS) | Ambiente Linux sem Excel |
| OnlyOffice / WPS Office / Excel Mobile / Google Sheets | Aplicativos indisponíveis no ambiente |
| Execução das macros VBA (Excel) e LibreOffice Basic | Sem Excel; macro Basic não executada em ambiente gráfico |
| Assinatura de binários/instaladores Windows | Sem ambiente Windows/certificados |
| Teste de usabilidade com usuários finais | Fora do escopo automatizado desta sessão |
| Carga com bases no limite máximo de todas as tabelas simultaneamente | Testado com dataset sintético representativo; não com 100% de ocupação em todas as abas |

## 4. Resultado da última execução

Ver `03_TESTES/RELATORIO-TESTES.json` (gerado por `run_tests.py --report`) e o resumo em `PROJECT_STATUS.md`. O relatório registra cada verificação, data/hora e contagem de aprovados/falhas.
