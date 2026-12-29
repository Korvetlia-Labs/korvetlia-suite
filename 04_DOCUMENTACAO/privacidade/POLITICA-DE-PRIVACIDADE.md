# POLÍTICA DE PRIVACIDADE — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Controlador:** `[PREENCHER — NOME/RAZÃO SOCIAL, CNPJ/CPF, ENDEREÇO]` ("Korvetlia")  
**Encarregado (DPO):** `[PREENCHER — NOME/CONTATO OU JUSTIFICATIVA DE DISPENSA]` · Canal provisório: jonathandebritolabs@gmail.com  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.

> Minuta elaborada com base na Lei nº 13.709/2018 (LGPD), com as alterações vigentes, incluindo a Lei nº 15.352/2026. Não é parecer jurídico. Dados entre colchetes estão pendentes de definição.

## 1. Escopo e papéis

1.1. Esta política abrange: (a) o site institucional estático; (b) o contato por e-mail; (c) propostas e contratação; (d) o licenciamento UOL (solicitação/ativação/gestão de licenças); (e) o suporte; (f) o repositório público e releases.

1.2. **Dados de negócio inseridos no Software:** o LICENCIADO (e não a Korvetlia) é o controlador dos dados que decide inserir no workbook ou no Dashboard. O Software é local-first: a Korvetlia não acessa esses dados por padrão, não opera nuvem e não coleta telemetria. O LICENCIADO deve manter sua própria política e bases legais para os dados de seus clientes, colaboradores e terceiros.

1.3. **Dados de licenciamento, contrato e suporte:** a Korvetlia atua como controladora dos dados necessários à proposta, contratação, emissão/gestão de licença, suporte e obrigações legais.

1.4. Quando a Korvetlia acessar dados do LICENCIADO em atividade de suporte (ex.: análise de arquivo enviado), atuará como operadora apenas na medida das instruções do LICENCIADO, conforme o DPA (`ANEXO-DE-TRATAMENTO-DE-DADOS-DPA.md`), e recomenda-se o envio de dados fictícios/minimizados.

## 2. Dados tratados e finalidades

| Contexto | Dados | Finalidades | Bases legais (LGPD) |
|---|---|---|---|
| Site estático | Sem coleta automática; logs técnicos do provedor de hospedagem (quando publicado): IP, data/hora, página, user agent | Segurança, disponibilidade e funcionamento da infraestrutura | Legítimo interesse (art. 7º, IX) na segurança; obrigação legal quando aplicável |
| E-mail/contato | Nome, e-mail, telefone/empresa (se informados), mensagem, anexos | Responder, prestar suporte, elaborar propostas, procedimentos preliminares à contratação | Procedimentos preliminares/execução de contrato (art. 7º, V), legítimo interesse (art. 7º, IX), consentimento quando aplicável |
| Proposta/contratação | Nome/razão social, CNPJ/CPF, endereço, representante, e-mail, dados de faturamento | Formalizar proposta/contrato, faturamento, obrigações fiscais e legais | Execução de contrato (art. 7º, V); cumprimento de obrigação legal (art. 7º, II) |
| Licenciamento UOL | Nome, e-mail, produto/versão, plataforma, fingerprint hash SHA-256 do dispositivo, nonce, IDs de licença/ativação, histórico de eventos | Emitir, ativar, validar, substituir e revogar licenças; prevenir fraude; suporte | Execução de contrato (art. 7º, V); legítimo interesse (art. 7º, IX) em segurança/fraude |
| Suporte | Dados enviados voluntariamente (incluindo anexos) | Diagnosticar e resolver chamados | Procedimentos preliminares/execução de contrato; consentimento quando aplicável |

### 2.1. Dados pessoais sensíveis

A Korvetlia não solicita dados pessoais sensíveis (art. 5º, II, LGPD) para as finalidades acima. Caso o LICENCIADO os insira em seu próprio ambiente, ele é o controlador e deve observar regime legal específico; em suporte, não enviar dados sensíveis sem necessidade.

### 2.2. Crianças e adolescentes

O produto e o site são destinados a profissionais e empresas; não há coleta intencional de dados de crianças/adolescentes.

### 2.3. Decisões automatizadas

