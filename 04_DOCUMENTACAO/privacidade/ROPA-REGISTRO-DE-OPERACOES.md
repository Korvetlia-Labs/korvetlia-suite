# ROPA — REGISTRO DE OPERAÇÕES DE TRATAMENTO DE DADOS PESSOAIS

**Estado do documento:** RASCUNHO · PENDENTE DE DADOS CADASTRAIS · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Base:** art. 37 da LGPD (registro das operações de tratamento). Recomenda-se manter versão assinada/datada e revisão periódica. **Controlador:** `[PREENCHER — NOME/RAZÃO SOCIAL, CNPJ/CPF, ENDEREÇO]`. **Encarregado:** `[PREENCHER]` (provisório: jonathandebritolabs@gmail.com).

| ID | Operação | Finalidade | Categorias de titulares | Categorias de dados | Base legal | Origem | Destinatários/operadores | Transferência internacional | Prazo de retenção | Medidas de segurança (resumo) |
|---|---|---|---|---|---|---|---|---|---|---|
| OP-01 | Registro de acesso ao site (hospedagem) | Segurança e disponibilidade | Visitantes | IP, data/hora, URL, user agent | Legítimo interesse (art. 7º, IX) | Logs de servidor | Provedor de hospedagem `[PREENCHER]` | `[PREENCHER — AVALIAR]` | `[PREENCHER]` | Controle de acesso do provedor; sem cookies/analytics |
| OP-02 | Atendimento por e-mail | Responder, suporte, proposta | Interessados, clientes, titulares | Nome, e-mail, contato, mensagem, anexos | Procedimentos preliminares/contrato (art. 7º, V); legítimo interesse (IX); consentimento quando aplicável | Titular | Provedor de e-mail `[PREENCHER]` | `[PREENCHER — Provedor de e-mail/país]` | `[PREENCHER]` | Caixa com senha forte/2FA `[CONFIRMAR]`; orientação de minimização |
| OP-03 | Propostas, contratos e faturamento | Formalizar, cobrar, cumprir obrigações | Clientes, representantes | Identificação, endereço, contato, dados de faturamento | Execução de contrato (V); obrigação legal (II) | Titular/contrato | Contabilidade `[PREENCHER]`; autoridades | `[PREENCHER]` | `[PREENCHER — prazos legais/fiscais]` | Acesso restrito; arquivos protegidos |
| OP-04 | Emissão e gestão de licenças UOL | Emitir/validar/substituir licenças; integridade e antifraude | Titulares de licença | Nome, e-mail, produto/versão, fingerprint hash, plataforma, IDs, eventos | Execução de contrato (V); legítimo interesse (IX) | UOL Agent (`.uolreq`) | Operadores internos; sem terceiros por padrão | Não há, salvo backup/ferramentas `[PREENCHER]` | Encerramento da relação + `[PREENCHER]` (licença vitalícia sem expiração automática) | Ed25519/SHA-256; chave privada cifrada; acesso restrito; backup criptografado |
| OP-05 | Suporte com envio de arquivos | Diagnosticar e resolver | Solicitantes, terceiros presentes nos dados | Dados contidos nos arquivos enviados | Execução de contrato/consentimento do LICENCIADO (controlador) | LICENCIADO | Operador de suporte (Korvetlia) conforme instruções | `[PREENCHER — se houver]` | `[PREENCHER]` | Minimização/dados fictícios; acesso restrito; DPA quando aplicável |
| OP-06 | Hospedagem de repositórios e releases | Publicar código/docs/releases e histórico | Contribuidores, usuários de GitHub | Metadados de conta/commit | Legítimo interesse/execução de contrato/termos da plataforma | GitHub/contribuidores | GitHub (EUA) | Sim (EUA) — avaliar hipótese legal (arts. 33–36) | Conforme plataforma/histórico | Sem segredos ou dados de clientes em repositórios públicos |
| OP-07 | Segurança e auditoria interna | Prevenir/detectar incidentes, atender direitos | Administradores, titulares | Logs técnicos e registros de atendimento | Legítimo interesse (IX); obrigação legal (II) | Sistemas internos | Autoridades quando exigido | `[PREENCHER]` | `[PREENCHER]` | Menor privilégio; revisão de acessos; procedimento de incidentes |

## Observações

- **Encarregado:** a indicação formal ou justificativa de dispensa nos termos da ANPD está `[PREENCHER]` (ver pendências).
- **Avaliação de impacto (DPIA/RIPD):** `[PREENCHER — AVALIAR NECESSIDADE]`; não identificado tratamento de dados sensíveis em larga escala nas operações atuais.
- **Operadores:** celebrar contratos/DPA com prestadores que tratem dados em nome da Korvetlia (contabilidade, hospedagem, e-mail), conforme `ANEXO-DE-TRATAMENTO-DE-DADOS-DPA.md`.
- **Registro de incidentes:** manter livro próprio conforme `PROCEDIMENTO-DE-INCIDENTES.md`.

*Rascunho de governança — revisar com advogado antes de uso definitivo.*
