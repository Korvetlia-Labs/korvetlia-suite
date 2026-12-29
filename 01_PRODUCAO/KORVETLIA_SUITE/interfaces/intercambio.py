#!/usr/bin/env python3
"""KORVETLIA SUITE — CLI de importação, exportação, backup e restauração.

Sem dependências externas além do openpyxl vendorizado. Funciona offline.
Uso: python3 intercambio.py <comando> --help
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = HERE.parent
REPO = SUITE.parents[1]
sys.path.insert(0, str(SUITE / "generators" / "_vendor"))
sys.path.insert(0, str(SUITE / "generators"))
import openpyxl  # noqa: E402

from kvgen.validators import (cnpj_valido, cpf_valido, documento_valido, email_valido,  # noqa: E402
                              only_digits)
from kvgen.sheets_config import AUX_LISTS, CONFIG_PARAMS  # noqa: E402

SCHEMA_PATH = SUITE / "data_model" / "schema.json"
VERSION = "1.0.0"
MODELS_DIR = HERE / "modelos"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


@dataclass
class Model:
    name: str
    sheet: str
    columns: list[str]
    key: str
    docs: tuple[str, ...] = ()
    emails: tuple[str, ...] = ()
    fks: dict[str, tuple[str, str]] | None = None


MODELS: dict[str, Model] = {
    "clientes": Model("clientes", "CRM_CLIENTES",
                      ["ID_CLIENTE", "TIPO_PESSOA", "NOME", "NOME_FANTASIA", "DOCUMENTO", "INSCRICAO_ESTADUAL", "EMAIL", "TELEFONE",
                       "CONTATO", "LOGRADOURO", "NUMERO", "COMPLEMENTO", "BAIRRO", "CIDADE", "UF", "CEP", "SEGMENTO",
                       "CLASSIFICACAO", "ORIGEM", "RESPONSAVEL", "DATA_CADASTRO", "SITUACAO", "OBSERVACOES"],
                      "ID_CLIENTE", docs=("DOCUMENTO",), emails=("EMAIL",)),
    "fornecedores": Model("fornecedores", "COM_FORNECEDORES",
                          ["ID_FORNECEDOR", "RAZAO_SOCIAL", "NOME_FANTASIA", "CNPJ", "INSCRICAO_ESTADUAL", "EMAIL", "TELEFONE",
                           "CONTATO", "ENDERECO", "CIDADE", "UF", "CATEGORIA", "FORMA_PAGTO_PADRAO", "PRAZO_PAGTO_DIAS",
                           "AVALIACAO", "SITUACAO", "OBSERVACOES"],
                          "ID_FORNECEDOR", docs=("CNPJ",), emails=("EMAIL",)),
    "produtos": Model("produtos", "VEN_PRODUTOS",
                      ["CODIGO", "DESCRICAO", "TIPO_PRODUTO", "CATEGORIA", "UNIDADE", "CODIGO_BARRAS", "PRECO_CUSTO",
                       "PRECO_VENDA", "ESTOQUE_MINIMO", "ESTOQUE_MAXIMO", "ESTOQUE_SEGURANCA", "LOCALIZACAO",
                       "ID_FORNECEDOR", "SITUACAO", "OBSERVACOES"],
                      "CODIGO", fks={"ID_FORNECEDOR": ("COM_FORNECEDORES", "ID_FORNECEDOR")}),
    "servicos": Model("servicos", "VEN_SERVICOS",
                      ["CODIGO_SERVICO", "DESCRICAO", "CATEGORIA", "UNIDADE", "PRECO_BASE", "CUSTO_BASE",
                       "DURACAO_ESTIMADA_H", "SITUACAO", "OBSERVACOES"], "CODIGO_SERVICO"),
    "leads": Model("leads", "CRM_LEADS",
                   ["ID_LEAD", "DATA_ENTRADA", "NOME", "EMPRESA", "DOCUMENTO", "TELEFONE", "EMAIL", "ORIGEM", "CAMPANHA",
                    "SEGMENTO", "CIDADE", "UF", "RESPONSAVEL", "INTERESSE", "VALOR_POTENCIAL", "PRIORIDADE", "ESTAGIO",
                    "SITUACAO", "DATA_CONVERSAO", "ID_CLIENTE", "OBSERVACOES"],
                   "ID_LEAD", docs=("DOCUMENTO",), emails=("EMAIL",),
                   fks={"CAMPANHA": ("MKT_CAMPANHAS", "ID_CAMPANHA"), "ID_CLIENTE": ("CRM_CLIENTES", "ID_CLIENTE")}),
    "pedidos": Model("pedidos", "VEN_PEDIDOS",
                     ["ID_PEDIDO", "DATA", "ID_CLIENTE", "ID_ORCAMENTO", "ID_EMPRESA", "ID_FILIAL", "ID_CENTRO_CUSTO",
                      "VENDEDOR", "CAMPANHA", "CONDICAO_PAGAMENTO", "FORMA_PAGAMENTO", "PARCELAS", "PRIMEIRO_VENCIMENTO",
                      "STATUS", "DESCONTO_EXTRA", "COMISSAO_PERC", "OBSERVACOES"],
                     "ID_PEDIDO", fks={"ID_CLIENTE": ("CRM_CLIENTES", "ID_CLIENTE"),
                                       "ID_ORCAMENTO": ("VEN_ORCAMENTOS", "ID_ORCAMENTO"),
                                       "ID_EMPRESA": ("00_EMPRESAS", "ID_EMPRESA"), "ID_FILIAL": ("00_FILIAIS", "ID_FILIAL"),
                                       "ID_CENTRO_CUSTO": ("00_CENTROS_CUSTO", "ID_CENTRO_CUSTO"),
                                       "CAMPANHA": ("MKT_CAMPANHAS", "ID_CAMPANHA")}),
    "itens_pedido": Model("itens_pedido", "VEN_ITENS",
                          ["ID_ITEM", "ID_PEDIDO", "TIPO_ITEM", "CODIGO_ITEM", "QUANTIDADE", "PRECO_UNITARIO", "DESCONTO"],
                          "ID_ITEM", fks={"ID_PEDIDO": ("VEN_PEDIDOS", "ID_PEDIDO")}),
    "compras": Model("compras", "COM_COMPRAS",
                     ["ID_COMPRA", "DATA_PEDIDO", "ID_FORNECEDOR", "CODIGO_PRODUTO", "QUANTIDADE", "PRECO_UNITARIO",
                      "FRETE", "OUTRAS_DESPESAS", "ID_CATEGORIA", "ID_CENTRO_CUSTO", "ID_EMPRESA", "ID_FILIAL",
                      "CONDICAO_PAGAMENTO", "PARCELAS", "PRIMEIRO_VENCIMENTO", "DATA_PREVISTA", "DATA_RECEBIMENTO",
                      "STATUS", "OBSERVACOES"],
                     "ID_COMPRA", fks={"ID_FORNECEDOR": ("COM_FORNECEDORES", "ID_FORNECEDOR"),
                                       "CODIGO_PRODUTO": ("VEN_PRODUTOS", "CODIGO"),
                                       "ID_CATEGORIA": ("00_CATEGORIAS", "ID_CATEGORIA"),
                                       "ID_CENTRO_CUSTO": ("00_CENTROS_CUSTO", "ID_CENTRO_CUSTO"),
                                       "ID_EMPRESA": ("00_EMPRESAS", "ID_EMPRESA"), "ID_FILIAL": ("00_FILIAIS", "ID_FILIAL")}),
    "movimentos_estoque": Model("movimentos_estoque", "EST_MOVIMENTOS",
                                ["ID_MOVIMENTO", "DATA", "TIPO", "CODIGO_PRODUTO", "ID_DEPOSITO", "ID_DEPOSITO_DESTINO",
                                 "QUANTIDADE", "CUSTO_UNITARIO", "DOCUMENTO", "DESCRICAO", "RESPONSAVEL", "OBSERVACOES"],
                                "ID_MOVIMENTO", fks={"CODIGO_PRODUTO": ("VEN_PRODUTOS", "CODIGO"),
                                                     "ID_DEPOSITO": ("EST_DEPOSITOS", "ID_DEPOSITO"),
                                                     "ID_DEPOSITO_DESTINO": ("EST_DEPOSITOS", "ID_DEPOSITO")}),
    "receber_avulso": Model("receber_avulso", "FIN_RECEBER_AVULSO",
                            ["ID_TITULO", "DATA_EMISSAO", "ID_CLIENTE", "DESCRICAO", "ID_CATEGORIA", "ID_CENTRO_CUSTO",
                             "ID_CONTA", "DOCUMENTO", "VENCIMENTO", "VALOR_ORIGINAL", "DESCONTO", "JUROS", "MULTA",
                             "CANCELADO", "RECORRENTE", "PERIODICIDADE", "PROVISAO", "OBSERVACOES"],
                            "ID_TITULO", fks={"ID_CLIENTE": ("CRM_CLIENTES", "ID_CLIENTE"),
                                              "ID_CATEGORIA": ("00_CATEGORIAS", "ID_CATEGORIA"),
                                              "ID_CENTRO_CUSTO": ("00_CENTROS_CUSTO", "ID_CENTRO_CUSTO"),
                                              "ID_CONTA": ("00_CONTAS", "ID_CONTA")}),
    "pagar_avulso": Model("pagar_avulso", "FIN_PAGAR_AVULSO",
                          ["ID_TITULO", "DATA_EMISSAO", "ID_FORNECEDOR", "DESCRICAO", "ID_CATEGORIA", "ID_CENTRO_CUSTO",
                           "ID_CONTA", "DOCUMENTO", "VENCIMENTO", "VALOR_ORIGINAL", "DESCONTO", "JUROS", "MULTA",
                           "CANCELADO", "RECORRENTE", "PERIODICIDADE", "PROVISAO", "OBSERVACOES"],
                          "ID_TITULO", fks={"ID_FORNECEDOR": ("COM_FORNECEDORES", "ID_FORNECEDOR"),
                                            "ID_CATEGORIA": ("00_CATEGORIAS", "ID_CATEGORIA"),
                                            "ID_CENTRO_CUSTO": ("00_CENTROS_CUSTO", "ID_CENTRO_CUSTO"),
                                            "ID_CONTA": ("00_CONTAS", "ID_CONTA")}),
    "recebimentos": Model("recebimentos", "FIN_RECEBIMENTOS",
                          ["ID_RECEBIMENTO", "DATA", "ID_TITULO", "ID_CONTA", "FORMA_PAGAMENTO", "VALOR", "CONCILIADO", "OBSERVACAO"],
                          "ID_RECEBIMENTO", fks={"ID_CONTA": ("00_CONTAS", "ID_CONTA")}),
    "pagamentos": Model("pagamentos", "FIN_PAGAMENTOS",
                        ["ID_PAGAMENTO", "DATA", "ID_TITULO", "ID_CONTA", "FORMA_PAGAMENTO", "VALOR", "CONCILIADO", "OBSERVACAO"],
                        "ID_PAGAMENTO", fks={"ID_CONTA": ("00_CONTAS", "ID_CONTA")}),
    "documentos": Model("documentos", "DOC_DOCUMENTOS",
                        ["ID_DOCUMENTO", "CATEGORIA", "TITULO", "PARTE_RELACIONADA", "ID_CLIENTE", "ID_FORNECEDOR",
                         "NUMERO", "DATA_EMISSAO", "DATA_VALIDADE", "ARQUIVO_LOCAL", "RESPONSAVEL", "ARQUIVADO", "OBSERVACOES"],
                        "ID_DOCUMENTO", fks={"ID_CLIENTE": ("CRM_CLIENTES", "ID_CLIENTE"),
                                             "ID_FORNECEDOR": ("COM_FORNECEDORES", "ID_FORNECEDOR")}),
}


# ---------------------------------------------------------------------------
# Utilidades de parsing
# ---------------------------------------------------------------------------
def parse_number(value, percent: bool = False):
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        num = float(value)
    else:
        s = str(value).strip().replace("R$", "").replace(" ", "")
        if s == "":
            return None
        is_pct = s.endswith("%")
        if is_pct:
            s = s[:-1]
        if "," in s and "." in s:
            s = s.replace(".", "").replace(",", ".")
        elif "," in s:
            s = s.replace(",", ".")
        try:
            num = float(s)
        except ValueError:
            raise ValueError(f"número inválido: {value!r}")
        if is_pct:
            num = num / 100.0
    return num


def parse_date(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    s = str(value).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"data inválida (use DD/MM/AAAA): {value!r}")


def fmt_date_out(v):
    if isinstance(v, datetime):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, date):
        return v.strftime("%d/%m/%Y")
    return v


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def col_index(schema_sheet: dict) -> dict[str, int]:
    return {c["key"]: i + 1 for i, c in enumerate(schema_sheet["columns"])}


def allowed_values(schema: dict, col: dict) -> list[str] | None:
    val = col.get("validation")
    if not val or val.get("type") != "list":
        return None
    f = val.get("formula1") or ""
    if f.startswith('"'):
        return [x.strip() for x in f.strip('"').split(",")]
    m = re.search(r"\$([A-Z]+)\$", f)
    if m and "00_TABELAS" in f:
        letters = m.group(1)
        idx = 0
        for ch in letters:
            idx = idx * 26 + (ord(ch) - 64)
        idx -= 1
        if 0 <= idx < len(schema["aux_lists"]):
            return schema["aux_lists"][idx]["values"]
    return None


def read_sheet_keys(ws, col: int, first_row: int, last_row: int) -> set[str]:
    out = set()
    for r in range(first_row, last_row + 1):
        v = ws.cell(r, col).value
        if v is not None and str(v).strip() != "":
            out.add(str(v).strip())
    return out


def next_empty_row(ws, key_col: int, first_row: int, last_row: int) -> int | None:
    for r in range(first_row, last_row + 1):
        v = ws.cell(r, key_col).value
        if v is None or str(v).strip() == "":
            return r
    return None


# ---------------------------------------------------------------------------
# Importação
# ---------------------------------------------------------------------------
def validate_import(workbook_path: str | Path, model_name: str, csv_path: str | Path) -> tuple[list[dict], list[dict], list[str]]:
    """Retorna (registros_normalizados, erros, avisos). Não grava nada."""
    schema = load_schema()
    if model_name not in MODELS:
        raise SystemExit(f"Modelo desconhecido: {model_name}. Disponíveis: {', '.join(MODELS)}")
    model = MODELS[model_name]
    sheets = {s["name"]: s for s in schema["sheets"]}
    sh = sheets[model.sheet]
    cols = {c["key"]: c for c in sh["columns"]}
    col_idx = {c["key"]: i + 1 for i, c in enumerate(sh["columns"])}
    first, last = sh["first_data_row"], sh["last_row"]

    wb = openpyxl.load_workbook(workbook_path)
    ws = wb[model.sheet]
    errs: list[dict] = []
    warns: list[str] = []
    records: list[dict] = []

    # CSV
    try:
        with open(csv_path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                return [], [{"linha": 1, "campo": "-", "erro": "CSV vazio ou sem cabeçalho"}], []
            headers = [h.strip() for h in reader.fieldnames]
            unknown = [h for h in headers if h not in model.columns]
            if unknown:
                errs.append({"linha": 1, "campo": ",".join(unknown), "erro": "Coluna(s) não prevista(s) no modelo"})
            missing_cols = [c for c in model.columns if c not in headers and cols[c].get("required")]
            if missing_cols:
                errs.append({"linha": 1, "campo": ",".join(missing_cols), "erro": "Coluna(s) obrigatória(s) ausente(s) no CSV"})
            rows = list(reader)
    except UnicodeDecodeError:
        return [], [{"linha": 1, "campo": "-", "erro": "Arquivo não está em UTF-8"}], []
    if not rows:
        errs.append({"linha": 2, "campo": "-", "erro": "CSV sem linhas de dados"})

    # existentes
    key_col = col_idx[model.key]
    existing_keys = read_sheet_keys(ws, key_col, first, last)
    seen_keys = set()
    existing_docs = {}
    existing_emails = {}
    for field in model.docs:
        existing_docs[field] = read_sheet_keys(ws, col_idx[field], first, last)
    for field in model.emails:
        cidx = col_idx[field]
        existing_emails[field] = {str(ws.cell(r, cidx).value).strip().lower() for r in range(first, last + 1) if ws.cell(r, cidx).value not in (None, "")}
    # FKs existentes
    fk_sets = {}
    for field, (tsheet, tkey) in (model.fks or {}).items():
        tsh = sheets[tsheet]
        tws = wb[tsheet]
        tci = {c["key"]: i + 1 for i, c in enumerate(tsh["columns"])}
        fk_sets[field] = read_sheet_keys(tws, tci[tkey], tsh["first_data_row"], tsh["last_row"])

    seen_docs = {f: set() for f in model.docs}
    seen_emails = {f: set() for f in model.emails}
    seen_fk = {}  # para itens: pedidos do próprio CSV não são aceitos sem existir no arquivo

    for line_no, row in enumerate(rows, start=2):
        rec: dict = {}
        row_errors = []
        raw = {k: (row.get(k) if row.get(k) is not None else "") for k in model.columns}
        # valida campos do modelo
        for key in model.columns:
            col = cols[key]
            val = raw.get(key, "")
            if isinstance(val, str):
                val = val.strip()
            if val == "":
                rec[key] = None
                if col.get("required"):
                    row_errors.append((key, "campo obrigatório vazio"))
                continue
            dtype = col.get("data_type") or "text"
            try:
                if dtype in ("money", "number"):
                    num = parse_number(val)
                    rec[key] = num
                    if num is None:
                        raise ValueError("valor numérico vazio")
                    if dtype == "money" and num < 0 and key not in ("DESCONTO", "JUROS", "MULTA"):
                        row_errors.append((key, "valor monetário negativo não permitido"))
                elif dtype == "percent":
                    num = parse_number(val, percent=True)
                    rec[key] = num
                elif dtype == "date":
                    rec[key] = parse_date(val)
                else:
                    # documento: normalizar para dígitos
                    if key in model.docs:
                        digits = only_digits(str(val))
                        rec[key] = digits
                    else:
                        rec[key] = str(val)
            except ValueError as e:
                row_errors.append((key, str(e)))
                continue
            # listas
            vals = allowed_values(schema, col)
            if vals is not None and rec.get(key) not in (None, "") and str(rec[key]) not in vals:
                row_errors.append((key, f"valor {rec[key]!r} fora da lista permitida"))
            # documento
            if key in model.docs and rec.get(key):
                if not documento_valido(str(rec[key])):
                    row_errors.append((key, "CPF/CNPJ inválido (dígitos verificadores)"))
            if key in model.emails and rec.get(key) and not email_valido(str(rec[key])):
                row_errors.append((key, "e-mail inválido"))
            # obrigatórios que dependem do tipo
        # validações condicionais por modelo
        if model_name == "itens_pedido":
            tipo = rec.get("TIPO_ITEM")
            cod = rec.get("CODIGO_ITEM")
            if tipo == "Produto" and cod:
                prod_keys = read_sheet_keys(wb["VEN_PRODUTOS"], col_index(sheets["VEN_PRODUTOS"])["CODIGO"],
                                            sheets["VEN_PRODUTOS"]["first_data_row"], sheets["VEN_PRODUTOS"]["last_row"])
                if str(cod) not in prod_keys:
                    row_errors.append(("CODIGO_ITEM", "produto não cadastrado em VEN_PRODUTOS"))
            if tipo == "Serviço" and cod:
                srv_keys = read_sheet_keys(wb["VEN_SERVICOS"], col_index(sheets["VEN_SERVICOS"])["CODIGO_SERVICO"],
                                           sheets["VEN_SERVICOS"]["first_data_row"], sheets["VEN_SERVICOS"]["last_row"])
                if str(cod) not in srv_keys:
                    row_errors.append(("CODIGO_ITEM", "serviço não cadastrado em VEN_SERVICOS"))
        # FKs
        for field, (tsheet, tkey) in (model.fks or {}).items():
            v = rec.get(field)
            if v not in (None, ""):
                if str(v) not in fk_sets[field]:
                    row_errors.append((field, f"referência inexistente em {tsheet}.{tkey}: {v}"))

        # chave única
        keyv = rec.get(model.key)
        if keyv not in (None, ""):
            ks = str(keyv)
            if ks in existing_keys:
                row_errors.append((model.key, f"chave já existente no arquivo: {ks}"))
            if ks in seen_keys:
                row_errors.append((model.key, f"chave duplicada no CSV: {ks}"))
            seen_keys.add(ks)
        for field in model.docs:
            v = rec.get(field)
            if v:
                if v in existing_docs[field]:
                    row_errors.append((field, f"documento já cadastrado no arquivo: {v}"))
                if v in seen_docs[field]:
                    row_errors.append((field, f"documento duplicado no CSV: {v}"))
                seen_docs[field].add(v)
        for field in model.emails:
            v = rec.get(field)
            if v:
                vl = str(v).strip().lower()
                if vl in existing_emails[field]:
                    row_errors.append((field, f"e-mail já cadastrado no arquivo: {v}"))
                if vl in seen_emails[field]:
                    row_errors.append((field, f"e-mail duplicado no CSV: {v}"))
                seen_emails[field].add(vl)

        for field, msg in row_errors:
            errs.append({"linha": line_no, "campo": field, "erro": msg})
        records.append({"linha": line_no, "registro": rec, "erros": len(row_errors)})

    # capacidade
    free = sum(1 for r in range(first, last + 1) if ws.cell(r, key_col).value in (None, ""))
    if len(rows) > free:
        errs.append({"linha": 0, "campo": model.key, "erro": f"Capacidade insuficiente na planilha {model.sheet}: {free} linha(s) livre(s) para {len(rows)} registro(s)"})
    wb.close()
    return records, errs, warns


def importar(planilha: str, modelo: str, arquivo: str, aplicar: bool = False, backup_dir: str | None = None,
             relatorio: str | None = None) -> int:
    records, errs, warns = validate_import(planilha, modelo, arquivo)
    if relatorio:
        Path(relatorio).write_text(json.dumps({"modelo": modelo, "total": len(records), "erros": errs, "avisos": warns}, ensure_ascii=False, indent=2), encoding="utf-8")
    if errs:
        print(f"IMPORTAÇÃO ABORTADA — {len(errs)} erro(s) encontrado(s):")
        for e in errs[:50]:
            print(f"  linha {e['linha']}: {e['campo']} — {e['erro']}")
        if len(errs) > 50:
            print(f"  ... e mais {len(errs) - 50} erro(s). Consulte o relatório.")
        return 2
    print(f"Validação OK: {len(records)} registro(s) de '{modelo}' prontos para importar em {MODELS[modelo].sheet}.")
    if not aplicar:
        print("Modo validação: nenhum dado foi gravado. Use --aplicar para importar.")
        return 0
    # backup antes de gravar
    if backup_dir:
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        backup_cmd(planilha, backup_dir)
    schema = load_schema()
    sheets = {s["name"]: s for s in schema["sheets"]}
    model = MODELS[modelo]
    sh = sheets[model.sheet]
    col_idx = {c["key"]: i + 1 for i, c in enumerate(sh["columns"])}
    wb = openpyxl.load_workbook(planilha)
    ws = wb[model.sheet]
    first, last = sh["first_data_row"], sh["last_row"]
    key_col = col_idx[model.key]
    written = 0
    for item in records:
        r = next_empty_row(ws, key_col, first, last)
        if r is None:
            print("Erro inesperado: planilha sem linha livre. Nenhum registro adicional gravado.")
            return 4
        for key, val in item["registro"].items():
            if val is not None and val != "":
                # campos de fórmula não fazem parte do modelo; só entradas
                ws.cell(r, col_idx[key], val)
        written += 1
    wb.save(planilha)
    print(f"Importação concluída: {written} registro(s) gravado(s) em {model.sheet}. Backup preservado; dados anteriores mantidos.")
    return 0


# ---------------------------------------------------------------------------
# Exportação
# ---------------------------------------------------------------------------
def _cell_out(v):
    if isinstance(v, datetime):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, date):
        return v.strftime("%d/%m/%Y")
    return v


def exportar(planilha: str, aba: str | None = None, tudo: bool = False, formato: str = "csv", saida: str | None = None,
             valores_calculados: bool = False) -> int:
    formato = formato.lower()
    if formato == "pdf" or formato == "ods":
        if not shutil.which("soffice") and not shutil.which("libreoffice"):
            print("ERRO: LibreOffice (soffice) não encontrado para conversão.", file=sys.stderr)
            return 4
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        src = Path(planilha).resolve()
        out = Path(saida) if saida else src.with_suffix("." + formato)
        with tempfile.TemporaryDirectory() as td:
            cmd = [soffice, "--headless", "--convert-to", formato, "--outdir", td, str(src)]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            produced = Path(td) / (src.stem + "." + formato)
            if not produced.exists():
                print(f"ERRO: falha na conversão para {formato}: {r.stderr[-500:]}", file=sys.stderr)
                return 4
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(produced, out)
        print(f"Exportado {formato.upper()}: {out}")
        return 0
    wb = openpyxl.load_workbook(planilha, data_only=valores_calculados)
    if formato == "json":
        out = Path(saida) if saida else Path(planilha).with_suffix(".json")
        out.parent.mkdir(parents=True, exist_ok=True)
        names = wb.sheetnames if tudo else ([aba] if aba else [])
        if not names:
            print("ERRO: informe --aba ou --tudo para exportar JSON.", file=sys.stderr)
            return 3
        data = {"format": "korvetlia-data", "version": 1, "exported_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "sheets": {}}
        for nm in names:
            if nm not in wb.sheetnames:
                print(f"ERRO: aba não encontrada: {nm}", file=sys.stderr)
                return 3
            ws = wb[nm]
            rows = []
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True):
                if all(v is None for v in row):
                    continue
                rows.append([_cell_out(v) for v in row])
            data["sheets"][nm] = rows
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Exportado JSON: {out} ({len(names)} aba(s))")
        return 0
    if formato == "xlsx":
        out = Path(saida) if saida else Path(planilha).with_name(Path(planilha).stem + "-export.xlsx")
        shutil.copy2(planilha, out)
        print(f"Exportado XLSX: {out}")
        return 0
    if formato != "csv":
        print(f"ERRO: formato não suportado: {formato}", file=sys.stderr)
        return 3
    if not aba:
        print("ERRO: informe --aba para exportar CSV.", file=sys.stderr)
        return 3
    if aba not in wb.sheetnames:
        print(f"ERRO: aba não encontrada: {aba}", file=sys.stderr)
        return 3
    ws = wb[aba]
    out = Path(saida) if saida else Path(planilha).with_name(f"{aba}.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    headers = [ws.cell(4, c).value for c in range(1, ws.max_column + 1)]
    # limita às colunas com cabeçalho
    last_col = 0
    for i, h in enumerate(headers, start=1):
        if h not in (None, ""):
            last_col = i
    headers = [ws.cell(4, c).value for c in range(1, last_col + 1)]
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        n = 0
        for r in range(5, ws.max_row + 1):
            vals = [ws.cell(r, c).value for c in range(1, last_col + 1)]
            # ignora linhas vazias (primeira célula vazia em planilhas de cadastro/tabela)
            if vals and vals[0] in (None, ""):
                continue
            if all(v in (None, "") for v in vals):
                continue
            w.writerow([_cell_out(v) if v is not None else "" for v in vals])
            n += 1
    print(f"Exportado CSV: {out} ({n} linha(s) de dados, {len(headers)} coluna(s))")
    return 0


# ---------------------------------------------------------------------------
# Backup e restauração
# ---------------------------------------------------------------------------
def backup_cmd(planilha: str, destino: str) -> int:
    src = Path(planilha).resolve()
    if not src.exists():
        print(f"ERRO: arquivo não encontrado: {src}", file=sys.stderr)
        return 4
    d = Path(destino)
    d.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    zpath = d / f"korvetlia-backup-{stamp}.zip"
    manifest = {
        "product": "KORVETLIA SUITE", "version": VERSION, "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source_name": src.name, "sha256": sha256_file(src), "size_bytes": src.stat().st_size,
        "restore_instructions": "Descompacte o .xlsx e confira o SHA-256 com o manifest.json. Use 'intercambio.py restaurar --backup <zip> --destino <arquivo.xlsx>' para restauração verificada.",
    }
    inner = "KORVETLIA-SUITE.xlsx"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(src, inner)
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"Backup criado: {zpath}")
    print(f"SHA-256: {manifest['sha256']}")
    return 0


def restaurar_cmd(backup: str, destino: str, forcar: bool = False) -> int:
    zp = Path(backup)
    out = Path(destino)
    if not zp.exists():
        print(f"ERRO: backup não encontrado: {zp}", file=sys.stderr)
        return 4
    if out.exists() and not forcar:
        print(f"ERRO: destino já existe: {out}. Use --forcar somente se tiver certeza.", file=sys.stderr)
        return 4
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        if "manifest.json" not in names:
            print("ERRO: backup sem manifest.json.", file=sys.stderr)
            return 4
        manifest = json.loads(z.read("manifest.json").decode("utf-8"))
        # escolhe o primeiro .xlsx interno (esperado: KORVETLIA-SUITE.xlsx)
        inner = next((n for n in names if n.lower().endswith(".xlsx")), None)
        if inner is None:
            print("ERRO: backup sem arquivo .xlsx.", file=sys.stderr)
            return 4
        data = z.read(inner)
        h = hashlib.sha256(data).hexdigest()
        if h != manifest.get("sha256"):
            print("ERRO: hash SHA-256 não confere. Backup corrompido ou alterado.", file=sys.stderr)
            return 4
        tmp = out.with_name(out.stem + ".restore-tmp.xlsx")
        tmp.write_bytes(data)
        # valida integridade com openpyxl antes de efetivar
        try:
            wb = openpyxl.load_workbook(tmp, read_only=True)
            _ = wb.sheetnames
            wb.close()
        except Exception as e:
            tmp.unlink(missing_ok=True)
            print(f"ERRO: arquivo restaurado não é um XLSX válido: {e}", file=sys.stderr)
            return 4
        if out.exists() and forcar:
            out.replace(out.with_name(out.name + ".pre-restore-" + datetime.now().strftime("%Y%m%d-%H%M%S")))
        tmp.replace(out)
    print(f"Restauração concluída: {out}")
    print(f"SHA-256 verificado: {h}")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="intercambio.py", description="KORVETLIA SUITE — Importação, exportação, backup e restauração offline.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("importar", help="Importa CSV UTF-8 com validação prévia e backup automático.")
    p.add_argument("--planilha", required=True)
    p.add_argument("--modelo", required=True, choices=sorted(MODELS))
    p.add_argument("--arquivo", required=True)
    p.add_argument("--validar", action="store_true", help="Apenas valida; não grava.")
    p.add_argument("--aplicar", action="store_true", help="Valida e grava os registros.")
    p.add_argument("--backup-dir", default=None, help="Pasta para backup automático antes de gravar.")
    p.add_argument("--relatorio", default=None, help="Grava relatório JSON de validação/erros.")

    p = sub.add_parser("exportar", help="Exporta aba para CSV, ou tudo em JSON/ODS/XLSX/PDF.")
    p.add_argument("--planilha", required=True)
    p.add_argument("--aba", default=None)
    p.add_argument("--tudo", action="store_true")
    p.add_argument("--modelo", default=None, help="(informativo) modelo de origem.")
    p.add_argument("--formato", default="csv", choices=["csv", "json", "xlsx", "ods", "pdf"])
    p.add_argument("--saida", default=None)
    p.add_argument("--valores-calculados", action="store_true", help="Usa valores em cache (após recálculo) em vez de fórmulas.")

    p = sub.add_parser("backup", help="Cria backup ZIP com manifesto e SHA-256.")
    p.add_argument("--planilha", required=True)
    p.add_argument("--destino", required=True)

    p = sub.add_parser("restaurar", help="Restaura backup verificado por SHA-256.")
    p.add_argument("--backup", required=True)
    p.add_argument("--destino", required=True)
    p.add_argument("--forcar", action="store_true")

    p = sub.add_parser("listar-modelos", help="Lista os modelos de importação disponíveis.")

    a = ap.parse_args(argv)
    if a.cmd == "importar":
        if a.validar and a.aplicar:
            print("ERRO: use --validar ou --aplicar, não ambos.", file=sys.stderr)
            return 3
        return importar(a.planilha, a.modelo, a.arquivo, aplicar=a.aplicar, backup_dir=a.backup_dir, relatorio=a.relatorio)
    if a.cmd == "exportar":
        return exportar(a.planilha, a.aba, a.tudo, a.formato, a.saida, a.valores_calculados)
    if a.cmd == "backup":
        return backup_cmd(a.planilha, a.destino)
    if a.cmd == "restaurar":
        return restaurar_cmd(a.backup, a.destino, a.forcar)
    if a.cmd == "listar-modelos":
        for name, m in sorted(MODELS.items()):
            print(f"{name:22s} -> {m.sheet:22s} chave={m.key}")
        return 0
    return 3


if __name__ == "__main__":
    sys.exit(main())
