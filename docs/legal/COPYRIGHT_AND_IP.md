# Direitos autorais e propriedade intelectual — sumário para revisão jurídica

Documento de apoio. **Não é parecer jurídico.** Consolida o que o projeto já
declara e o que precisa de validação humana antes da comercialização.

## Titularidade dos materiais próprios

- **Código-fonte e binários** do Korvetlia Suite: propriedade da Korvetlia
  Labs (ver `LICENSE`, `NOTICE`, `EULA.md`).
- **Identidade visual** (logotipos com e sem tipografia e derivados em
  `assets/brand/` e `assets/icons/`): propriedade da Korvetlia Labs;
  derivados técnicos são apenas redimensionamentos dos originais.
- **Templates, kits, planilha universal (ODS/XLSX), manual e documentação**:
  materiais proprietários originais.
- O repositório é público **apenas para visualização**; não há concessão de
  licença open source. Uso depende de licença comercial ativada
  (`LICENSE-COMMERCIAL.md`).

## Componentes de terceiros

Obrigações e licenças estão em `THIRD_PARTY_NOTICES.md`:
- Kivy (MIT), openpyxl (MIT), cryptography (Apache-2.0/BSD-3-Clause),
  Python (PSF), SQLite (domínio público), pytest (MIT, dev).
- Bibliotecas nativas empacotadas nos binários: SDL2/SDL2_ttf/SDL2_image/
  SDL2_mixer (zlib), FreeType (FTL/GPL-2.0), libpng (libpng), GStreamer
  (LGPL-2.0-or-later; plugins com licenças próprias), zlib.
- **Obrigações LGPL do GStreamer**: manter vínculo dinâmico (DLLs/objetos
  separados, substituíveis — é o que o empacotamento faz), disponibilizar o
  código-fonte das versões usadas (gstreamer.freedesktop.org) e avisos de
  licença. Validar o cumprimento no pacote distribuído.

## Pontos que exigem revisão jurídica humana

1. Texto final da EULA (pontos listados em `docs/legal/EULA_REVIEW_CHECKLIST.md`),
   incluindo foro, lei aplicável, vigência, rescisão e limitação de
   responsabilidade à luz do CDC.
2. Política de privacidade/LGPD (base legal, direitos do titular, DPO,
   retenção, incidentes, transferência internacional pelo GitHub Pages).
3. Termos de venda, dados do fornecedor (razão social/CNPJ/endereço — não
   inventar), preço, meio de pagamento, reembolso/arrependimento (CDC art.
   49), garantia legal.
4. Registro/uso de marca "Korvetlia" e "Korvetlia Suite" (INPI) — se
   aplicável.
5. Avisos de copyright nos materiais distribuídos e nos binários.
6. Enquadramento do repositório público: assinatura/aviso de "todos os
   direitos reservados" (já em `LICENSE`/`NOTICE`), sem licença implícita.
7. Obrigações fiscais/tributárias do modelo de comercialização escolhido
   (não é requisito técnico do software; depende do proprietário).
8. Aprovação formal registrada em `docs/legal/LEGAL_APPROVAL.md`
   (`Status:` de aprovação) — exigida pelo portão de produção.

## O que o projeto já faz tecnicamente

- `LICENSE` e `NOTICE` com "todos os direitos reservados" e aviso de que o
  código público não concede licença de uso.
- `THIRD_PARTY_NOTICES.md` com dependências diretas, nativas e ferramentas.
- Nenhum segredo ou dado pessoal do proprietário no repositório.
- Sem telemetria/coleta de dados; dados do usuário ficam locais (SQLite).
