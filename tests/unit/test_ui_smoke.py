"""Smoke da UI Kivy em subprocesso isolado (headless, SDL dummy).

O Kivy eh importado SOMENTE no subprocesso. Falha de ambiente (Kivy
ausente) eh pulada; qualquer outra falha da UI eh FALHA do teste, para
nao mascarar regressoes (o teste antigo pulava em qualquer erro).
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
    assert len(app.nav_buttons) == len(MODULES)

    # Layout responsivo: largo e estreito, ida e volta.
    for w in (320, 360, 390, 430, 800, 1024, 1366, 1920):
        app._apply_width(w)
    assert app.root_box.orientation == "horizontal"
    app._apply_width(360)
    assert app.root_box.orientation == "vertical"
    app._apply_width(1280)
    assert app.root_box.orientation == "horizontal"

    # Todos os modulos devem construir sua tela sem excecao e com widgets.
    for key, entity in MODULES:
        app.show_module(entity)
        assert app.body.children, f"tela vazia: {key} ({entity})"

    # Busca global.
    db.insert("CLIENTES", {"nome": "Busca UI", "tipo_pessoa": "FISICA"})
    app.global_search.text = "Busca UI"
    app._run_global_search()
    assert "Busca UI" in app.search_results.text

    # Dashboard tem grafico; corpo esta dentro da area rolavel.
    app.show_module(None)
    assert hasattr(app, "chart_widget")
    assert app.body_scroll.children

    db.close()
    print("UI_SMOKE_OK")
    """
)


def test_ui_smoke_headless_subprocess():
    proc = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        capture_output=True, text=True, timeout=180,
        env={**__import__("os").environ, "SDL_VIDEODRIVER": "dummy",
             "KIVY_NO_ARGS": "1", "PYTHONPATH": "."},
    )
    stderr = proc.stderr or ""
    if proc.returncode != 0 and "No module named 'kivy'" in stderr:
        pytest.skip("Kivy nao instalado neste ambiente")
    assert proc.returncode == 0, f"UI falhou (rc={proc.returncode}):\n{stderr[-3000:]}"
    assert "UI_SMOKE_OK" in proc.stdout
