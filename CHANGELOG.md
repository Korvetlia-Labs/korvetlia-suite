# CHANGELOG — KORVETLIA SUITE

Formato baseado em Keep a Changelog (pt-BR). Datas no formato AAAA-MM-DD.
Versões comerciais congeladas em `05_VERSOES_COMERCIAIS/` não são alteradas.

## [Não lançado] — 2026-12-29 — Prompt Zero: governança, jurídico, LGPD, comercial, PI e segurança

### Adicionado
- **Governança:** `AUDITORIA-GERAL.md`, `PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`, `RELATORIO-DE-REVISAO-JURIDICA.md`, `MATRIZ-DE-CONSISTENCIA.md`, `RELATORIO-FINAL-PROMPT-ZERO.md`, `INDICE-DE-DOCUMENTOS.md`.
- **Fontes normativas:** `FONTES-CONSULTADAS.md` e `INVENTARIO-NORMATIVO.md` (Leis 9.609/1998, 9.610/1998, 13.709/2018 atualizada pela 15.352/2026, 8.078/1990, Decreto 7.962/2013, Código Civil, Marco Civil, ANPD/INPI; aplicabilidade B2B/B2C).
- **Jurídico:** contrato-base de licenciamento, uso permitido, redistribuição, engenharia reversa nos limites legais, cópias e instalação, ativação e dispositivos, atualizações e suporte, encerramento e recuperação (8 documentos).
- **Comercial:** condições gerais, política de suporte e atualizações, procedimento de negociação, modelos de proposta, orçamento, pedido/contratação, termo de aceite, termo de licenciamento e materiais institucionais.
- **Privacidade/LGPD (10 documentos):** política de privacidade, avisos do site e do licenciamento, inventário de dados pessoais, ROPA, política de cookies, retenção, procedimento de incidentes, atendimento a direitos dos titulares e modelo de DPA.
- **Segurança:** política de segurança da informação, política de chaves/credenciais, procedimento de resposta a incidentes e inventário de segredos/repositórios.
- **Propriedade intelectual e terceiros:** política de PI, relatório preliminar de pesquisa de marca (sem afirmação de registro; sem uso de ®) e SBOM consolidado (`SBOM-E-DEPENDENCIAS.md`).

### Alterado
- `LICENSE-PROPRIETARIA.md` e `EULA.md` revisados: licença compartilhada entre interfaces do mesmo produto (`korvetlia-suite`), sem nova compra por interface; estados de documento; limites legais do art. 6º/8º da Lei 9.609/1998; dados cadastrais como placeholder; frase comercial padronizada.
- `POLITICA-COMERCIAL.md` revisada com a frase obrigatória “Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.”, ausência de preço/plano público e remissão aos modelos.
- `README.md` e `PROJECT_STATUS.md` atualizados com o Prompt Zero, visibilidade oficial (produto e site públicos; License Manager privado) e nova validação do site.
- **Website (repo separado):** rodapé e páginas principais com a frase comercial obrigatória; licença compartilhada entre interfaces; privacidade/termos com controlador/DPO como `[PREENCHER — DADO NÃO INFORMADO]`, transferência internacional e retenção em definição; seção de documentos legais em `documentacao.html`; validador com seção 12 → 19 páginas, 17.378 verificações, 0 falhas.

### Não alterado
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e inalterada (`sha256sum -c SHA256SUMS.txt` OK).

## [1.0.0] — 2026-12-29

### Adicionado
- **Planilha integrada** com 121 abas: 68 tabelas de dados/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, hub + 45 calculadoras e 7 abas institucionais/de interface.
- Módulos completos: CRM, Vendas/Comercial, Compras/Fornecedores, Estoque/Logística, Financeiro (receber, pagar, caixa/bancos, transferências, fluxo mensal/diário/semanal, DRE gerencial, orçamento), Serviços/Operações, Produção, Marketing, Pessoas, Documentos, Fiscal gerencial, Relatórios, Calculadoras, Intercâmbio/backup/mobile/licença.
- **45 calculadoras empresariais** independentes com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas.
- Modelo lógico central (`schema.json`), gerador Python, pipeline XLSX→ODS com recálculo real no LibreOffice, demonstração sintética recalculada.
- **Identidade visual Korvetlia** (logos originais, paleta grafite/prata/cromado, design system) aplicada ao workbook, ao License Manager e ao website.
- **CLI `intercambio.py`** com 14 modelos CSV UTF-8, validação prévia (tipos, listas, CPF/CNPJ, e-mail, obrigatórios, FKs, duplicidades), aplicação sem exclusão, backup automático, exportação CSV/XLSX/ODS/PDF/JSON, backup ZIP com manifesto/SHA-256 e restauração verificada.
- **UOL lado cliente**: painel `LICENCA`, adaptadores Excel VBA e LibreOffice Basic, schemas JSON, documentação e testes de fluxo; sem chaves privadas.
- Documentação completa (README, manual, guia rápido, dicionário de dados, fórmulas e calculadoras, módulos, arquitetura, compatibilidade, matriz de compatibilidade, segurança e privacidade, licenciamento, política comercial, termos de uso, EULA, suporte, instalação, solução de problemas, testes, histórico, roadmap, status, licenças de terceiros, pendências de referência).
- Licença proprietária e avisos: `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`; contato oficial jonathandebritolabs@gmail.com.
- Testes automatizados com recálculo real (LibreOffice 26.2), casos-limite de calculadoras, ODS↔XLSX, CLI/backup e validações de segurança estrutural.
- Versão comercial congelada `v1.0.0` com hashes SHA-256 e manifesto.

### Alterado (reestruturação do repositório)
- O conteúdo antigo do repositório `korvetlia-suite` (aplicativo Python/Kivy e artefatos móveis) foi removido da branch principal por meio de commit de substituição, preservando o histórico Git, tags antigas e backup espelho privado local. A documentação desta versão refere-se exclusivamente à nova realidade (software de gestão baseado em planilhas).
- Repositórios separados: `korvetlia-suite` (produto), `korvetlia-suite-license-manager` (administrativo/UOL) e `korvetlia-suite-website` (site institucional), cada um com Git próprio.

### Limitações conhecidas
- Excel Desktop, OnlyOffice, WPS Office e aplicativos móveis não testados neste ambiente (matriz de compatibilidade registra).
- Adaptadores de licenciamento revisados por inspeção, não executados em runtime neste ambiente.
- Especificação UOL externa não fornecida; implementação segue contrato técnico consolidado (registrado em `PENDENCIAS-REFERENCIA.md`).
- Saldo de estoque consolidado por produto (não por depósito); inventário não ajusta saldo automaticamente (ajuste via `EST_MOVIMENTOS`).
- Pendências do website: capturas reais de produto (a inserir nesta release), domínio oficial (sitemap/canonical) e revisão jurídica das minutas legais.
- Licença pública de produção do UOL: deve ser gerada em ambiente administrativo protegido (nenhuma chave privada foi embarcada).
