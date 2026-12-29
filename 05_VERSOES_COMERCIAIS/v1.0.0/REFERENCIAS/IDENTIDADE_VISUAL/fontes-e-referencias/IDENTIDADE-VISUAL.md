# IDENTIDADE VISUAL OFICIAL — KORVETLIA SUITE

## Arquivos originais fornecidos

- `logo com tipografia.png` — 1254 × 1254 px, RGBA, logotipo metálico "K" + tipografia "Korvetlia Suite".
- `logo sem tipografia.png` — 1254 × 1254 px, RGBA, símbolo metálico "K".

Os arquivos foram fornecidos em `/home/divertidamente/Documentos/Korvetlia Suite/` e
preservados sem alteração em `00_REFERENCIAS/IDENTIDADE_VISUAL/` (repositório do produto)
e em `assets/branding/originais/` (License Manager e Website).

**Regras:** não redesenhar, não distorcer, não trocar cores, não recortar a tipografia,
não aplicar filtros. Redimensionamentos devem manter a proporção quadrada original.

## Paleta extraída dos arquivos originais (RGBA, pixels opacos)

A análise dos pixels opacos (α > 230) mostra uma identidade monocromática metálica:
preto/grafite, aço escovado com leve viés frio azul-acinzentado, prata e cromado/branco.
Cores representativas observadas: `#080808`, `#F8F8F8`, `#888898`, `#9898A8`,
`#686878`, `#B8B8C8`, `#787888`, `#A8A8B8`, `#C8C8D8`, `#D8D8E8`, `#484858`, `#585868`.

### Tokens oficiais da marca

| Token | Hex | Uso |
|---|---|---|
| `--kv-black` | `#050608` | fundo mais profundo, tela de abertura |
| `--kv-graphite-950` | `#0A0B0E` | fundo institucional principal |
| `--kv-graphite-900` | `#111318` | superfície/barra lateral |
| `--kv-graphite-850` | `#171A20` | superfície elevada |
| `--kv-graphite-800` | `#1E222A` | cards e cabeçalhos de tabela |
| `--kv-graphite-700` | `#2A2F39` | bordas fortes / hover |
| `--kv-steel-600` | `#3C434F` | divisórias e séries de gráfico |
| `--kv-steel-500` | `#56606E` | texto secundário em fundo claro / série |
| `--kv-steel-400` | `#7A8594` | texto auxiliar |
| `--kv-steel-300` | `#9AA4B2` | texto desabilitado / ícones |
| `--kv-silver-200` | `#C3CBD6` | prata de destaque discreto |
| `--kv-silver-100` | `#E2E7EE` | superfícies claras / fundos de cards no workbook |
| `--kv-chrome` | `#F7F9FC` | fundo claro principal / texto sobre escuro |
| `--kv-white` | `#FFFFFF` | texto de máximo contraste |
| `--kv-accent` | `#C8D0DA` | brilho metálico / linha de destaque |

### Cores semânticas (apenas para estados funcionais, uso discreto)

| Token | Hex | Significado |
|---|---|---|
| `--kv-success` | `#4E9F6E` | ativo, recebido, conforme |
| `--kv-success-bg` | `#12291D` | fundo escuro de sucesso (UI escura) |
| `--kv-warning` | `#C9A14A` | atenção, vencendo, estoque baixo |
| `--kv-warning-bg` | `#2B2414` | fundo escuro de atenção |
| `--kv-danger` | `#C95C5C` | vencido, revogado, erro |
| `--kv-danger-bg` | `#2C1618` | fundo escuro de erro |
| `--kv-info` | `#6B93B8` | informação, pendência neutra |
| `--kv-info-bg` | `#15222E` | fundo escuro de informação |

**Não usar verde, azul ou roxo como cor institucional.** Cores semânticas nunca dominam a tela.

## Tipografia

- UI e documentos: pilha de fontes locais (sem CDN): `"Segoe UI", "Inter", "Helvetica Neue", Arial, sans-serif`.
- Títulos e números executivos: mesma família, pesos 600/700, com `letter-spacing` moderado em rótulos maiúsculos.
- Workbook: `Calibri`/`Carlito` (métrica compatível no LibreOffice), com fallback do sistema.
- Não baixar fontes de terceiros sem licença compatível.

## Aplicação

### License Manager e Website
- Fundos grafite/preto, superfícies em cinza-escuro, bordas sutis `rgba(200,208,218,0.12)`.
- Texto principal `--kv-chrome`/branco; secundário `--kv-steel-300`/`--kv-silver-200`.
- Destaques em prata; no máximo um brilho metálico discreto (borda superior/linha).
- Logo com tipografia: tela de abertura, página inicial, cabeçalho quando houver espaço, Sobre.
- Símbolo sem tipografia: ícone, navegação compacta, favicon, avatar institucional.
- Contraste mínimo WCAG AA (4,5:1 para texto normal).

### Workbook (planilhas)
- Fundo claro `#F7F9FC`/branco para leitura e impressão; faixas de título em grafite.
- Cabeçalho institucional grafite `#111318` com texto cromado e linha prata.
- Cabeçalho de tabela `#2A2F39` com texto branco.
- Convenção funcional:
  - Entrada manual: branco `#FFFFFF`, borda fina aço `#C3CBD6`, texto grafite.
  - Fórmula automática: cinza-prata `#E2E7EE`, texto grafite, bloqueada.
  - Resultado/destaque: `#EEF2F6` com texto em negrito e borda esquerda prata.
  - Configuração: `#EDEFF2` com rótulo de seção.
  - Alerta/atenção: fundo `#FBF3E0`; erro/vencido: `#FBE9E9`; sucesso `#E7F3EC`.
  - Informação complementar: `#F4F6F9` com texto `#56606E`.
- Gráficos: séries em `#2A2F39`, `#56606E`, `#7A8594`, `#9AA4B2`, `#C3CBD6`; semânticas só quando o dado for semântico.

## Arquivos de tokens

Os tokens acima estão em `tokens.json` nesta pasta e devem ser copiados/adaptados para
cada repositório (`assets/branding/tokens.json`, `assets/css/tokens.css`, etc.).