Não há decisões automatizadas que afetem titulares. A validação criptográfica de licença é controle técnico-contratual, não perfilamento.

## 3. Dados no produto local (local-first)

3.1. O workbook e o Dashboard armazenam os dados no dispositivo/arquivo do LICENCIADO. **Não há telemetria, analytics, envio automático de dados, publicidade ou rastreamento.**

3.2. O UOL Agent só envia dados se o usuário gerar/enviar o `.uolreq`; o arquivo contém os dados do titular e o fingerprint hash (sem IP/MAC). No mobile, será utilizado identificador app-scoped, sem IMEI/IMSI/número de série.

3.3. A verificação de atualizações (quando habilitada) conecta-se apenas ao canal oficial para consultar manifesto/releases; não envia dados de uso. No modo “desativado” não há chamada de rede.

## 4. Compartilhamento e transferência internacional

4.1. Não há venda de dados pessoais nem compartilhamento para publicidade.

4.2. Poderão ocorrer com: (a) provedores de e-mail/e-commerce/faturamento e hospedagem, conforme necessidade operacional; (b) GitHub (hospedagem de repositórios/releases, com sede nos EUA) para código, documentação e releases — não são publicados dados pessoais de clientes; (c) autoridades, quando legalmente exigido; (d) prestadores de suporte/contabilidade sob confidencialidade.

4.3. Transferências internacionais (ex.: GitHub e provedor de e-mail com servidores fora do Brasil) serão avaliadas conforme arts. 33–36 da LGPD. Provedor de e-mail: `[PREENCHER — CONFIRMAR PROVEDOR E PAÍS DE ARMAZENAMENTO]`. Base/hipótese legal da transferência: `[PREENCHER — AVALIAR COM ADVOGADO]`.

## 5. Retenção e eliminação

Os prazos estão detalhados em `POLITICA-DE-RETENCAO.md`. Em regra, os dados são mantidos enquanto houver contrato/relação, obrigação legal ou necessidade legítima, sendo eliminados ou anonimizados após. Prazos pendentes: `[PREENCHER — DEFINIR]`.

## 6. Direitos do titular

Nos termos do art. 18 da LGPD, o titular pode solicitar confirmação, acesso, correção, anonimização/bloqueio/eliminação, portabilidade, informação sobre compartilhamento, revogação do consentimento e petição à ANPD, entre outros. O atendimento segue `ATENDIMENTO-A-DIREITOS-DOS-TITULARES.md`. Canal: **jonathandebritolabs@gmail.com** (assunto “Privacidade — titular de dados”). Dados de clientes inseridos no Software devem ser solicitados diretamente ao respectivo controlador (o LICENCIADO).

## 7. Segurança e incidentes

7.1. Medidas técnicas e administrativas: acesso restrito, senhas fortes/autenticação em duas etapas quando disponível, criptografia de chaves administrativas, minimização, backups protegidos, revisão de repositórios antes de publicação, ausência de segredos em código.

7.2. Incidentes que possam acarretar risco ou dano relevante serão avaliados e, quando aplicável, comunicados à ANPD e aos titulares, na forma dos arts. 46–48 da LGPD e da regulamentação vigente (ver `PROCEDIMENTO-DE-INCIDENTES.md`). Nenhum sistema é imune a incidentes.

## 8. Cookies e tecnologias similares

O site é estático e **não utiliza cookies**, analytics, pixels ou scripts de terceiros. Ver `POLITICA-DE-COOKIES.md`. Se isso mudar, esta política e a de cookies serão atualizadas, com mecanismo de consentimento quando necessário.

## 9. Alterações

Esta política pode ser atualizada; a data e o estado do documento serão indicados. Alterações relevantes serão comunicadas quando legalmente exigido.

## 10. Contato

**Korvetlia** — `[PREENCHER — NOME/RAZÃO SOCIAL, ENDEREÇO]`  
E-mail: **jonathandebritolabs@gmail.com**  
Encarregado (DPO): `[PREENCHER — NOME/CONTATO]` (provisoriamente, o canal de e-mail acima).

*Minuta sujeita a revisão jurídica profissional. Não afirma conformidade integral com LGPD.*
