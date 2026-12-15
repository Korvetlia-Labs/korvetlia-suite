"""Ponto de entrada do aplicativo Korvetlia Suite.

Uso desktop:  python -m app.main [--db caminho.db]
Mobile: o mesmo codigo-fonte roda sob Kivy/buildozer (ver docs/developer/builds.md).
"""

import argparse
import os
import sys

os.environ.setdefault("KIVY_NO_ARGS", "1")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Korvetlia Suite")
    ap.add_argument("--db", default="", help="Caminho do banco SQLite (padrao: app-data).")
    ap.add_argument("--check", action="store_true",
                    help="Valida banco/servicos sem abrir a janela e sai.")
    args = ap.parse_args(argv)

    from app.bootstrap import open_application
    db, service = open_application(args.db or None)
    if args.check:
        ic = db.integrity_check()
        print(f"Korvetlia Suite OK | schema={ic['schema_version']} | "
              f"integridade={ic['integrity_check']} | entidades={len(ic['counts'])}")
        db.close()
        return 0

    from app.ui.app_shell import KorvetliaApp
    app = KorvetliaApp(service)
    try:
        app.run()
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
