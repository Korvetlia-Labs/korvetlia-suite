"""Garante que os ativos da identidade visual oficial estao presentes.

Os logos nunca devem ser redesenhados: o app usa os arquivos oficiais
(originais preservados em assets/brand/original e derivados tecnicos em
assets/icons/generated).
"""

from app.ui import branding


def test_brand_assets_present():
    for path in (branding.SIMBOLO, branding.SIMBOLO_GRANDE, branding.LOGO,
                 branding.LOGO_ORIGINAL, branding.SIMBOLO_ORIGINAL):
        assert path.is_file(), f"ativo ausente: {path}"
        assert path.stat().st_size > 1000, f"ativo suspeito: {path}"


def test_brand_assets_inside_project():
    base = branding.asset()
    for path in (branding.SIMBOLO, branding.LOGO):
        assert base in path.parents
