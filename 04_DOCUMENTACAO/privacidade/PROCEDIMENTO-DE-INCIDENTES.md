# PROCEDIMENTO DE RESPOSTA A INCIDENTES DE PRIVACIDADE — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Referências:** LGPD arts. 46–50; Resolução CD/ANPD nº 15/2024 (comunicação de incidente de segurança — confirmar texto/prazos vigentes na fonte oficial antes de aplicar); `../seguranca/PROCEDIMENTO-DE-RESPOSTA-A-INCIDENTES.md`.

## 1. Definição

Incidente de segurança com dados pessoais: acesso não autorizado, perda, alteração, destruição, vazamento ou indisponibilidade de dados pessoais sob responsabilidade da Korvetlia (ex.: caixa de e-mail comprometida, banco do License Manager exposto, backup vazado, chave privada comprometida, repositório com segredo).

## 2. Fluxo (detectar → conter → avaliar → notificar → corrigir → registrar)

1. **Detecção e comunicação interna (até 1 dia útil, meta interna):** qualquer pessoa que identificar suspeita deve comunicar imediatamente ao responsável `[PREENCHER — RESPONSÁVEL/CANAL INTERNO]` e ao e-mail oficial com assunto “SEGURANÇA — incidente”. Não apagar evidências.
2. **Contenção:** revogar credenciais/tokens, isolar dispositivos, bloquear acessos, rotacionar chaves afetadas, desconectar sistemas comprometidos; preservar cópias para análise.
3. **Avaliação:** natureza e gravidade, dados e titulares afetados, risco ou dano relevante, causa provável, medidas já adotadas; registrar em ficha `[ANEXO — FICHA DE INCIDENTE]`.
4. **Notificação (quando aplicável):**
   - **ANPD:** quando o incidente possa acarretar risco ou dano relevante aos titulares, nos termos do art. 48 da LGPD e da regulamentação da ANPD. A Resolução CD/ANPD nº 15/2024 prevê prazo de **3 dias úteis** (confirmar vigência/contagem na fonte oficial); a comunicação deve conter descrição do incidente, dados afetados, titulares, medidas e riscos.
   - **Titulares:** quando houver risco/dano relevante, de forma clara, indicando dados, riscos e medidas.
   - **Outras partes:** LICENCIADO (quando dados dele/seus clientes forem afetados em atividade de operador), autoridades policiais/reguladoras quando cabível.
5. **Remediação:** corrigir a causa, aplicar atualização, revisar controles e segredos, monitorar.
6. **Registro:** manter registro de todos os incidentes (inclusive os não notificáveis) com data, descrição, decisão de notificação e fundamento, por `[PREENCHER — PRAZO, sugestão: 5 anos]`.
7. **Pós-incidente:** lições aprendidas em até 10 dias úteis e revisão de procedimentos.

## 3. Comunicação sobre titulares

Não prometer o que não se sabe; descrever fatos, dados envolvidos, risco provável e canais de contato. Preservar a confidencialidade das investigações e dos dados de terceiros.

## 4. Dados de contato

- Responsável interno: `[PREENCHER — NOME/CANAL]`
- E-mail oficial: **jonathandebritolabs@gmail.com**
- Encarregado (DPO): `[PREENCHER — NOME/CONTATO]` (provisoriamente, o e-mail oficial)

## 5. Registro-modelo (ficha de incidente)

| Campo | Conteúdo |
|---|---|
| ID / data/hora da descoberta | `[ ]` |
| Descrição | |
| Dados/titulares afetados | |
| Causa provável | |
| Risco/dano relevante? | Sim/Não (justificar) |
| Ações de contenção | |
| Notificação à ANPD (data/protocolo) | |
| Notificação aos titulares (data/meio) | |
| Correção/remediação | |
| Encerramento/data | |

*Minuta sujeita a revisão jurídica. Não afirmar conformidade integral; prazos oficiais devem ser confirmados na norma vigente da ANPD.*
