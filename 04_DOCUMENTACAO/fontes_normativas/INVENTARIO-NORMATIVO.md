# INVENTÁRIO NORMATIVO E MATRIZ DE APLICABILIDADE

**Estado do documento:** RASCUNHO / MINUTA PARA REVISÃO JURÍDICA  
**Versão:** 0.2 (Prompt Zero) · **Data:** 29/12/2026  
**Data:** 29/12/2026 · **Estado:** RASCUNHO / MINUTA PARA REVISÃO JURÍDICA

| Tema | Norma(s) de referência | Aplica-se a | Obrigações/controles identificados | Documento interno relacionado |
|---|---|---|---|---|
| Proteção do programa de computador | Lei 9.609/1998; Lei 9.610/1998 | Software, código, documentação, manuais, website | Contrato de licença; avisos de titularidade; proteção de cópias não autorizadas; cópia de salvaguarda; suporte técnico na validade da versão; não usar licenças open source incompatíveis | `LICENSE-PROPRIETARIA.md`, `EULA.md`, `04_DOCUMENTACAO/juridico/CONTRATO-BASE-DE-LICENCIAMENTO.md`, `POLITICA-DE-PROPRIEDADE-INTELECTUAL.md` |
| Licenciamento e comercialização B2B | Código Civil (Lei 10.406/2002); Lei 9.609/1998 | Proposta, contrato, aceite, suporte | Boa-fé; forma de aceite; escopo; preço negociado; obrigações de suporte; nulidades legais (art. 10, §1º, Lei 9.609) | Modelos comerciais; `EULA.md` |
| Relação de consumo B2C | CDC (Lei 8.078/1990); Decreto 7.962/2013 quando houver comércio eletrônico | Clientes consumidores; futura contratação online | Informação clara; publicidade não enganosa; atendimento; direitos do consumidor; não afastar direitos legais por contrato | `TERMOS-DE-USO.md`, `POLITICA-COMERCIAL.md`, `SUPORTE.md` |
| Contratação eletrônica | Decreto 7.962/2013; Lei 14.063/2020; MP 2.200-2/2001; Lei 12.682/2012 | Website (sem checkout atual) e aceite eletrônico futuro | Identificação das partes; informações claras; registro de aceite; assinatura eletrônica quando adotada; conservação de documentos | Modelo de aceite; `POLITICA-COMERCIAL.md` |
| Proteção de dados pessoais | LGPD (Lei 13.709/2018, atualizada pela Lei 15.352/2026); regulamentos ANPD | Website, suporte, licenciamento, dados inseridos pelo cliente | Finalidade, necessidade, transparência, segurança; direitos dos titulares; registro de operações; incidentes; papéis controlador/operador conforme o caso | Documentos em `04_DOCUMENTACAO/privacidade/` |
| Segurança da informação | LGPD arts. 46–48; boas práticas; política interna | Website, repositórios, licenciamento, backups | Medidas técnicas e administrativas; controle de acesso; gestão de chaves; resposta a incidentes; backup; auditoria | `SEGURANCA-DA-INFORMACAO.md`, `POLITICA-DE-CHAVES-E-CERTIFICADOS.md`, `PROCEDIMENTO-DE-INCIDENTE.md` |
| Propriedade intelectual de terceiros | Licenças MIT/Apache/BSD etc. de dependências; Lei 9.610/1998 | Código, bibliotecas, ícones, fontes, imagens, documentação | Preservar avisos; não relicenciar código de terceiros como proprietário; inventariar licenças; evitar GPL/AGPL incompatíveis | `THIRD_PARTY_NOTICES.md`, `INVENTARIO-DE-DEPENDENCIAS.md`, SBOM |
| Marca | Lei 9.279/1996 (propriedade industrial); INPI | Nome, logotipos, identidade visual | Não usar ® sem registro; pesquisa de anterioridade; não afirmar registro inexistente | `RELATORIO-PESQUISA-DE-MARCA.md` |
| Suporte e atualizações | Lei 9.609/1998 art. 8º; contrato | Clientes licenciados | Definir validade técnica, escopo e condições de suporte/manutenção em contrato/proposta | `POLITICA-DE-SUPORTE-E-ATUALIZACOES.md` |

## Limites desta análise

- Não substitui parecer jurídico individualizado.
- A aplicabilidade concreta depende de quem contrata (B2B/B2C), onde reside, canal de contratação, dados tratados e contrato firmado.
- O website atual não processa pagamentos nem possui checkout; não há política de cookies de rastreamento porque não há cookies de rastreamento/analytics implementados.
