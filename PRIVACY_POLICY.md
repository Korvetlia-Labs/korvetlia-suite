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

## Atualização LGPD (rascunho para revisão jurídica)

- **Papeis**: o licenciado é controlador dos dados do seu negócio; a
  Korvetlia Labs pode atuar como operadora em suporte técnico solicitado.
- **Bases legais** (art. 7º): execução de contrato de licença, cumprimento de
  obrigação legal, exercício regular de direitos e, quando aplicável,
  consentimento (ex.: contato comercial).
- **Dados tratados**: dados cadastrais do licenciado (nome/e-mail de compra,
  identificador público da instalação), dados de uso técnico mínimos.
- **Retenção**: dados do negócio ficam no dispositivo do licenciado até
  exclusão por ele; registros de emissão/licença são mantidos pelo prazo
  necessário ao cumprimento de obrigações legais e ao suporte.
- **Compartilhamento**: provedor de hospedagem do site (GitHub Pages, EUA) e
  processadores de pagamento, quando contratados.
- **Transferência internacional**: ocorre apenas para os provedores acima,
  com as salvaguardas contratuais aplicáveis (arts. 33–36).
- **Direitos do titular (art. 18)**: confirmação, acesso, correção,
  anonimização/bloqueio/eliminação, portabilidade, informação sobre
  compartilhamento e revogação de consentimento. Canal: [CONTATO DO
  ENCARREGADO A DEFINIR PELO PROPRIETÁRIO].
- **Incidentes (art. 48)**: comunicação à ANPD e aos titulares afetados
  quando aplicável.
- **Encarregado (DPO, art. 41)**: [NOME/CONTATO A DEFINIR].

> Rascunho técnico. Não declara conformidade legal; depende de revisão por
> profissional e da definição dos dados do fornecedor.
