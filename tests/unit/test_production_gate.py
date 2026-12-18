"""Portão objetivo de produção e ferramenta de transição de versão."""


from scripts.release import production_gate as gate
from scripts.release import set_version


def _fake_keys(production=False):
    keys = [{
        "key_id": "dev-x", "purpose": "developer", "environment": "development",
        "status": "active", "public_key_b64": "AAAA",
    }]
    if production:
        keys.append({
            "key_id": "prod-x", "purpose": "production", "environment": "production",
            "status": "active", "public_key_b64": "BBBB",
        })
    return keys


def test_gate_blocks_without_production_key():
    r = gate.check_licensing_production_key(_fake_keys(production=False))
    assert r["status"] == gate.STATUS_BLOCKED
    r2 = gate.check_licensing_production_key(_fake_keys(production=True))
    assert r2["status"] == gate.STATUS_APPROVED


def test_gate_version_requires_target(tmp_path):
    (tmp_path / "pyproject.toml").write_text('version = "0.2.0"\n', encoding="utf-8")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "__init__.py").write_text('__version__ = "0.2.0"\n', encoding="utf-8")
    r = gate.check_version(tmp_path, target="1.0.0")
    assert r["status"] == gate.STATUS_BLOCKED
    (tmp_path / "pyproject.toml").write_text('version = "1.0.0"\n', encoding="utf-8")
    (tmp_path / "app" / "__init__.py").write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    assert gate.check_version(tmp_path, target="1.0.0")["status"] == gate.STATUS_APPROVED


def test_gate_legal_and_commercial_need_human_approval(tmp_path):
    r = gate.check_human_approval(tmp_path, "docs/legal/LEGAL_APPROVAL.md", "legal")
    assert r["status"] == gate.STATUS_HUMAN
    alvo = tmp_path / "docs" / "legal" / "LEGAL_APPROVAL.md"
    alvo.parent.mkdir(parents=True)
    alvo.write_text("Revisão concluída pela assessoria.\nStatus: APROVADO\n", encoding="utf-8")
    r2 = gate.check_human_approval(tmp_path, "docs/legal/LEGAL_APPROVAL.md", "legal")
    assert r2["status"] == gate.STATUS_APPROVED


def test_gate_signing_sem_secrets_permite_modalidade_sem_assinatura():
    checks = {c["id"]: c for c in gate.check_signing({})}
    assert set(checks) == {"signing_windows", "signing_macos",
                           "signing_ios", "signing_android", "signing_linux"}
    assert checks["signing_linux"]["status"] == "NÃO APLICÁVEL"
    # Windows/macOS/iOS: modalidade sem assinatura comercial é permitida.
    for cid in ("signing_windows", "signing_macos", "signing_ios"):
        assert checks[cid]["status"] == gate.STATUS_APPROVED
        assert "não assinado" in checks[cid]["evidence"]
    # Android: keystore de release própria é obrigatória.
    assert checks["signing_android"]["status"] == gate.STATUS_BLOCKED


def test_gate_signing_com_todos_os_secrets_aprova_todas():
    env = {
        "WINDOWS_PFX_BASE64": "x", "WINDOWS_PFX_PASSWORD": "x",
        "MACOS_CERT_P12_BASE64": "x", "MACOS_CERT_PASSWORD": "x",
        "MACOS_KEYCHAIN_PASSWORD": "x", "MACOS_IDENTITY": "x",
        "APPLE_ID": "x", "APPLE_APP_PASSWORD": "x", "APPLE_TEAM_ID": "x",
        "IOS_CERT_P12_BASE64": "x", "IOS_CERT_PASSWORD": "x",
        "IOS_KEYCHAIN_PASSWORD": "x", "IOS_TEAM_ID": "x",
        "IOS_PROVISIONING_PROFILE": "x",
        "ANDROID_KEYSTORE_BASE64": "x", "ANDROID_KEY_ALIAS": "x",
        "ANDROID_KEYSTORE_PASSWORD": "x", "ANDROID_KEY_PASSWORD": "x",
    }
    checks = {c["id"]: c for c in gate.check_signing(env)}
    obrigatorios = {k: v for k, v in checks.items() if k != "signing_linux"}
    assert all(c["status"] == gate.STATUS_APPROVED for c in obrigatorios.values())
    assert "notarizado" in checks["signing_macos"]["evidence"]


