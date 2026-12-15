"""Internacionalizacao (secao 16): BCP-47, packs pt-BR/en-US/es-419.

Arquitetura preparada para Language/Locale/Country Packs adicionais e RTL:
identificadores tecnicos estaveis; rotulos traduziveis somente aqui.
"""

import json
from functools import lru_cache
from pathlib import Path

I18N_DIR = Path(__file__).resolve().parent.parent / "i18n"
SUPPORTED = ("pt-BR", "en-US", "es-419")


@lru_cache(maxsize=None)
def _pack(locale: str) -> dict:
    path = I18N_DIR / f"{locale}.json"
    if not path.exists():
        path = I18N_DIR / "pt-BR.json"
    return json.loads(path.read_text(encoding="utf-8"))


def translate(key: str, locale: str = "pt-BR") -> str:
    pack = _pack(locale)
    if key in pack:
        return pack[key]
    fallback = _pack("pt-BR")
    return fallback.get(key, key)


def normalize_locale(locale: str) -> str:
    if (locale or "") in SUPPORTED:
        return locale
    lang = (locale or "pt-BR").split("-")[0].lower()
    return {"pt": "pt-BR", "en": "en-US", "es": "es-419"}.get(lang, "pt-BR")
