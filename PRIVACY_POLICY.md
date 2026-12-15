# Política de Privacidade — Korvetlia Suite

Vigência: a partir da primeira distribuição comercial. Última revisão: 2026-12-15.

## Modelo local-first

- **Sem telemetria, sem analytics, sem rastreamento, sem transmissão automática.**
- Os dados ficam em um banco SQLite no dispositivo do usuário
  (offline, sem servidor, sem nuvem obrigatória, sem conta externa).
- Logs locais sem informações sensíveis; exportação de diagnóstico somente
  por ação explícita do usuário.

## Dados pessoais (LGPD)

O usuário (controlador) decide quais dados cadastra (clientes, contatos,
equipe). O software aplica minimização: não armazena senhas, credenciais
bancárias nem dados completos de cartão. Consentimento de contato é um
campo próprio em `CLIENTES.consentimento_contato`.

## Segurança implementada

SQL parametrizado, chaves estrangeiras, transações, backups ZIP com
checksums, proteção contra formula injection (CSV/planilhas), importações
tratadas como dados não confiáveis, sem execução de macros/scripts externos.

## Direitos do titular

Exportação completa (planilha, CSV, JSON, ZIP) a qualquer momento, sem
dependência de licença ativa. Exclusão: arquivamento lógico preserva
histórico; a eliminação definitiva de uma base é feita pelo backup/remoção
do próprio arquivo pelo usuário.

## Observação jurídica

Esta política descreve o comportamento técnico do produto. A conformidade
jurídica plena (LGPD e demais normas) exige revisão jurídica do negócio
concreto de cada licenciado.
