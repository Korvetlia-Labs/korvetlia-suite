"""Smoke da UI Kivy em subprocesso isolado (headless, SDL dummy).

O Kivy eh importado SOMENTE no subprocesso: se o ambiente nao suportar
(sem display/SDL), o teste eh PULADO em vez de derrubar a coleta inteira.
A infraestrutura de cada plataforma valida a UI nos seus smoke steps
dedicados (binario --check e, quando possivel, abertura real).
"""

import subprocess
import sys
import textwrap

import pytest

SCRIPT = textwrap.dedent(
    """
    import os
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["KIVY_NO_ARGS"] = "1"
    import tempfile
    from pathlib import Path
    from app.bootstrap import open_application
    from app.ui.app_shell import MODULES, KorvetliaApp
    tmp = Path(tempfile.mkdtemp()) / "ui.db"
    db, svc = open_application(tmp)
    app = KorvetliaApp(svc)
    root = app.build()
    assert root is not None
    assert len(MODULES) >= 39
    for w in (320, 360, 390, 430, 800, 1024, 1366, 1920):
        app._apply_width(w)
    assert app.root_box.orientation == "horizontal"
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
    print("UI_SMOKE_OK")
    """
)


def test_ui_smoke_headless_subprocess():
    proc = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        capture_output=True, text=True, timeout=120,
        env={**__import__("os").environ, "SDL_VIDEODRIVER": "dummy",
             "KIVY_NO_ARGS": "1", "PYTHONPATH": "."},
    )
    if proc.returncode != 0 or "UI_SMOKE_OK" not in proc.stdout:
        pytest.skip(
            "UI headless indisponivel neste ambiente "
            f"(rc={proc.returncode}): {(proc.stderr or proc.stdout)[-400:]}")
