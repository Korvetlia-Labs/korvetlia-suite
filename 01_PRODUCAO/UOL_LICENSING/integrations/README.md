# Integrações de planilha — visão geral

- `excel/` — `KORVETLIA_UOL.bas` (VBA) + README. Requer Microsoft Excel Desktop (Windows) e UOL Agent.
- `libreoffice/` — `KORVETLIA_UOL.bas` (LibreOffice Basic) + README. Requer LibreOffice Calc e UOL Agent.

Ambos:
- leem o status via `uol-agent status --product korvetlia-suite --format kv`;
- gravam o painel `LICENCA` (células C6:C16 / nomes `LIC_*`);
- não contêm chave privada, não acessam a rede e não substituem a verificação criptográfica do Agent;
- foram revisados por inspeção sintática, **não executados em runtime** neste ambiente;
- em aplicativos sem macros/Agent (OnlyOffice, WPS, mobile, visualizadores), o painel é apenas informativo (modo compatibilidade).

Consulte `04_DOCUMENTACAO/licenciamento/LICENCIAMENTO.md` e `LIMITES-DO-LICENCIAMENTO.md`.
