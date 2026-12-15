# Identidade Visual — Korvetlia Suite

- `original/`: logos oficiais **preservados byte a byte** (checksums conferidos
  contra os arquivos fornecidos pelo proprietário). Nunca redesenhar, alterar
  proporções ou substituir elementos.
  - `logo-com-tipografia.png` — README, documentação, telas "Sobre".
  - `logo-sem-tipografia.png` — símbolo isolado (ícones, sidebar, atalhos).
  - `CP_*` — variantes compactas fornecidas; usadas embedadas na planilha
    (arquivo leve) e em espaços reduzidos.
- `generated/`: apenas derivados técnicos (redimensionamentos) quando
  necessários, sem distorcer os originais. Ícones de atalho podem ser
  gerados a partir de `logo-sem-tipografia.png` no build de cada plataforma.

Paleta da marca: prata, metal, grafite, preto, branco e cinzas claros,
com cores funcionais discretas (sucesso/atenção/erro/info). Temas claro,
escuro e automático implementados em `app/ui/theme.py`.

Não aplicar a identidade Korvetlia a documentos que o cliente emite em
nome da própria empresa, salvo personalização explicitamente habilitada.
