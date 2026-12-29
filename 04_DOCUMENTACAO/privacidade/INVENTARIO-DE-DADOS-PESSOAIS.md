# INVENTÁRIO DE DADOS PESSOAIS — KORVETLIA SUITE

**Estado do documento:** RASCUNHO / PENDENTE DE DADOS CADASTRAIS · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Controlador:** `[PREENCHER — NOME/RAZÃO SOCIAL E CNPJ/CPF]` · **Contato:** jonathandebritolabs@gmail.com

| # | Conjunto de dados | Titulares | Dados | Fonte | Finalidade | Base legal | Onde fica armazenado | Compartilhamento | Retenção |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Logs do site (quando publicado) | Visitantes | IP, data/hora, página, user agent | Provedor de hospedagem | Segurança/disponibilidade | Legítimo interesse (art. 7º, IX) | Servidor do provedor | Provedor de hospedagem | `[PREENCHER — DEFINIR]` |
| 2 | Contato por e-mail | Interessados, clientes | Nome, e-mail, telefone/empresa, mensagem, anexos | Próprio titular | Responder, suporte, proposta | Procedimentos preliminares/contrato; legítimo interesse; consentimento se aplicável | Caixa de e-mail institucional (provedor `[PREENCHER]`) | Provedor de e-mail; autoridades se exigido | `[PREENCHER — DEFINIR]` |
| 3 | Proposta e contratação | Clientes, representantes | Nome/razão social, CNPJ/CPF, endereço, cargo, e-mail, dados de faturamento | Próprio titular | Contrato, faturamento, obrigações legais | Execução de contrato; obrigação legal | Arquivos da Korvetlia; e-mail; eventual sistema de faturamento `[PREENCHER]` | Contabilidade `[PREENCHER]`, autoridades | Obrigações fiscais/legais (`[PREENCHER — PRAZO]`) |
| 4 | Licenciamento UOL | Titulares de licença, contatos | Nome, e-mail, produto/versão, fingerprint hash, plataforma, IDs, histórico | UOL Agent / License Manager | Emitir/administrar licenças, suporte, evitar fraude | Execução de contrato; legítimo interesse | License Manager (SQLite admin) + `.uollic`/`.uolstate` no cliente | Nenhum (salvo autoridades/operadores) | Enquanto vigente a licença + `[PREENCHER — PRAZO]` |
| 5 | Suporte | Usuários solicitantes | Dados enviados voluntariamente no chamado e anexos | Próprio titular | Diagnosticar/resolver | Contrato/procedimentos preliminares; consentimento quando aplicável | Caixa de e-mail; arquivos de análise | Provedor de e-mail | `[PREENCHER — DEFINIR]` |
| 6 | Acesso a repositórios públicos do GitHub | Contribuidores/usuários do GitHub | Nome de usuário, e-mail de commit (se público), dados de conta | GitHub | Hospedagem de código/documentação/releases | Legítimo interesse/execução de contrato/consentimento do usuário na plataforma | GitHub (EUA) | GitHub | Conforme GitHub e histórico do Git |
| 7 | Dados de negócio inseridos no Software | Clientes do LICENCIADO, colaboradores, terceiros | Variáveis (CRM, financeiro, RH etc.) | Próprio LICENCIADO | Decidida pelo LICENCIADO (controlador) | Responsabilidade do LICENCIADO | Dispositivo/arquivo do LICENCIADO | Não acessados pela Korvetlia por padrão | Definida pelo LICENCIADO |
| 8 | Segurança/auditoria de acessos administrativos | Administradores/operadores | Logs de acesso, registros de auditoria | Sistemas internos | Segurança e integridade | Legítimo interesse/obrigação legal | Ambiente administrativo protegido | Autoridades se exigido | `[PREENCHER — DEFINIR]` |

## Observações

1. A Korvetlia **não** possui cadastro online de clientes, newsletter, cookies de rastreamento ou analytics.
2. Dados de negócio dos clientes do LICENCIADO não são tratados pela Korvetlia por padrão; se houver suporte com envio de arquivo, aplica-se o DPA e a minimização.
3. Campos `[PREENCHER]` dependem de decisões cadastrais e jurídicas (ver `../governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`).
4. Revisar este inventário sempre que novo canal, ferramenta, formulário ou integração for adicionado.

*Documento interno de governança de privacidade — não é parecer jurídico.*
