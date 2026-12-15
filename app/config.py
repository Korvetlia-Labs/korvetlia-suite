"""Configuracao do aplicativo (tema, idioma) persistida no banco (EMPRESA_CONFIG)."""

DEFAULTS = {
    "theme": "auto",      # light | dark | auto
    "locale": "pt-BR",    # BCP-47
    "high_contrast": False,
    "advanced_mode": False,
}


def load_config(db) -> dict:
    cfg = dict(DEFAULTS)
    rows = db.list("EMPRESA_CONFIG", limit=1)
    if rows:
        row = rows[0]
        cfg["advanced_mode"] = bool(row.get("modo_avancado"))
        if row.get("idioma_padrao"):
            cfg["locale"] = row["idioma_padrao"]
    return cfg
