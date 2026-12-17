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
    os.environ["KIVY_NO_ARGS"] = "1"
    # mock GL: o smoke constroi widgets, nao renderiza; evita o messagebox
    # modal de "OpenGL 1.1" em runners sem aceleracao (Windows).
    os.environ["KIVY_GL_BACKEND"] = "mock"
    import tempfile
    from pathlib import Path
    from app.bootstrap import open_application
    from app.ui.app_shell import MODULES, KorvetliaApp

    tmp = Path(tempfile.mkdtemp()) / "ui.db"
    # enforce_license=False: o objetivo aqui eh varrer todas as telas.
    db, svc = open_application(tmp, enforce_license=False)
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
        print("TELA", key, flush=True)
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

    # --- cenario sem licenca: somente ativacao abre; ativar libera ---
    import base64, uuid
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from app.infrastructure import licensing as L
    from app.infrastructure.license_gate import LicenseGate
    from app.infrastructure.secure_storage import MemorySecureStorage

    storage = MemorySecureStorage()
    ident = L.get_or_create_installation_identity(storage)
    priv = Ed25519PrivateKey.generate()
    pub = base64.b64encode(priv.public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw)).decode()
    kid = "test-" + uuid.uuid4().hex[:8]
    L.register_trusted_key({
        "key_id": kid, "purpose": "test", "environment": "test",
        "status": "active", "public_key_b64": pub,
        "not_before": "2026-01-01", "not_after": ""})
    lic = L.issue_license_v2(
        licensee_reference="Teste UI", edition="pro", features=["crm"],
        device_public_key=ident["public_key_b64"], key_id=kid,
        license_type="perpetual", private_key=priv)

    gate = LicenseGate(tmp.parent / "gated", storage=storage)
    db2, svc2 = open_application(tmp.parent / "gated" / "ui.db", gate=gate)
    app2 = KorvetliaApp(svc2)
    app2.build()
    app2.show_module("CLIENTES")
    assert "Ativa" in app2.crumb.text, app2.crumb.text
    assert not gate.is_active()
    gate.activate(lic)
    app2._refresh_license_ui()
    app2.show_module("CLIENTES")
    assert "Ativa" not in app2.crumb.text, app2.crumb.text
    assert app2.body.children
    db2.close()
    print("UI_SMOKE_OK")
    """
)


def test_ui_smoke_headless_subprocess():
    try:
        proc = subprocess.run(
            [sys.executable, "-c", SCRIPT],
            capture_output=True, text=True, timeout=600,
            env={**__import__("os").environ, "KIVY_NO_ARGS": "1",
                 "KIVY_GL_BACKEND": "mock", "PYTHONPATH": "."},
        )
    except subprocess.TimeoutExpired as exc:
        parcial = (exc.stderr or b"")[-1500:] if isinstance(exc.stderr, bytes) else (exc.stderr or "")[-1500:]
        saida = (exc.stdout or b"")[-1500:] if isinstance(exc.stdout, bytes) else (exc.stdout or "")[-1500:]
        pytest.fail(f"UI smoke excedeu 600s. Ultima saida:\n{saida}\n{parcial}")
    stderr = proc.stderr or ""
    if proc.returncode != 0 and "No module named 'kivy'" in stderr:
        pytest.skip("Kivy nao instalado neste ambiente")
    # Runners de CI para macOS e Windows sao headless/sessao 0 e nao criam
    # contexto OpenGL para a janela Kivy (limite do ambiente, nao da UI).
    # A UI segue validada por --check no binario e no runner Linux com xvfb.
    if proc.returncode != 0 and sys.platform in ("darwin", "win32") and (
            "Failed creating OpenGL pixel format" in stderr
            or "OpenGL support is either not configured" in stderr
            or "Minimum required OpenGL version" in stderr):
        pytest.skip("runner headless sem contexto OpenGL para a janela Kivy")
    assert proc.returncode == 0, f"UI falhou (rc={proc.returncode}):\n{stderr[-3000:]}"
    assert "UI_SMOKE_OK" in proc.stdout