def test_gate_signing_macos_sem_notarizacao_ainda_aprova():
    env = {
        "MACOS_CERT_P12_BASE64": "x", "MACOS_CERT_PASSWORD": "x",
        "MACOS_KEYCHAIN_PASSWORD": "x", "MACOS_IDENTITY": "x",
    }
    checks = {c["id"]: c for c in gate.check_signing(env)}
    assert checks["signing_macos"]["status"] == gate.STATUS_APPROVED
    assert "sem notarização" in checks["signing_macos"]["evidence"]


def test_gate_signing_parcial_bloqueia():
    checks = {c["id"]: c for c in gate.check_signing(
        {"WINDOWS_PFX_BASE64": "x", "IOS_CERT_P12_BASE64": "x",
         "ANDROID_KEYSTORE_BASE64": "x"})}
    assert checks["signing_windows"]["status"] == gate.STATUS_BLOCKED
    assert checks["signing_ios"]["status"] == gate.STATUS_BLOCKED
    assert checks["signing_android"]["status"] == gate.STATUS_BLOCKED


def test_gate_rejects_private_key_committed(tmp_path):
    (tmp_path / "leak.txt").write_text(
        "-----BEGIN " + "PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n",
        encoding="utf-8")
    r = gate.check_no_private_key(tmp_path)
    assert r["status"] == gate.STATUS_FAILED
    (tmp_path / "leak.txt").unlink()
    assert gate.check_no_private_key(tmp_path)["status"] == gate.STATUS_APPROVED


def test_gate_markdown_lists_all_checks_and_overall_blocked():
    resultados = [
        {"id": "licensing_production_key", "title": "Chave de produção",
         "status": gate.STATUS_BLOCKED, "evidence": "ausente"},
        {"id": "tests", "title": "Testes", "status": gate.STATUS_APPROVED,
         "evidence": "ok"},
    ]
    md = gate.render_markdown(resultados)
    assert "licensing_production_key" in md
    assert "BLOQUEADO" in md
    assert gate.overall_approved(resultados) is False
    resultados[0]["status"] = gate.STATUS_APPROVED
    assert gate.overall_approved(resultados) is True
    # NÃO APLICÁVEL não impede a aprovação global
    resultados.append({"id": "na", "title": "Linux", "status": gate.STATUS_NOT_APPLICABLE,
                       "evidence": "sem assinatura comercial"})
    assert gate.overall_approved(resultados) is True


def test_set_version_updates_all_files(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "packaging" / "android").mkdir(parents=True)
    (tmp_path / "docs" / "api").mkdir(parents=True)
    (tmp_path / "app" / "__init__.py").write_text('__version__ = "0.2.0"\n')
    (tmp_path / "pyproject.toml").write_text('version = "0.2.0"\n')
    (tmp_path / "packaging" / "android" / "buildozer.spec").write_text("version = 0.2.0\n")
    (tmp_path / "docs" / "api" / "openapi.json").write_text('{"info": {"version": "0.2.0"}}\n')

    versoes = set_version.read_versions(tmp_path)
    assert set(versoes.values()) == {"0.2.0"}
    set_version.set_version(tmp_path, "1.0.0")
    assert set(set_version.read_versions(tmp_path).values()) == {"1.0.0"}
    assert 'version = "1.0.0"' in (tmp_path / "pyproject.toml").read_text()
    assert "version = 1.0.0" in (tmp_path / "packaging/android/buildozer.spec").read_text()


def test_gate_ignores_approval_line_inside_code_block(tmp_path):
    alvo = tmp_path / "docs" / "legal" / "LEGAL_APPROVAL.md"
    alvo.parent.mkdir(parents=True)
    alvo.write_text(
        "Instruções:\n\n```\nStatus: APROVADO\n```\n\nStatus: PENDENTE\n",
        encoding="utf-8")
    r = gate.check_human_approval(tmp_path, "docs/legal/LEGAL_APPROVAL.md", "legal")
    assert r["status"] == gate.STATUS_HUMAN




def test_gate_itens_consultivos_nao_bloqueiam():
    resultados = [
        {"id": "tests", "title": "Testes", "status": gate.STATUS_APPROVED,
         "evidence": "ok", "blocking": True},
        {"id": "legal_approval", "title": "Jurídico",
         "status": gate.STATUS_HUMAN, "evidence": "aguardando revisão",
         "blocking": False},
    ]
    assert gate.overall_approved(resultados) is True
    md = gate.render_markdown(resultados)
    assert "consultivo" in md.lower()
    # Um item bloqueante pendente ainda reprova
    resultados.append({"id": "version", "title": "Versão",
                       "status": gate.STATUS_BLOCKED, "evidence": "0.2.0",
                       "blocking": True})
    assert gate.overall_approved(resultados) is False
