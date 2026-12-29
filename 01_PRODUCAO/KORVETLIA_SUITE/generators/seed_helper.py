"""Adaptador do seed_dataset.py para uso pelo pipeline de build (dados sintéticos)."""
from __future__ import annotations

import sys
import importlib.util
from pathlib import Path
from datetime import date
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]  # korvetlia-suite
SEED_PATH = REPO / "03_TESTES" / "formulas" / "seed_dataset.py"


def seed_demo(src: Path, dst: Path) -> None:
    spec = importlib.util.spec_from_file_location("kv_seed_dataset", SEED_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.seed_dataset(src, dst, date(2026, 6, 15))
