#!/usr/bin/env python3
"""Pipeline oficial de build do KORVETLIA SUITE.

Gera:
  - 02_BUILD/excel/KORVETLIA-SUITE.xlsx (oficial, sem dados fictícios)
  - 02_BUILD/libreoffice/KORVETLIA-SUITE.ods (convertido e recalculado no LibreOffice)
  - 02_BUILD/excel/KORVETLIA-SUITE-DEMONSTRACAO.xlsx (dados sintéticos, recalculado)
  - 02_BUILD/libreoffice/KORVETLIA-SUITE-DEMONSTRACAO.ods
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = HERE.parent
REPO = SUITE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "_vendor"))

from kvgen.build import build_workbook  # noqa: E402
from seed_helper import seed_demo  # noqa: E402

BUILD = REPO / "02_BUILD"
EXCEL = BUILD / "excel"
LIBRE = BUILD / "libreoffice"


def soffice_convert(src: Path, fmt: str, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        raise RuntimeError("LibreOffice (soffice) não encontrado")
    tmp = outdir / ("__tmp_" + src.stem + "." + fmt)
    # converte para diretório temporário e move com nome final controlado
    with_tmp = outdir / "_conv"
    if with_tmp.exists():
        shutil.rmtree(with_tmp)
    with_tmp.mkdir()
    cmd = [exe, "--headless", "--convert-to", fmt, "--outdir", str(with_tmp), str(src)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    produced = with_tmp / (src.stem + "." + fmt)
    if not produced.exists():
        raise RuntimeError(f"Falha ao converter {src.name} para {fmt}: {r.stderr[-800:]}")
    target = outdir / (src.stem + "." + fmt)
    if target.exists():
        target.unlink()
    shutil.move(str(produced), str(target))
    shutil.rmtree(with_tmp, ignore_errors=True)
    return target


def main():
    t0 = time.time()
    EXCEL.mkdir(parents=True, exist_ok=True)
    LIBRE.mkdir(parents=True, exist_ok=True)
    official = EXCEL / "KORVETLIA-SUITE.xlsx"
    res = build_workbook(official)
    print("XLSX oficial:", json.dumps(res, ensure_ascii=False))

    # Demonstração com dados sintéticos (não é o produto oficial)
    demo_src = EXCEL / "KORVETLIA-SUITE-DEMONSTRACAO.xlsx"
    seed_demo(official, demo_src)
    print("Demo sintético gerado:", demo_src)

    # ODS oficial: conversão real pelo LibreOffice (recalcula e grava valores)
    ods = soffice_convert(official, "ods", LIBRE)
    print("ODS oficial:", ods)

    # ODS e XLSX recalculados da demonstração
    demo_ods = soffice_convert(demo_src, "ods", LIBRE)
    print("ODS demo:", demo_ods)
    # cópia recalculada do XLSX demo (com valores em cache) para visualização/testes
    conv_dir = BUILD / "_recalc"
    if conv_dir.exists():
        shutil.rmtree(conv_dir)
    conv_dir.mkdir(parents=True)
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    subprocess.run([exe, "--headless", "--convert-to", "xlsx", "--outdir", str(conv_dir), str(demo_src)], capture_output=True, timeout=1800)
    recalc = conv_dir / demo_src.name
    if recalc.exists():
        shutil.copy2(recalc, EXCEL / "KORVETLIA-SUITE-DEMONSTRACAO-RECALC.xlsx")
        print("Demo recalculado:", EXCEL / "KORVETLIA-SUITE-DEMONSTRACAO-RECALC.xlsx")
    shutil.rmtree(conv_dir, ignore_errors=True)
    print(f"Build concluído em {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
