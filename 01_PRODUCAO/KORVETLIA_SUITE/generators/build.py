#!/usr/bin/env python3
"""Construtor oficial do KORVETLIA SUITE.

Uso:
    python3 build.py [--out ARQUIVO.xlsx] [--no-model]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "_vendor"))

from kvgen.build import build_workbook  # noqa: E402

if __name__ == "__main__":
    import argparse
    import json

    ROOT = HERE.parents[2]  # korvetlia-suite
    ap = argparse.ArgumentParser(description="Gera o workbook KORVETLIA SUITE")
    ap.add_argument("--out", default=str(ROOT / "02_BUILD" / "excel" / "KORVETLIA-SUITE.xlsx"))
    ap.add_argument("--no-model", action="store_true")
    args = ap.parse_args()
    result = build_workbook(args.out, write_model=not args.no_model)
    print(json.dumps(result, ensure_ascii=False))
