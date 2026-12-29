# RELATÓRIO DE REVISÃO JURÍDICA (INTERNA)

**Data:** 29/12/2026  
**Natureza:** relatório interno de riscos e pendências para apoiar revisão por advogado. **Não é parecer jurídico nem aprovação.**

## 1. Legislação e fontes oficiais consultadas

Ver detalhamento e URLs em `../fontes_normativas/FONTES-CONSULTADAS.md`.
- Lei nº 9.609/1998 (Lei do Software)
- Lei nº 9.610/1998 (Direitos Autorais)
- Lei nº 13.709/2018 (LGPD), com alterações destacadas (incluindo Lei nº 15.352/2026 — ANPD)
- Lei nº 8.078/1990 (CDC)
- Decreto nº 7.962/2013 (comércio eletrônico)
- Lei nº 10.406/2002 (Código Civil)
- Lei nº 12.965/2014 (Marco Civil da Internet)
- Lei nº 14.063/2020, MP nº 2.200-2/2001 e Lei nº 12.682/2012 (assinatura/documentos eletrônicos, quando aplicável)
- Portal e regulamentos da ANPD (consulta em 29/12/2026)

## 2. Cláusulas que exigem análise especializada

| Tema | Documento | Ponto de atenção |
|---|---|---|
| Limitação de responsabilidade | `EULA.md`, `TERMOS-DE-USO.md`, contrato-base | Não pode afastar direitos inderrogáveis do consumidor (CDC) nem dolo/culpa grave; em B2B, validar extensão e equilíbrio |
| Licença “perpétua” x prazo de validade técnica/suporte | `EULA.md`, política comercial/suporte | Lei 9.609/1998, art. 8º: compatibilizar promessa de licença perpétua com política de suporte/manutenção e validade técnica da versão |
| Restrições de engenharia reversa | `LICENSE-PROPRIETARIA.md`, EULA | Lei 9.609/1998, art. 6º permite cópia de salvaguarda e hipóteses legais; redigir sem proibir direitos legais |
| Dados pessoais no produto local | Documentos de privacidade | Definir papéis (controlador/operador) conforme o caso concreto; cliente normalmente é controlador dos dados que insere; fornecedor pode ser controlador de dados comerciais e de licenciamento |
| Transferência internacional | Política de privacidade | GitHub (EUA) e eventuais ferramentas de e-mail podem envolver transferência internacional; avaliar hipótese legal e informação ao titular |
| Cookies/analytics | Website | Não há cookies de rastreamento/analytics implementados; confirmar que futuras alterações não introduzam sem atualização da política |
| Assinatura/aceite eletrônico | Modelos comerciais | Definir se aceite por e-mail/PDF é suficiente entre as partes ou se será usada assinatura eletrônica qualificada (Lei 14.063/2020) |
| Foro e resolução de conflitos | EULA/contrato | Em relação de consumo, foro do domicílio do consumidor; em B2B, foro contratual precisa ser preenchido |
| Encarregado (DPO) | Privacidade | Designar formalmente ou justificar dispensa nos termos da ANPD; e-mail oficial é canal provisório |
| Marca | Website/materiais | Não usar ® nem afirmar registro sem confirmação do INPI |

## 3. Riscos identificados

1. **Dados cadastrais ausentes** (razão social, CNPJ, endereço, foro, representante): impede fechar contrato/nota fiscal; risco de documentos incompletos se publicados como definitivos. Mitigação: placeholders + pendências + não publicar como política final.
2. **Política comercial em aberto:** preço e condições são negociados; qualquer material que sugira preço/plano fixo gera risco de oferta vinculante. Mitigação: frase padronizada de proposta comercial; modelos com placeholders.
3. **Suporte x licença perpétua:** a Lei do Software exige suporte durante a validade técnica da versão; a política deve conciliar licença perpétua com obrigações de suporte e atualizações, sem prometer suporte eterno gratuito.
4. **LGPD:** ausência de encarregado formal, política de retenção e procedimento de verificação de identidade; necessidade de avaliar transferência internacional (GitHub/e-mail) e contratos com operadores.
5. **Consumidor:** se houver venda a pessoa física/consumidor, cláusulas de limitação de responsabilidade e foro devem observar o CDC; o site não deve fazer promessas de resultado.
6. **Terceiros:** dependências MIT/Apache/BSD exigem avisos preservados; não usar bibliotecas GPL/AGPL no produto proprietário; existência de licenças de fontes/imagens deve ser verificada.
7. **Marca:** não foi feita busca formal de anterioridade no INPI; risco de conflito e de uso indevido de ®.
8. **Segurança/incidentes:** necessidade de procedimento de comunicação à ANPD e titulares em prazo razoável (Res. CD/ANPD nº 15/2024 — 3 dias úteis, a confirmar na fonte vigente) quando houver risco relevante.
9. **Atualizador/releases:** assinatura e integridade são controles técnicos, não garantia absoluta; comunicar limitações.

## 4. Informações faltantes

Ver `PENDENCIAS-JURIDICAS-E-CADASTRAIS.md` (dados cadastrais, foro, encarregado, retenção, política de dispositivos/renovação/suporte, canal iOS etc.).

## 5. Contradições encontradas e tratamento

| Contradição | Tratamento |
|---|---|
| Documentos anteriores indicavam repositórios privados; correção vinculante define produto e website públicos e LM privado | Documentos atualizados; visibilidade oficial registrada em `AUDITORIA-GERAL.md` e `LICENCA`/README |
| Termos diziam “preço sob consulta” sem frase obrigatória | Frase padronizada adotada nos materiais e website: “Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.” |
| EULA não deixava explícita a licença compartilhada entre interfaces | EULA e contrato-base revisados para definir uma licença comercial do produto Korvetlia Suite (mesmo `product_id`), abrangendo planilhas e aplicativo, sem nova compra por interface |
| Documentos genéricos de privacidade não refletiam os fluxos reais | Criados inventário de dados, registro de operações, política de retenção, atendimento a titulares, incidentes e anexo de tratamento com placeholders |

## 6. Recomendação

Submeter os documentos a **revisão jurídica profissional** antes de uso contratual em escala ou publicação como políticas finais, com prioridade para: EULA, contrato-base, política comercial, política de privacidade, termos de uso, limitação de responsabilidade e tratamento de dados. Não há afirmação de conformidade jurídica integral nesta etapa.
