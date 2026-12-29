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
| Licença vitalícia x atualizações gratuitas x prazo de validade técnica/suporte | `EULA.md`, política comercial/suporte, `juridico/LICENCA-VITALICIA-E-SERVICOS.md`, `juridico/ATUALIZACOES-E-SUPORTE.md`, Termo Particular (privado) | Lei 9.609/1998, arts. 7º e 8º: compatibilizar a licença vitalícia (direito de uso sem expiração, pagamento único) e o **direito vitalício e gratuito às atualizações e novas releases do mesmo produto efetivamente desenvolvidas e oficialmente disponibilizadas** com a política de suporte/manutenção e o prazo de validade técnica da versão. Deixar claro que o direito às atualizações não cria obrigação de periodicidade/quantidade mínima nem de desenvolvimento de novas funcionalidades, nem implica suporte técnico personalizado, consultoria, treinamento ou desenvolvimento sob encomenda automáticos; direitos incluídos não podem ser reduzidos, restringidos ou retirados unilateralmente |
| Condição comercial de pagamento único e não recorrência | `EULA.md`, política comercial, condições gerais, modelos, `juridico/LICENCA-VITALICIA-E-SERVICOS.md` | Garantir que nenhum documento/site crie assinatura, mensalidade, anuidade, renovação automática ou cobrança recorrente; que o valor total exato conste da proposta antes da aceitação e do contrato; que a licença seja sempre descrita como vitalícia (sem prazo de expiração), sem modalidade temporária comercializada |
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
2. **Política de preços negociada:** preço e condições são definidos individualmente; qualquer material que sugira preço/plano fixo gera risco de oferta vinculante. Mitigação: frase padronizada “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.”; modelos com valor total exato antes da aceitação; nenhum plano/assinatura criado.
3. **Atualizações gratuitas x suporte x validade técnica:** a Lei do Software exige serviços técnicos complementares durante a validade técnica da versão (art. 8º) e que o prazo de validade técnica da versão seja consignado (art. 7º); a política deve conciliar a licença vitalícia, o direito vitalício e gratuito às atualizações do mesmo produto (sem obrigação de desenvolvimento/periodicidade) e a separação de suporte técnico personalizado/manutenção/consultoria/treinamento/desenvolvimento sob encomenda, sem prometer serviços eternos nem retirar unilateralmente direitos incluídos. O Termo Particular deve ser revisado para confirmar aderência ao art. 9º da Lei nº 9.609/1998 e ao art. 7º quanto ao campo de validade técnica da versão.
4. **LGPD:** ausência de encarregado formal, política de retenção e procedimento de verificação de identidade; necessidade de avaliar transferência internacional (GitHub/e-mail) e contratos com operadores.
5. **Consumidor:** se houver venda a pessoa física/consumidor, cláusulas de limitação de responsabilidade e foro devem observar o CDC; o site não deve fazer promessas de resultado.
6. **Terceiros:** dependências MIT/Apache/BSD exigem avisos preservados; não usar bibliotecas GPL/AGPL no produto proprietário; existência de licenças de fontes/imagens deve ser verificada.
7. **Marca:** não foi feita busca formal de anterioridade no INPI; risco de conflito e de uso indevido de ®.
8. **Segurança/incidentes:** necessidade de procedimento de comunicação à ANPD e titulares em prazo razoável (Res. CD/ANPD nº 15/2024 — 3 dias úteis, a confirmar na fonte vigente) quando houver risco relevante.
9. **Atualizador/releases:** assinatura e integridade são controles técnicos, não garantia absoluta; comunicar limitações.
10. **Comunicação comercial:** risco de documentos ou página do site manterem redação antiga (perpétua/temporária/assinatura ou “atualizações só se incluídas na oferta”). Mitigação: varredura global da frase e de termos conflitantes, validador do site (seção 12) e artefatos congelados identificados como redação histórica.
11. **Termo Particular de Licença Vitalícia:** minuta editável gerada em `.docx`/`.pdf` fora dos repositórios Git (pasta privada local) requer revisão por advogado antes do uso; campos de qualificação das partes, valor, foro e validade técnica da versão precisam ser preenchidos sem dados fictícios.

## 4. Informações faltantes

Ver `PENDENCIAS-JURIDICAS-E-CADASTRAIS.md` (dados cadastrais, foro, encarregado, retenção, política de dispositivos, validade técnica/SLA, itens de atualização/suporte incluídos em cada oferta, valor/pagamento de cada proposta, canal iOS etc.).

## 5. Contradições encontradas e tratamento

| Contradição | Tratamento |
|---|---|
| Documentos anteriores indicavam repositórios privados; correção vinculante define produto e website públicos e LM privado | Documentos atualizados; visibilidade oficial registrada em `AUDITORIA-GERAL.md` e `LICENCA`/README |
| Termos diziam “preço sob consulta” sem frase obrigatória | Frase padronizada adotada nos materiais e website: “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.” |
| EULA não deixava explícita a licença compartilhada entre interfaces | EULA e contrato-base revisados para definir uma licença comercial do produto Korvetlia Suite (mesmo `product_id`), abrangendo planilhas e aplicativo, sem nova compra por interface |
| Documentos genéricos de privacidade não refletiam os fluxos reais | Criados inventário de dados, registro de operações, política de retenção, atendimento a titulares, incidentes e anexo de tratamento com placeholders |
| Redação antiga sobre licença perpétua/temporária e ausência de regra explícita de pagamento único | Atualizados EULA, licença proprietária, política comercial, contrato, modelos, site e validador para licença vitalícia sem expiração, pagamento único e vedação de assinatura/mensalidade/anualidade/renovação/cobrança recorrente. Artefatos congelados `v1.0.0` mantêm a redação histórica e estão identificados como legado |

## 6. Recomendação

Submeter os documentos a **revisão jurídica profissional** antes de uso contratual em escala ou publicação como políticas finais, com prioridade para: EULA, contrato-base, política comercial, política de privacidade, termos de uso, limitação de responsabilidade e tratamento de dados. Não há afirmação de conformidade jurídica integral nesta etapa.
