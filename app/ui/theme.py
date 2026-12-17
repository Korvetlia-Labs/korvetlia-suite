"""Temas claro/escuro/automatico (secao 3): prata, metal, grafite, preto, branco."""

# Cores RGBA 0-1 para o Kivy.
LIGHT = {
    "background": (0.96, 0.96, 0.97, 1),
    "surface": (1.0, 1.0, 1.0, 1),
    "sidebar": (0.15, 0.15, 0.17, 1),
    "text": (0.10, 0.10, 0.11, 1),
    "text_muted": (0.40, 0.42, 0.45, 1),
    "accent": (0.55, 0.58, 0.62, 1),
    "button": (0.89, 0.90, 0.92, 1),
    "button_text": (0.10, 0.10, 0.11, 1),
    "input": (1.0, 1.0, 1.0, 1),
    "input_text": (0.10, 0.10, 0.11, 1),
    "success": (0.20, 0.55, 0.30, 1),
    "warning": (0.80, 0.60, 0.10, 1),
    "error": (0.75, 0.20, 0.20, 1),
    "info": (0.25, 0.45, 0.75, 1),
}

DARK = {
    "background": (0.07, 0.07, 0.08, 1),
    "surface": (0.13, 0.13, 0.15, 1),
    "sidebar": (0.05, 0.05, 0.06, 1),
    "text": (0.92, 0.92, 0.94, 1),
    "text_muted": (0.65, 0.67, 0.70, 1),
    "accent": (0.70, 0.73, 0.78, 1),
    "button": (0.25, 0.26, 0.28, 1),
    "button_text": (0.92, 0.92, 0.94, 1),
    "input": (0.17, 0.17, 0.19, 1),
    "input_text": (0.92, 0.92, 0.94, 1),
    "success": (0.35, 0.75, 0.45, 1),
    "warning": (0.90, 0.70, 0.25, 1),
    "error": (0.90, 0.40, 0.40, 1),
    "info": (0.45, 0.65, 0.95, 1),
}


def resolve_theme(mode: str, system_is_dark: bool = False) -> dict:
    if mode == "dark" or (mode == "auto" and system_is_dark):
        return DARK
    return LIGHT
