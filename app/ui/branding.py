"""Caminhos da identidade visual oficial (nunca redesenhar os logos).

Os arquivos originais ficam em ``assets/brand/original`` e os derivados
técnicos (apenas redimensionamentos) em ``assets/icons/generated``.
Funciona tanto no checkout quanto no binário congelado (PyInstaller).
"""

import sys
from pathlib import Path


def _raiz() -> Path:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    # app/ui/branding.py -> app/ui -> app -> raiz do projeto
    return Path(__file__).resolve().parents[2]


def asset(*parts: str) -> Path:
    return _raiz().joinpath("assets", *parts)


SIMBOLO = asset("icons", "generated", "korvetlia-symbol-128.png")
SIMBOLO_GRANDE = asset("icons", "generated", "korvetlia-symbol-256.png")
LOGO = asset("icons", "generated", "korvetlia-logo-480.png")
LOGO_ORIGINAL = asset("brand", "original", "logo-com-tipografia.png")
SIMBOLO_ORIGINAL = asset("brand", "original", "logo-sem-tipografia.png")
