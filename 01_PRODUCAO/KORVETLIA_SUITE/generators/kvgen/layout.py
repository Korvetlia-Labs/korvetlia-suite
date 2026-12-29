"""Layout de colunas, resolução de tokens e referências absolutas."""
from __future__ import annotations

import re

from openpyxl.utils import get_column_letter

from .model import SheetDef, Column

_TOKEN_RE = re.compile(r"\{([^{}]+)\}")


def _render(template: str, tokens: dict[str, str]) -> str:
    def repl(m):
        key = m.group(1)
        if key not in tokens:
            raise KeyError(f"token desconhecido: {key}")
        return tokens[key]
    return _TOKEN_RE.sub(repl, template)


class Layout:
    def __init__(self, sheets: list[SheetDef]):
        self.sheets: dict[str, SheetDef] = {s.name: s for s in sheets}
        self.order: list[str] = [s.name for s in sheets]
        self._tokens: dict[str, dict[str, str]] = {}
        self._col: dict[tuple[str, str], str] = {}
        self._first: dict[str, int] = {}
        self._last: dict[str, int] = {}
        self._build()

    def _build(self) -> None:
        cross: dict[str, str] = {}
        for sh in self.sheets.values():
            first = sh.first_data_row
            last = sh.last_row if sh.capacity else first
            self._first[sh.name] = first
            self._last[sh.name] = last
            for i, c in enumerate(sh.columns, start=1):
                L = get_column_letter(i)
                self._col[(sh.name, c.key)] = L
                cross[f"rng:{sh.name}.{c.key}"] = f"'{sh.name}'!${L}${first}:${L}${last}"
                cross[f"cell:{sh.name}.{c.key}"] = f"'{sh.name}'!${L}__ROW__"
        self._cross = cross
        for sh in self.sheets.values():
            t = dict(cross)
            for i, c in enumerate(sh.columns, start=1):
                L = get_column_letter(i)
                t[f"c:{c.key}"] = f"${L}"
                t[f"rng:{c.key}"] = f"${L}${sh.first_data_row}:${L}${self._last[sh.name]}"
                t[f"abs:{c.key}"] = f"${L}${sh.first_data_row}"
            self._tokens[sh.name] = t
        # tokens genéricos para planilhas customizadas (colunas literais A..Z)
        self._generic = dict(cross)
        for i in range(1, 27):
            L = get_column_letter(i)
            self._generic[f"c:{L}"] = f"${L}"

    def _tokens_for_sheet(self, sheet: str) -> dict[str, str]:
        return self._tokens.get(sheet, self._generic)

    # -- letras e referências -------------------------------------------------
    def letter(self, sheet: str, key: str) -> str:
        return self._col[(sheet, key)]

    def col(self, sheet: str, key: str) -> str:
        """Letra da coluna sem cifrão (para cabeçalhos/validações)."""
        return self._col[(sheet, key)]

    def last_row(self, sheet: str) -> int:
        return self._last[sheet]

    def first_row(self, sheet: str) -> int:
        return self._first[sheet]

    def range_a1(self, sheet: str, key: str) -> str:
        L = self._col[(sheet, key)]
        return f"'{sheet}'!${L}${self._first[sheet]}:${L}${self._last[sheet]}"

    def range_local(self, sheet: str, key: str) -> str:
        L = self._col[(sheet, key)]
        return f"${L}${self._first[sheet]}:${L}${self._last[sheet]}"

    def cell(self, sheet: str, key: str, row: int, abs_row: bool = False) -> str:
        L = self._col[(sheet, key)]
        rr = f"${row}" if abs_row else str(row)
        return f"'{sheet}'!${L}{rr}"

    def local_cell(self, key: str, row: int, abs_row: bool = False) -> str:
        """Referência local dentro da planilha atual (precisa do nome da planilha)."""
        raise NotImplementedError

    def local(self, sheet: str, key: str, row: int, abs_row: bool = False) -> str:
        L = self._col[(sheet, key)]
        rr = f"${row}" if abs_row else str(row)
        return f"${L}{rr}"

    def tokens_for(self, sheet: str) -> dict[str, str]:
        return self._tokens[sheet]

    def fmt(self, sheet: str, template: str, row: int = 5) -> str:
        if template is None:
            return template
        if not isinstance(template, str):
            return template
        if not template.startswith("="):
            # textos/valores fixos não passam por resolução de tokens
            return template
        tok = dict(self._tokens_for_sheet(sheet))
        tok["r"] = str(row)
        idx = row - 5
        tok["slot12"] = str(idx // 12 + 1)
        tok["parcela12"] = str(idx % 12 + 1)
        out = _render(template, tok)
        return out.replace("__ROW__", str(row))

    def resolve_cf(self, sheet: str, formula: str) -> str:
        tok = dict(self._tokens_for_sheet(sheet))
        tok["r"] = "5"
        out = _render(formula, tok)
        return out.replace("__ROW__", "5")

    def q(self, sheet: str) -> str:
        return f"'{sheet}'"
