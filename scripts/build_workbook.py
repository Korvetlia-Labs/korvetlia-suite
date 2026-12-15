"""Constroi a planilha universal XLSX + ODS (via LibreOffice headless).

  python scripts/build_workbook.py [--no-ods] [--from-db caminho.db]

Sem --from-db, usa o dataset ficticio DEMO. Com o banco, exporta os dados reais.
O ODS eh o formato nativo principal; o XLSX eh interoperabilidade.
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

XLSX = ROOT / "workbook" / "xlsx" / "korvetlia-suite.xlsx"
ODS_DIR = ROOT / "workbook" / "ods"
LOGO_CP = ROOT / "assets" / "brand" / "original" / "CP_logo-sem-tipografia.png"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-db", default="", help="SQLite de origem (exporta dados reais).")
    ap.add_argument("--no-ods", action="store_true")
    args = ap.parse_args()

    from app.infrastructure.workbook import build_workbook

    provider = None
    if args.from_db:
        from app.infrastructure.database import Database
        db = Database(args.from_db)

        def provider(entity, _db=db):
            return _db.list(entity, include_archived=True, limit=1000000)
    build_workbook(XLSX, rows_provider=provider,
                   logo_path=str(LOGO_CP) if LOGO_CP.exists() else None)
    print(f"XLSX: {XLSX} ({XLSX.stat().st_size} bytes)")

    if not args.no_ods:
        ODS_DIR.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(
            ["libreoffice", "--headless", "--norestore", "--convert-to", "ods",
             "--outdir", str(ODS_DIR), str(XLSX)],
            capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            print("ODS: FALHOU\n", r.stdout[-2000:], r.stderr[-2000:], file=sys.stderr)
            return 1
        ods = ODS_DIR / "korvetlia-suite.ods"
        print(f"ODS:  {ods} ({ods.stat().st_size} bytes)" if ods.exists() else "ODS ausente")
    return 0


if __name__ == "__main__":
    sys.exit(main())
