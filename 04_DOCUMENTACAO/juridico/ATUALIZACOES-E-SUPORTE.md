# POLÍTICA JURÍDICA DE ATUALIZAÇÕES E SUPORTE — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS (prazos/SLA comerciais) · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Suporte técnico

1.1. A Korvetlia presta suporte técnico complementar relativo ao funcionamento adequado do Software durante o prazo de validade técnica da versão, observado o art. 8º da Lei nº 9.609/1998 e as condições da Proposta Comercial.

1.2. Canal oficial: jonathandebritolabs@gmail.com. Não há portal de tickets, telefone ou atendimento 24×7 salvo contratação específica.

1.3. Escopo, prioridades e prazos de referência estão em `../comercial/SUPORTE.md` e `../comercial/POLITICA-DE-SUPORTE-E-ATUALIZACOES.md`. Prazos só são obrigatórios (SLA) quando previstos em contrato.

1.4. **Validade técnica da versão:** `[PREENCHER — DEFINIR POR VERSÃO/CONTRATO]` (ex.: prazo de manutenção/correções da versão). A licença perpétua não implica suporte gratuito eterno nem atualização gratuita vitalícia; o que está incluído consta da Proposta Comercial.

1.5. Não estão incluídos, salvo contratação: consultoria contábil/fiscal/trabalhista/jurídica, customizações, integração com sistemas de terceiros, suporte a ambientes não homologados, recuperação sem backup.

## 2. Atualizações

2.1. **Canais:** atualizações de desktop e Android são distribuídas por GitHub Releases da organização `Korvetlia-Labs`; iOS/iPadOS depende de canal Apple (App Store/TestFlight/Ad Hoc/MDM) a definir. Não há instalação silenciosa: o LICENCIADO decide instalar, com backup prévio.

2.2. **Integridade e assinatura:** manifestos JSON assinados com Ed25519 (chave separada das chaves UOL e de assinatura de código Tauri), com SHA-256 e assinaturas por plataforma. A verificação de assinatura/hash é condição para instalação.

2.3. **Modos do atualizador:** assistido, manual ou desativado; no modo desativado não há chamada de rede. A rede é usada apenas para verificação/obtenção de atualizações, sem telemetria.

2.4. **Rollback/downgrade:** somente quando autorizado pelo manifesto e compatível; preserva-se backup e nunca se apagam dados novos silenciosamente. Rollback de binário, reversão de migração de banco e restauração de backup são procedimentos distintos.

2.5. **Versões congeladas:** cada versão comercial (ex.: `v1.0.0`) é imutável; correções geram nova versão. O LICENCIADO é responsável por manter cópia/backup da versão adquirida nos termos contratados.

2.6. **Inclusão de atualizações:** `[PREENCHER — POLÍTICA COMERCIAL: INCLUÍDAS OU NÃO NA LICENÇA]`.

## 3. Compatibilidade

Requisitos e limitações de compatibilidade por plataforma (Windows, Linux, macOS, Android, iOS; Excel/LibreOffice) estão em `../compatibilidade/COMPATIBILIDADE.md` e, para o Dashboard, em `docs/desktop-mobile/COMPATIBILITY.md` (quando disponível). A Korvetlia não garante funcionamento em ambientes não testados/declarados.

## 4. Responsabilidades do LICENCIADO

- Manter backup antes de atualizações, restaurações e migrações.
- Validar o ambiente e as versões mínimas suportadas.
- Não instalar atualizações de origem diversa dos canais oficiais.
- Comunicar defeitos de forma reproduzível e sem dados sensíveis.

## 5. Encerramento do suporte

O suporte à versão pode ser encerrado quando a versão for descontinuada, comunicando-se prazo razoável de transição e observado o art. 8º da Lei nº 9.609/1998 para a validade técnica da respectiva versão. Condições comerciais específicas (suporte estendido, manutenção) podem ser negociadas.

*Minuta para revisão jurídica. Prazos, validade técnica e política de atualizações incluídas dependem de definição comercial.*
