"""Smoke da UI Kivy em modo headless (SDL dummy). Pula se o ambiente nao suportar."""

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("KIVY_NO_ARGS", "1")

try:
    from app.bootstrap import open_application
    from app.ui.app_shell import MODULES, KorvetliaApp
    HAVE_KIVY = True
except Exception:  # pragma: no cover - ambiente sem Kivy/display
    HAVE_KIVY = False


@pytest.mark.skipif(not HAVE_KIVY, reason="Kivy indisponivel neste ambiente")
def test_ui_builds_and_adapts_widths(tmp_path):
    db, svc = open_application(tmp_path / "ui.db")
    app = KorvetliaApp(svc)
    root = app.build()
    assert root is not None
    assert len(MODULES) >= 39
    for w in (320, 360, 390, 430, 800, 1024, 1366, 1920):
        app._apply_width(w)  # nao deve lancar em nenhuma largura alvo
    assert app.root_box.orientation == "horizontal"  # 1920 por ultimo
    app._apply_width(360)
    assert app.root_box.orientation == "vertical"
    db.insert("CLIENTES", {"nome": "Busca UI", "tipo_pessoa": "FISICA"})
    app.global_search.text = "Busca UI"
    app._run_global_search()
    assert "Busca UI" in app.search_results.text
    app.show_module("CLIENTES")
    app.show_module("__reports__")
    app.show_module("__io__")
    app.show_module(None)
    assert hasattr(app, "chart_widget")
    db.close()
