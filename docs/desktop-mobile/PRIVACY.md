# Privacidade e proteção de dados — 0.3.0

## 1. Resumo

O Korvetlia Suite Dashboard é **local-first e offline por construção**:
- **Não há telemetria, analytics, rastreamento, publicidade ou conta em nuvem.**
- **Nenhum dado sai da máquina** por ação do aplicativo: não existe cliente HTTP no binário; a UI não carrega scripts, fontes ou imagens remotas (CSP `default-src 'self'`).
- A única execução de processo externo é opcional (modo legado): o binário cliente `uol-agent` (local), para consultar o status de licença. A ativação principal por serial é feita internamente no Dashboard, sem processo externo, e a exportação ODS usa o LibreOffice local (`soffice`) apenas quando escolhida.
- Os dados ficam em `<data-dir>/korvetlia.db` (SQLite) e em `<data-dir>/backups/*.zip` / `pre-restore-*.db`, sob controle do usuário da máquina.

## 2. Dados tratados

Conforme o uso, o banco pode conter dados pessoais e financeiros inseridos pelo próprio usuário: clientes/leads (nome, CPF/CNPJ, e-mail, telefone, endereço), fornecedores, colaboradores, respostas de formulários de onboarding/satisfação (incluindo consentimento LGPD registrado no formulário de onboarding), títulos financeiros, documentos (caminho local de arquivo), histórico de ações (`audit_log`) e dados de licença retornados pelo agente (titular, e-mail, `license_id`, `key_id`, fingerprint).

**Não são coletados** pelo app: geolocalização, dados de hardware brutos (o fingerprint é apenas o hash informado pelo agente), credenciais, dados de navegação ou métricas de uso.

## 3. Papéis e bases legais (LGPD)

- O **controlador** dos dados é quem opera o aplicativo (o negócio/usuário), pois decide o que cadastrar e onde guardar. O desenvolvedor do app não recebe dados.
- O app é uma **ferramenta local** de tratamento; não realiza transferência internacional, não compartilha dados com terceiros e não toma decisões automatizadas sobre titulares.
- O formulário integrado de onboarding inclui o campo "Cliente ciente do tratamento local dos dados (LGPD)" para registro do consentimento/ciência; o uso desse campo e a elaboração de política de privacidade própria são responsabilidade do controlador.

## 4. Retenção, exclusão e portabilidade

- **Exclusão:** registros podem ser excluídos na UI (protegidos por FK quando vinculados). Exclusões são físicas do banco ativo; cópias podem permanecer em backups até que sejam removidas pelo usuário.
- **Portabilidade/exportação:** exportação CSV/JSON por entidade e exportação total JSON.
- **Backups:** ficam na pasta local de backups; não há envio automático. O usuário deve protegê-los e descartá-los conforme sua política.
- **Auditoria:** `audit_log` guarda ações localmente (ator `local`), sem IP nem identificador de dispositivo além do que estiver nos dados.

## 5. Segurança e incidentes

- Não há criptografia em repouso (banco/backups); recomenda-se disco cifrado e permissões restritas no diretório de dados.
- Em caso de perda do dispositivo, os dados locais e backups devem ser tratados como potencialmente expostos.
- Como não há transmissão de dados pelo app, não há canal de exfiltração de rede embutido; o risco principal é acesso local ao arquivo/processo (ver `SECURITY.md`, risco 1: ausência de autenticação na API local).

## 6. Contato e escopo

Este documento descreve o comportamento técnico do aplicativo 0.3.0. Ele não substitui a política de privacidade do produto nem orientação jurídica. Dúvidas sobre o produto: `jonathandebritolabs@gmail.com` (conforme tokens de marca do repositório).
