"""KORVETLIA SUITE — modelo lógico central (planilha como produto)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Callable


@dataclass
class Validation:
    type: str                       # list | decimal | whole | date | custom
    formula1: Optional[str] = None
    formula2: Optional[str] = None
    operator: Optional[str] = None
    allow_blank: bool = True
    prompt_title: Optional[str] = None
    prompt: Optional[str] = None
    error_title: Optional[str] = None
    error: Optional[str] = None


@dataclass
class CF:
    """Regra de formatação condicional.

    ``formula`` usa tokens do Layout e a linha 5 como referência relativa,
    por exemplo: ``AND({c:ID}5<>"",COUNTIF({rng:ID},{c:ID}5)>1)``.
    """
    formula: str
    fill: Optional[str] = None       # cor de preenchimento (hex) ou None
    font_color: Optional[str] = None
    bold: bool = False
    stop_if_true: bool = False


@dataclass
class Column:
    key: str
    header: str
    kind: str = "input"              # input | formula | result | info | config
    width: float = 16
    fmt: Optional[str] = None
    formula: Optional[str] = None    # template com tokens {r}, {c:CHAVE}, {rng:...}
    validation: Optional[Validation] = None
    required: bool = False
    desc: str = ""
    example: str = ""
    cf: list[CF] = field(default_factory=list)
    align: Optional[str] = None
    locked: Optional[bool] = None
    hidden: bool = False
    data_type: Optional[str] = None  # text | number | money | date | percent | bool
    relation: Optional[str] = None   # ex.: "CRM_CLIENTES.ID_CLIENTE"
    is_formula_doc: bool = False


@dataclass
class SheetDef:
    name: str
    title: str
    category: str
    desc: str
    columns: list[Column] = field(default_factory=list)
    capacity: int = 0
    kind: str = "table"              # table | config | custom | matrix
    fixed_rows: list[dict[str, Any]] = field(default_factory=list)
    freeze: str = "C5"
    tab_color: str = "7A8594"
    protected: bool = True
    auto_filter: bool = True
    zoom: int = 90
    builder: Optional[str] = None    # nome do builder customizado
    notes: str = ""
    show_in_index: bool = True
    first_data_row: int = 5

    @property
    def last_row(self) -> int:
        return self.first_data_row + self.capacity - 1 if self.capacity else self.first_data_row - 1


def col(key: str, header: str, **kw) -> Column:
    return Column(key=key, header=header, **kw)


# ---------------------------------------------------------------------------
# Fábricas de regras condicionais reutilizáveis (tokens resolvidos no build)
# ---------------------------------------------------------------------------
RED_FILL, RED_FONT = "FBE9E9", "8A1F1F"
YEL_FILL, YEL_FONT = "FBF3E0", "7A5A12"
GRN_FILL, GRN_FONT = "E7F3EC", "1F5B3A"
BLU_FILL, BLU_FONT = "EEF2F6", "2A2F39"


def cf_unique(key: str) -> CF:
    return CF(
        formula=f'AND({{c:{key}}}5<>"",COUNTIF({{rng:{key}}},{{c:{key}}}5)>1)',
        fill=RED_FILL, font_color=RED_FONT, stop_if_true=True,
    )


def cf_required(key: str, id_key: str = "ID") -> CF:
    return CF(
        formula=f'AND({{c:{id_key}}}5<>"",{{c:{key}}}5="")',
        fill=YEL_FILL, font_color=YEL_FONT,
    )


def cf_fk(key: str, target_sheet: str, target_key: str) -> CF:
    return CF(
        formula=(
            f'AND({{c:{key}}}5<>"",COUNTIF({{rng:{target_sheet}.{target_key}}},'
            f'{{c:{key}}}5)=0)'
        ),
        fill=RED_FILL, font_color=RED_FONT, stop_if_true=True,
    )


def cf_equals(key: str, values: list[str], fill: str, font_color: str, stop: bool = True) -> CF:
    cond = ",".join(f'{{c:{key}}}5="{v}"' for v in values)
    if len(values) == 1:
        cond = f'{{c:{key}}}5="{values[0]}"'
    else:
        cond = f"OR({cond})"
    return CF(formula=cond, fill=fill, font_color=font_color, stop_if_true=stop)


def cf_custom(key: str, condition: str, fill: str, font_color: str, stop: bool = True) -> CF:
    """condition usa {v} para o valor da célula da coluna key (linha relativa 5)."""
    return CF(
        formula=condition.replace("{v}", f"{{c:{key}}}5"),
        fill=fill, font_color=font_color, stop_if_true=stop,
    )
