"""Shim de entrada para empacotamento (PyInstaller/Android/iOS).

Localiza o pacote `app` subindo ate 4 niveis a partir deste arquivo
(cobre repo, staging do buildozer/kivy-ios e bundle do PyInstaller)
e delega para `app.main:main`. Nenhuma regra de negocio aqui.
"""

import os
import sys


def _find_root() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        if os.path.isdir(os.path.join(here, "app")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    return os.getcwd()


def main() -> int:
    root = _find_root()
    if root not in sys.path:
        sys.path.insert(0, root)
    os.environ.setdefault("KIVY_NO_ARGS", "1")
    from app.main import main as app_main

    return app_main([] if len(sys.argv) < 2 else None)


if __name__ == "__main__":
    sys.exit(main())
