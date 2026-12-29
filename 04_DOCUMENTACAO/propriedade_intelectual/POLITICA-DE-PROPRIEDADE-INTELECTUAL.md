# POLÍTICA DE PROPRIEDADE INTELECTUAL — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS (titularidade formal/contratos) · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · **Titularidade comercial:** Korvetlia · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Objetivo

Definir a titularidade, a proteção e as regras de uso dos ativos intelectuais do Korvetlia Suite: código, planilhas, modelo lógico, documentação, identidade visual, marca, textos, imagens, templates e kits.

## 2. Ativos abrangidos e titularidade

| Ativo | Onde está | Titularidade declarada |
|---|---|---|
| Código do gerador (`kvgen`), CLI de intercâmbio, schemas e automações | `01_PRODUCAO/`, `00_REFERENCIAS/` | Korvetlia (salvo componentes de terceiros identificados) |
| Workbook oficial XLSX/ODS (121 abas), fórmulas, dashboards, calculadoras, relatórios | `02_BUILD/`, `05_VERSOES_COMERCIAIS/v1.0.0/` | Korvetlia |
| Aplicativo Korvetlia Suite Dashboard (código Rust, frontend, banco, templates, kits) | `apps/korvetlia-suite-dashboard/` (em desenvolvimento) | Korvetlia (a confirmar autoria/cessão de contribuições) |
| Documentação, manuais, guias e textos | `04_DOCUMENTACAO/`, `docs/` | Korvetlia |
| Marca, logotipos, símbolos, tipografia e identidade visual | `00_REFERENCIAS/IDENTIDADE_VISUAL/` | Korvetlia (registro de marca não confirmado — ver `RELATORIO-PESQUISA-DE-MARCA.md`) |
| Site institucional | repositório `korvetlia-suite-website` | Korvetlia |
| License Manager e protocolo UOL | repositório privado `korvetlia-suite-license-manager` | Korvetlia |
| Templates, kits, formulários, POPs, checklists e conteúdo editorial | `apps/.../templates`, `kits` (quando disponível) | Korvetlia (conteúdo original; revisar contribuições de terceiros) |

> **Pendência:** a titularidade formal (nome/razão social/CNPJ do titular) e a existência de contratos de cessão/desenvolvimento com terceiros e colaboradores devem ser confirmadas antes de qualquer registro ou contratação. Ver `../governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`.

## 3. Base legal

- **Lei nº 9.609/1998 (Lei do Software):** proteção do programa de computador como obra literária pelo prazo legal; independe de registro; direitos patrimoniais do empregador/contratante salvo estipulação em contrário (art. 4º); licenciamento mediante contrato (art. 9º); direitos do usuário (art. 6º).
- **Lei nº 9.610/1998 (Direitos Autorais):** textos, manuais, imagens, layout, documentação e demais obras.
- **Lei nº 9.279/1996 (Propriedade Industrial):** sinais distintivos e marca, quando registrada ou protegida nos termos da lei.
- **Código Civil:** contratos, responsabilidade e segredos comerciais.
- **LGPD:** dados pessoais tratados conforme documentos próprios.

O registro de programa de computador no INPI é **facultativo** e **não foi realizado** até a presente data; nenhuma afirmação de registro é feita.

## 4. Regras internas de governança

1. **Avisos de titularidade:** todo arquivo distribuído deve manter o aviso `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.` e os avisos de terceiros quando aplicáveis.
2. **Contribuições:** empregados, estagiários, prestadores e colaboradores devem ter contrato com cláusula de cessão de direitos patrimoniais e confidencialidade compatível com a Lei nº 9.609/1998 e a Lei nº 9.610/1998. `[PREENCHER — CONFIRMAR CONTRATOS EXISTENTES]`
3. **Terceiros/open source:** toda nova dependência deve ser avaliada quanto à licença antes de inclusão; é vedado incorporar código GPL/AGPL incompatível com software proprietário. Componentes permitidos (MIT/Apache/BSD e equivalentes) mantêm seus avisos e constam do SBOM (`../engenharia/SBOM-E-DEPENDENCIAS.md`).
4. **Segredos:** chaves privadas, senhas e tokens não são ativos publicáveis nem integram documentação/repositórios públicos (ver `../seguranca/POLITICA-DE-CHAVES-E-CERTIFICADOS.md`).
5. **Publicação de repositórios:** repositórios públicos (`korvetlia-suite`, `korvetlia-suite-website`) não tornam o Software open source; o License Manager é privado. Antes de publicar qualquer conteúdo, executar auditoria de segredos e de dados pessoais.
6. **Terceirização:** desenvolvimento por terceiros deve prever cessão de direitos, confidencialidade e proibição de reutilização em concorrentes.

## 5. Licenciamento de terceiros e redistribuição

- O Korvetlia Suite não é open source; a presença de componentes MIT/Apache/BSD não relicencia o conjunto.
- É vedado remover avisos de licenças de terceiros.
- A lista consolidada e o SBOM estão em `../engenharia/SBOM-E-DEPENDENCIAS.md`; o License Manager mantém seu próprio `THIRD_PARTY_NOTICES.md` no repositório privado.

## 6. Marca e identidade visual

- Uso permitido ao LICENCIADO: referência factual ao produto ("usamos Korvetlia Suite") e uso interno de material entregue.
- Uso vedado sem autorização escrita: logotipos em produtos/serviços de terceiros, materiais promocionais, nomes de domínio, perfis sociais, indicação de parceria/endosso.
- **Não usar®** nem símbolo de marca registrada até confirmação de registro no INPI.
- Alterações de cores/tipografia/logotipo não são permitidas (ver identidade visual).

## 7. Violações e resposta

Suspeitas de cópia, redistribuição, pirataria ou uso indevido devem ser comunicadas a jonathandebritolabs@gmail.com com evidências mínimas. A Korvetlia poderá adotar notificações extrajudiciais, remoção de conteúdo e medidas judiciais cabíveis (Lei nº 9.609/1998; Lei nº 9.610/1998; Lei nº 9.279/1996).

## 8. Revisão

Esta política deve ser revisada a cada nova versão relevante, nova dependência, novo colaborador/fornecedor e antes de registro de marca/software.

*Minuta sujeita a revisão jurídica profissional. Não afirma registro de marca ou de software.*
