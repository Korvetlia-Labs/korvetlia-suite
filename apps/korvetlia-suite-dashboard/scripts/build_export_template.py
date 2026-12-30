#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera o template completo de exportação do Dashboard (XLSX) e o mapeamento canônico.

Parte do workbook oficial (02_BUILD/excel/KORVETLIA-SUITE.xlsx), preservando as 121 abas,
fórmulas, gráficos e estilos, e acrescenta os módulos de Biblioteca/Operações que existem
no Dashboard (templates, kits, formulários, checklists, POPs, briefings, roteiros,
jornadas, planos de ação, manuais), além da aba BIBLIOTECA (visão geral).
Atualiza o painel LICENCA para a política comercial vigente (licença vitalícia, pagamento
único, atualizações gratuitas do mesmo produto, sem segunda ativação na planilha).

Uso: python3 scripts/build_export_template.py
Saídas: shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx
        shared/dashboard/workbook_mapping.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE.parent
REPO = APP.parents[1]
GEN = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE" / "generators"
sys.path.insert(0, str(GEN))
sys.path.insert(0, str(GEN / "_vendor"))
import openpyxl  # noqa: E402
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402
from openpyxl.formatting.rule import FormulaRule  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

SRC = REPO / "02_BUILD" / "excel" / "KORVETLIA-SUITE.xlsx"
SCHEMA = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE" / "data_model" / "schema.json"
OUT_XLSX = REPO / "shared" / "dashboard" / "templates" / "KORVETLIA-SUITE-COMPLETO.xlsx"
OUT_MAP = REPO / "shared" / "dashboard" / "workbook_mapping.json"

# ------------------------------------------------------------------ library sheets
# cols: (key, header, width, validation/type)  type: text|num|money|date|simnao|json|formula
LIBRARY = [
    ("CFG_DASHBOARD", "PARÂMETROS EXPORTADOS DO DASHBOARD", 200, [
        ("CHAVE", "Parâmetro", 26, "text"), ("VALOR", "Valor", 30, "text"),
        ("GRUPO", "Grupo", 18, "text"), ("DESCRICAO", "Descrição", 54, "text"),
    ]),
    ("EST_SALDOS_DASHBOARD", "SALDOS DE ESTOQUE EXPORTADOS DO DASHBOARD", 600, [
        ("ID_PRODUTO", "ID Produto", 14, "text"), ("CODIGO", "Código / SKU", 16, "text"),
        ("DESCRICAO", "Descrição", 36, "text"), ("UNIDADE", "Unidade", 10, "text"),
        ("SALDO_ATUAL", "Saldo atual", 12, "num"), ("CUSTO_MEDIO", "Custo médio (R$)", 14, "money"),
        ("VALOR_ESTOQUE", "Valor em estoque (R$)", 16, "money"), ("ESTOQUE_MINIMO", "Estoque mínimo", 12, "num"),
        ("ESTOQUE_MAXIMO", "Estoque máximo", 12, "num"), ("STATUS", "Status", 16, "text"),
        ("TOTAL_ENTRADAS", "Entradas", 12, "num"), ("TOTAL_SAIDAS", "Saídas", 12, "num"),
    ]),
    ("TPL_MODELOS", "BIBLIOTECA DE TEMPLATES", 200, [
        ("ID_TEMPLATE", "ID Template", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("NOME", "Nome", 34, "text"), ("CATEGORIA", "Categoria", 22, "text"),
        ("SEGMENTO", "Segmento", 22, "text"), ("DESCRICAO", "Descrição", 46, "text"),
        ("CONTEUDO_JSON", "Conteúdo (JSON)", 46, "json"), ("INSTRUCOES", "Instruções", 46, "text"),
        ("VERSAO", "Versão", 10, "text"), ("CHANGELOG", "Changelog", 34, "text"),
        ("DEPENDENCIAS_JSON", "Dependências (JSON)", 26, "json"), ("INTEGRADO", "Integrado?", 12, "simnao"),
        ("ATIVO", "Ativo?", 11, "simnao"), ("CRIADO_EM", "Criado em", 20, "text"), ("ATUALIZADO_EM", "Atualizado em", 20, "text"),
    ]),
    ("TPL_INSTANCIAS", "TEMPLATES INSTALADOS (INSTÂNCIAS)", 500, [
        ("ID_INSTANCIA", "ID Instância", 14, "text"), ("ID_TEMPLATE", "ID Template", 14, "text"),
        ("ID_CLIENTE", "ID Cliente", 12, "text"), ("NOME_PERSONALIZADO", "Nome personalizado", 34, "text"),
        ("CONTEUDO_JSON", "Conteúdo (JSON)", 46, "json"), ("PERSONALIZACOES_JSON", "Personalizações (JSON)", 34, "json"),
        ("VERSAO_ORIGEM", "Versão de origem", 12, "text"), ("STATUS", "Status", 14, "text"),
        ("CRIADO_EM", "Criado em", 20, "text"), ("ATUALIZADO_EM", "Atualizado em", 20, "text"),
    ]),
    ("KIT_BIBLIOTECA", "BIBLIOTECA DE KITS OPERACIONAIS", 200, [
        ("ID_KIT", "ID Kit", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("NOME", "Nome", 36, "text"), ("CATEGORIA", "Categoria", 22, "text"),
        ("SEGMENTO", "Segmento", 22, "text"), ("DESCRICAO", "Descrição", 44, "text"),
        ("OBJETIVO", "Objetivo", 40, "text"), ("VERSAO", "Versão", 10, "text"),
        ("STATUS", "Status", 12, "text"), ("INTEGRADO", "Integrado?", 12, "simnao"),
        ("CHANGELOG", "Changelog", 30, "text"), ("CRIADO_EM", "Criado em", 20, "text"),
        ("ATUALIZADO_EM", "Atualizado em", 20, "text"),
        ("QTD_COMPONENTES", "Qtd. componentes", 14, "formula:COUNTIF(KIT_COMPONENTES!$B$5:$B$504,A{r})"),
    ]),
    ("KIT_COMPONENTES", "COMPONENTES DOS KITS", 1000, [
        ("ID_COMPONENTE", "ID Componente", 14, "text"), ("ID_KIT", "ID Kit", 14, "text"),
        ("ORDEM", "Ordem", 8, "num"), ("TIPO", "Tipo", 18, "text"),
        ("ID_REF", "ID referência", 22, "text"), ("TITULO", "Título", 38, "text"),
        ("OBRIGATORIO", "Obrigatório?", 12, "simnao"), ("PRAZO_DIAS", "Prazo (dias)", 10, "num"),
        ("INSTRUCOES", "Instruções", 44, "text"),
    ]),
    ("KIT_EXECUCOES", "EXECUÇÕES DE KITS", 500, [
        ("ID_EXECUCAO", "ID Execução", 14, "text"), ("ID_KIT", "ID Kit", 14, "text"),
        ("ID_CLIENTE", "ID Cliente", 12, "text"), ("ID_PROJETO", "ID Projeto", 12, "text"),
        ("NOME", "Nome", 32, "text"), ("RESPONSIVEL", "Responsável", 22, "text"),
        ("STATUS", "Status", 14, "text"), ("DATA_INICIO", "Data início", 12, "date"),
        ("PRAZO", "Prazo", 12, "date"), ("DATA_CONCLUSAO", "Data conclusão", 12, "date"),
        ("RESUMO", "Resumo", 46, "text"), ("CRIADO_EM", "Criado em", 20, "text"),
        ("ATUALIZADO_EM", "Atualizado em", 20, "text"),
    ]),
    ("OPS_FORMULARIOS", "FORMULÁRIOS", 300, [
        ("ID_FORM", "ID Formulário", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("DESCRICAO", "Descrição", 44, "text"),
        ("CATEGORIA", "Categoria", 20, "text"), ("SCHEMA_JSON", "Campos (JSON)", 46, "json"),
        ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_FORM_RESPOSTAS", "RESPOSTAS DE FORMULÁRIOS", 1000, [
        ("ID_RESPOSTA", "ID Resposta", 14, "text"), ("ID_FORM", "ID Formulário", 14, "text"),
        ("ID_CLIENTE", "ID Cliente", 12, "text"), ("ID_EXECUCAO", "ID Execução", 14, "text"),
        ("RESPONDENTE", "Respondente", 24, "text"), ("DATA_RESPOSTA", "Data resposta", 12, "date"),
        ("RESPOSTAS_JSON", "Respostas (JSON)", 46, "json"), ("STATUS", "Status", 14, "text"),
    ]),
    ("OPS_CHECKLISTS", "CHECKLISTS", 300, [
        ("ID_CHECKLIST", "ID Checklist", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("DESCRICAO", "Descrição", 44, "text"),
        ("CATEGORIA", "Categoria", 20, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
        ("QTD_ITENS", "Qtd. itens", 10, "formula:COUNTIF(OPS_CHECKLIST_ITENS!$B$5:$B$504,A{r})"),
    ]),
    ("OPS_CHECKLIST_ITENS", "ITENS DE CHECKLIST", 1000, [
        ("ID_ITEM_CHECKLIST", "ID Item", 14, "text"), ("ID_CHECKLIST", "ID Checklist", 14, "text"),
        ("ORDEM", "Ordem", 8, "num"), ("TITULO", "Título", 36, "text"),
        ("DESCRICAO", "Descrição", 44, "text"), ("OBRIGATORIO", "Obrigatório?", 12, "simnao"),
        ("PRAZO_DIAS", "Prazo (dias)", 10, "num"),
    ]),
    ("OPS_POPS", "POPS — PROCEDIMENTOS OPERACIONAIS PADRÃO", 400, [
        ("ID_POP", "ID POP", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("OBJETIVO", "Objetivo", 34, "text"),
        ("CONTEUDO", "Conteúdo", 60, "text"), ("CATEGORIA", "Categoria", 20, "text"),
        ("VERSAO", "Versão", 10, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_BRIEFINGS", "BRIEFINGS", 400, [
        ("ID_BRIEFING", "ID Briefing", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("PUBLICO", "Público", 24, "text"),
        ("OBJETIVO", "Objetivo", 34, "text"), ("CONTEUDO", "Conteúdo", 60, "text"),
        ("CATEGORIA", "Categoria", 20, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_ROTEIROS", "ROTEIROS E MENSAGENS", 500, [
        ("ID_ROTEIRO", "ID Roteiro", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("CANAL", "Canal", 18, "text"),
        ("ASSUNTO", "Assunto", 34, "text"), ("CORPO", "Corpo / script", 60, "text"),
        ("CATEGORIA", "Categoria", 20, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_JORNADAS", "JORNADAS", 200, [
        ("ID_JORNADA", "ID Jornada", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("NOME", "Nome", 34, "text"), ("DESCRICAO", "Descrição", 40, "text"),
        ("OBJETIVO", "Objetivo", 34, "text"), ("ETAPAS_JSON", "Etapas (JSON)", 46, "json"),
        ("CATEGORIA", "Categoria", 20, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_PLANOS_ACAO", "PLANOS DE AÇÃO", 200, [
        ("ID_PLANO", "ID Plano", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("NOME", "Nome", 34, "text"), ("DESCRICAO", "Descrição", 40, "text"),
        ("OBJETIVO", "Objetivo", 34, "text"), ("HORIZONTE", "Horizonte", 16, "text"),
        ("ITENS_JSON", "Itens (JSON)", 46, "json"), ("CATEGORIA", "Categoria", 20, "text"),
        ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
    ("OPS_MANUAIS", "MANUAIS E TREINAMENTOS", 300, [
        ("ID_MANUAL", "ID Manual", 14, "text"), ("CODIGO", "Código", 14, "text"),
        ("TITULO", "Título", 34, "text"), ("DESCRICAO", "Descrição", 40, "text"),
        ("CONTEUDO", "Conteúdo", 60, "text"), ("CATEGORIA", "Categoria", 20, "text"),
        ("VERSAO", "Versão", 10, "text"), ("ATIVO", "Ativo?", 11, "simnao"),
    ]),
]

BOOK_GREEN = "1F3B2D"
GRAPHITE = "1F2228"
STEEL = "56606E"
LIGHT = "F2F3F5"
WHITE = "FFFFFF"

thin = Side(style="thin", color="C7CBD1")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def style_sheet(ws, title, instructions, cols, cap, is_library=False, header_text=None):
    last_col = len(cols)
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    c = ws.cell(row=1, column=1, value=title)
    c.font = Font(name="Calibri", size=16, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=GRAPHITE)
    c.alignment = Alignment(vertical="center", horizontal="left", indent=1)
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last_col)
    c2 = ws.cell(row=2, column=1, value=("MINUTA DE OPERAÇÃO — " if is_library else "") + instructions)
    c2.font = Font(name="Calibri", size=10, italic=True, color="4A4F57")
    c2.fill = PatternFill("solid", fgColor=LIGHT)
    c2.alignment = Alignment(vertical="center", horizontal="left", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 30
    ws.row_dimensions[3].height = 6
    for i, (key, header, width, typ) in enumerate(cols, start=1):
        cell = ws.cell(row=4, column=i, value=header)
        cell.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        cell.fill = PatternFill("solid", fgColor=STEEL)
        cell.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.row_dimensions[4].height = 32
    ws.freeze_panes = "A5"
    # body styling + formulas + validations
    for r in range(5, 5 + cap):
        for i, (key, header, width, typ) in enumerate(cols, start=1):
            cell = ws.cell(row=r, column=i)
            cell.border = BORDER
            cell.font = Font(name="Calibri", size=10, color="1F2228")
            if typ == "json":
                cell.alignment = Alignment(vertical="top", wrap_text=False)
            elif typ == "text":
                cell.alignment = Alignment(vertical="center", wrap_text=False)
            else:
                cell.alignment = Alignment(vertical="center", horizontal="center")
            if typ.startswith("formula:"):
                cell.value = "=" + typ.split(":", 1)[1].format(r=r)
        # optional row background for readability? keep clean
    # validations
    for i, (key, header, width, typ) in enumerate(cols, start=1):
        col = get_column_letter(i)
        if typ == "simnao":
            dv = DataValidation(type="list", formula1='"Sim,Não"', allow_blank=True,
                                showErrorMessage=True, errorTitle="Valor inválido",
                                error="Use Sim ou Não.")
            ws.add_data_validation(dv)
            dv.add(f"{col}5:{col}{4+cap}")
    # conditional formatting: inactive/integrated flags in light gray
    for i, (key, header, width, typ) in enumerate(cols, start=1):
        if key in ("ATIVO", "INTEGRADO", "OBRIGATORIO"):
            col = get_column_letter(i)
            rng = f"{col}5:{col}{4+cap}"
            ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LOWER({col}5)="não"'], fill=PatternFill("solid", fgColor="E8E8E8"), font=Font(color="6B7280")))
    ws.auto_filter.ref = f"A4:{get_column_letter(last_col)}4"
    # print setup
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

def add_biblioteca(wb, lib_specs):
    ws = wb.create_sheet("BIBLIOTECA", index=wb.sheetnames.index("REL_VENDAS"))
    cols = [
        ("MODULO", "Módulo / Biblioteca", 30, "text"),
        ("ABA", "Aba operacional", 26, "text"),
        ("DESCRICAO", "Descrição e uso", 64, "text"),
        ("REGISTROS", "Registros", 12, "formula"),
        ("OBSERVACAO", "Observação", 40, "text"),
    ]
    style_sheet(ws, "BIBLIOTECA DE TEMPLATES, KITS E OPERAÇÕES — CORPO PRINCIPAL DA PLANILHA",
                "Esta área faz parte do Korvetlia Suite exportado pelo Dashboard. As abas abaixo operam de forma independente e offline; os contadores usam fórmulas sobre os registros das respectivas abas. Use os IDs estáveis para relacionamentos e para reimportar alterações no Dashboard.",
                cols, 24, is_library=True)
    rows = [
        ("Templates", "TPL_MODELOS", "Catálogo de modelos (biblioteca de templates) por segmento/categoria.", "=COUNTA(TPL_MODELOS!$A$5:$A$204)", "Catálogo exportado do Dashboard + modelos personalizados."),
        ("Templates instalados", "TPL_INSTANCIAS", "Instâncias de templates personalizadas por cliente/empresa.", "=COUNTA(TPL_INSTANCIAS!$A$5:$A$504)", "Personalizações preservadas nas colunas JSON."),
        ("Kits", "KIT_BIBLIOTECA", "Kits operacionais (onboarding, rotinas, qualidade, etc.).", "=COUNTA(KIT_BIBLIOTECA!$A$5:$A$204)", "Qtd. componentes calculada por COUNTIF em KIT_COMPONENTES."),
        ("Componentes de kits", "KIT_COMPONENTES", "Itens que compõem cada kit (formulários, checklists, POPs, briefings, roteiros, manuais).", "=COUNTA(KIT_COMPONENTES!$A$5:$A$1004)", "Ordem e obrigatoriedade controladas por colunas."),
        ("Execuções de kits", "KIT_EXECUCOES", "Execuções de kits vinculadas a cliente/projeto, com status e datas.", "=COUNTA(KIT_EXECUCOES!$A$5:$A$504)", "Acompanhamento gerencial na planilha."),
        ("Formulários", "OPS_FORMULARIOS", "Definições de formulários (campos em JSON).", "=COUNTA(OPS_FORMULARIOS!$A$5:$A$304)", "Estrutura de campos preservada em SCHEMA_JSON."),
        ("Respostas de formulários", "OPS_FORM_RESPOSTAS", "Respostas coletadas dos formulários.", "=COUNTA(OPS_FORM_RESPOSTAS!$A$5:$A$1004)", "Respostas em JSON."),
        ("Checklists", "OPS_CHECKLISTS", "Checklists operacionais.", "=COUNTA(OPS_CHECKLISTS!$A$5:$A$304)", "Qtd. itens calculada por COUNTIF em OPS_CHECKLIST_ITENS."),
        ("Itens de checklist", "OPS_CHECKLIST_ITENS", "Itens de cada checklist (ordem, obrigatoriedade, prazo).", "=COUNTA(OPS_CHECKLIST_ITENS!$A$5:$A$1004)", "Relacionados por ID_CHECKLIST."),
        ("POPs", "OPS_POPS", "Procedimentos operacionais padrão.", "=COUNTA(OPS_POPS!$A$5:$A$404)", "Texto completo em CONTEUDO."),
        ("Briefings", "OPS_BRIEFINGS", "Briefings de campanha, projeto, atendimento etc.", "=COUNTA(OPS_BRIEFINGS!$A$5:$A$404)", "Público e objetivo destacados."),
        ("Roteiros e mensagens", "OPS_ROTEIROS", "Roteiros de abordagem, scripts e mensagens por canal.", "=COUNTA(OPS_ROTEIROS!$A$5:$A$504)", "Canal/assunto/corpo."),
        ("Jornadas", "OPS_JORNADAS", "Jornadas do cliente/operação (etapas em JSON).", "=COUNTA(OPS_JORNADAS!$A$5:$A$204)", "Etapas preservadas em ETAPAS_JSON."),
        ("Planos de ação", "OPS_PLANOS_ACAO", "Planos de ação e planejamento operacional.", "=COUNTA(OPS_PLANOS_ACAO!$A$5:$A$204)", "Itens preservados em ITENS_JSON."),
        ("Manuais e treinamentos", "OPS_MANUAIS", "Manuais operacionais e materiais de treinamento.", "=COUNTA(OPS_MANUAIS!$A$5:$A$304)", "Conteúdo completo em CONTEUDO."),
    ]
    for i, (mod, aba, desc, formula, obs) in enumerate(rows, start=5):
        ws.cell(row=i, column=1, value=mod)
        ws.cell(row=i, column=2, value=aba)
        ws.cell(row=i, column=3, value=desc)
        ws.cell(row=i, column=4, value=formula).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=i, column=5, value=obs)
    # explanation block
    ws.cell(row=23, column=1, value="COMO USAR ESTA PLANILHA").font = Font(bold=True, size=12, color=GRAPHITE)
    notes = [
        "1. A planilha é um componente incluído gratuitamente na licença comercial do Korvetlia Suite, protegida como software proprietário (PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.).",
        "2. Ela funciona offline e de forma independente do Dashboard; não exige segunda ativação UOL. A licença única (product_id korvetlia-suite) cobre Dashboard, aplicativos e planilhas XLSX/ODS.",
        "3. Dados importados do Dashboard representam uma cópia no momento da exportação. Alterações feitas aqui exigem reimportação controlada pelo Dashboard (Exportar/Importar), com pré-visualização, validação, backup e relatório.",
        "4. Preserve os IDs estáveis (colunas de ID) e as listas de validação; não renomeie abas nem apague colunas de fórmula.",
        "5. As fórmulas, gráficos e dashboards oficiais (DASH_*, REL_*, CALCULADORAS, C01..T05) são calculados pelo LibreOffice/Excel. Ative o recálculo ao abrir se o seu aplicativo perguntar.",
        "6. Esta planilha não contém chaves privadas, credenciais ou dados administrativos do License Manager. Licença vitalícia, pagamento único e atualizações oficiais gratuitas do mesmo produto.",
    ]
    for i, n in enumerate(notes, start=24):
        ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=5)
        c = ws.cell(row=i, column=1, value=n)
        c.font = Font(size=10, color="1F2228")
        c.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
        ws.row_dimensions[i].height = 28

# ------------------------------------------------------------------ mapping
def sheet_cols(schema):
    out = {}
    for s in schema["sheets"]:
        out[s["name"]] = [c["key"] for c in s["columns"]]
    return out

def build_mapping(schema, lib_specs):
    colmap = sheet_cols(schema)
    for name, _title, _cap, cols in lib_specs:
        colmap[name] = [c[0] for c in cols]
    colmap["BIBLIOTECA"] = ["MODULO", "ABA", "DESCRICAO", "REGISTROS", "OBSERVACAO"]
    # letters per sheet
    sheet_info = {}
    caps = {s["name"]: s.get("capacity", 100) for s in schema["sheets"]}
    for name, _title, cap, _cols in lib_specs:
        caps[name] = cap
    caps["BIBLIOTECA"] = 24
    for name, keys in colmap.items():
        if name not in caps and name not in ("CRM_PIPELINE",):
            continue
        sheet_info[name] = {
            "columns": {k: get_column_letter(i + 1) for i, k in enumerate(keys)},
            "capacity": caps.get(name, 100),
        }
    def t(entity, sheet, mapping, filter_=None):
        d = {"sheet": sheet, "columns": mapping}
        if filter_: d["filter"] = filter_
        return {entity: {"targets": [d]}}
    entities = {}
    entities.update(t("companies", "00_EMPRESAS", {
        "id": "ID_EMPRESA", "razao_social": "RAZAO_SOCIAL", "nome_fantasia": "NOME_FANTASIA", "cnpj": "CNPJ",
        "inscricao_estadual": "INSCRICAO_ESTADUAL", "regime_tributario": "REGIME_TRIBUTARIO", "email": "EMAIL",
        "telefone": "TELEFONE", "cidade": "MUNICIPIO", "uf": "UF", "data_inicio": "DATA_INICIO", "situacao": "SITUACAO",
        "observacoes": "OBSERVACOES"}))
    entities.update(t("branches", "00_FILIAIS", {"id": "ID_FILIAL", "id_empresa": "ID_EMPRESA", "nome": "NOME", "cnpj": "CNPJ", "municipio": "MUNICIPIO", "uf": "UF", "responsavel": "RESPONSAVEL", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("cost_centers", "00_CENTROS_CUSTO", {"id": "ID_CENTRO_CUSTO", "nome": "NOME", "responsavel": "RESPONSAVEL", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("finance_categories", "00_CATEGORIAS", {"id": "ID_CATEGORIA", "nome": "NOME", "grupo": "GRUPO", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("finance_accounts", "00_CONTAS", {"id": "ID_CONTA", "nome": "NOME", "tipo": "TIPO", "banco": "BANCO", "agencia": "AGENCIA", "numero_conta": "NUMERO_CONTA", "saldo_inicial": "SALDO_INICIAL", "data_saldo_inicial": "DATA_SALDO_INICIAL", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("payment_methods", "00_FORMAS_PAGTO", {"id": "ID_FORMA", "nome": "NOME", "tipo": "TIPO", "taxa_percentual": "TAXA_PERCENTUAL", "taxa_fixa": "TAXA_FIXA", "prazo_dias": "PRAZO_DIAS", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("pipeline_stages", "CRM_PIPELINE", {"estagio": "ESTAGIO", "probabilidade": "PROBABILIDADE", "ordem": "ORDEM"}))
    entities.update(t("leads", "CRM_LEADS", {"id": "ID_LEAD", "data_entrada": "DATA_ENTRADA", "nome": "NOME", "empresa": "EMPRESA", "documento": "DOCUMENTO", "telefone": "TELEFONE", "email": "EMAIL", "origem": "ORIGEM", "id_campanha": "CAMPANHA", "segmento": "SEGMENTO", "cidade": "CIDADE", "uf": "UF", "responsavel": "RESPONSAVEL", "interesse": "INTERESSE", "valor_potencial": "VALOR_POTENCIAL", "prioridade": "PRIORIDADE", "estagio": "ESTAGIO", "situacao": "SITUACAO", "data_conversao": "DATA_CONVERSAO", "id_cliente": "ID_CLIENTE", "observacoes": "OBSERVACOES"}))
    entities.update(t("clients", "CRM_CLIENTES", {"id": "ID_CLIENTE", "tipo_pessoa": "TIPO_PESSOA", "nome": "NOME", "nome_fantasia": "NOME_FANTASIA", "documento": "DOCUMENTO", "inscricao_estadual": "INSCRICAO_ESTADUAL", "email": "EMAIL", "telefone": "TELEFONE", "contato": "CONTATO", "logradouro": "LOGRADOURO", "numero": "NUMERO", "complemento": "COMPLEMENTO", "bairro": "BAIRRO", "cidade": "CIDADE", "uf": "UF", "cep": "CEP", "segmento": "SEGMENTO", "classificacao": "CLASSIFICACAO", "origem": "ORIGEM", "responsavel": "RESPONSAVEL", "data_cadastro": "DATA_CADASTRO", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("activities", "CRM_ATIVIDADES", {"id": "ID_ATIVIDADE", "data": "DATA", "tipo": "TIPO", "assunto": "ASSUNTO", "id_lead": "ID_LEAD", "id_cliente": "ID_CLIENTE", "responsavel": "RESPONSAVEL", "prioridade": "PRIORIDADE", "status": "STATUS", "prazo": "PRAZO", "data_conclusao": "DATA_CONCLUSAO", "descricao": "DESCRICAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("products", "VEN_PRODUTOS", {"id": "CODIGO", "descricao": "DESCRICAO", "tipo_produto": "TIPO_PRODUTO", "categoria": "CATEGORIA", "unidade": "UNIDADE", "codigo_barras": "CODIGO_BARRAS", "preco_custo": "PRECO_CUSTO", "preco_venda": "PRECO_VENDA", "estoque_minimo": "ESTOQUE_MINIMO", "estoque_maximo": "ESTOQUE_MAXIMO", "estoque_seguranca": "ESTOQUE_SEGURANCA", "localizacao": "LOCALIZACAO", "id_fornecedor": "ID_FORNECEDOR", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("services", "VEN_SERVICOS", {"id": "CODIGO_SERVICO", "descricao": "DESCRICAO", "categoria": "CATEGORIA", "unidade": "UNIDADE", "preco_base": "PRECO_BASE", "custo_base": "CUSTO_BASE", "duracao_estimada_h": "DURACAO_ESTIMADA_H", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("suppliers", "COM_FORNECEDORES", {"id": "ID_FORNECEDOR", "razao_social": "RAZAO_SOCIAL", "nome_fantasia": "NOME_FANTASIA", "cnpj": "CNPJ", "inscricao_estadual": "INSCRICAO_ESTADUAL", "email": "EMAIL", "telefone": "TELEFONE", "contato": "CONTATO", "endereco": "ENDERECO", "cidade": "CIDADE", "uf": "UF", "categoria": "CATEGORIA", "forma_pagto_padrao": "FORMA_PAGTO_PADRAO", "prazo_pagto_dias": "PRAZO_PAGTO_DIAS", "avaliacao": "AVALIACAO", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("orders", "VEN_PEDIDOS", {"id": "ID_PEDIDO", "data": "DATA", "id_cliente": "ID_CLIENTE", "id_empresa": "ID_EMPRESA", "id_filial": "ID_FILIAL", "id_centro_custo": "ID_CENTRO_CUSTO", "vendedor": "VENDEDOR", "id_campanha": "CAMPANHA", "condicao_pagamento": "CONDICAO_PAGAMENTO", "forma_pagamento": "FORMA_PAGAMENTO", "parcelas": "PARCELAS", "primeiro_vencimento": "PRIMEIRO_VENCIMENTO", "status": "STATUS", "desconto_extra": "DESCONTO_EXTRA", "comissao_perc": "COMISSAO_PERC", "observacoes": "OBSERVACOES"}))
    entities.update(t("order_items", "VEN_ITENS", {"id": "ID_ITEM", "id_pedido": "ID_PEDIDO", "tipo_item": "TIPO_ITEM", "__codigo_item": "CODIGO_ITEM", "descricao": "DESCRICAO", "quantidade": "QUANTIDADE", "preco_unitario": "PRECO_UNITARIO", "__desconto_valor": "DESCONTO", "custo_unitario": "CUSTO_UNITARIO"}))
    entities.update(t("sales_goals", "VEN_METAS", {"id": "ID_META", "ano": "ANO", "mes": "MES", "vendedor": "VENDEDOR", "meta_faturamento": "META_FATURAMENTO", "observacoes": "OBSERVACOES"}))
    entities.update(t("purchases", "COM_COMPRAS", {"id": "ID_COMPRA", "data_pedido": "DATA_PEDIDO", "id_fornecedor": "ID_FORNECEDOR", "id_produto": "CODIGO_PRODUTO", "quantidade": "QUANTIDADE", "preco_unitario": "PRECO_UNITARIO", "frete": "FRETE", "outras_despesas": "OUTRAS_DESPESAS", "id_categoria": "ID_CATEGORIA", "id_centro_custo": "ID_CENTRO_CUSTO", "id_empresa": "ID_EMPRESA", "id_filial": "ID_FILIAL", "condicao_pagamento": "CONDICAO_PAGAMENTO", "parcelas": "PARCELAS", "primeiro_vencimento": "PRIMEIRO_VENCIMENTO", "data_prevista": "DATA_PREVISTA", "data_recebimento": "DATA_RECEBIMENTO", "status": "STATUS", "observacoes": "OBSERVACOES"}))
    entities.update(t("stock_movements", "EST_MOVIMENTOS", {"id": "ID_MOVIMENTO", "data": "DATA", "tipo": "TIPO", "id_produto": "CODIGO_PRODUTO", "quantidade": "QUANTIDADE", "custo_unitario": "CUSTO_UNITARIO", "id_origem": "DOCUMENTO", "observacoes": "OBSERVACOES"}))
    fin_common = {"id": "ID_TITULO", "data_emissao": "DATA_EMISSAO", "descricao": "DESCRICAO", "id_categoria": "ID_CATEGORIA", "id_centro_custo": "ID_CENTRO_CUSTO", "id_conta": "ID_CONTA", "documento": "DOCUMENTO", "vencimento": "VENCIMENTO", "valor_original": "VALOR_ORIGINAL", "desconto": "DESCONTO", "juros": "JUROS", "multa": "MULTA", "cancelado": "CANCELADO", "observacoes": "OBSERVACOES"}
    entities["finance_titles"] = {"targets": [
        {"sheet": "FIN_RECEBER_AVULSO", "columns": dict(fin_common, **{"id_cliente": "ID_CLIENTE"}), "filter": {"field": "tipo", "contains": "receb"}},
        {"sheet": "FIN_PAGAR_AVULSO", "columns": dict(fin_common, **{"id_fornecedor": "ID_FORNECEDOR"}), "filter": {"field": "tipo", "contains": "pag"}},
    ]}
    entities.update(t("service_orders", "SRV_ORDENS", {"id": "ID_OS", "data_abertura": "DATA_ABERTURA", "id_cliente": "ID_CLIENTE", "id_servico": "ID_SERVICO", "descricao": "DESCRICAO", "responsavel": "RESPONSAVEL", "prioridade": "PRIORIDADE", "status": "STATUS", "data_previsao": "DATA_PREVISAO", "data_conclusao": "DATA_CONCLUSAO", "horas_estimadas": "HORAS_ESTIMADAS", "valor_cobrado": "VALOR_COBRADO", "id_centro_custo": "ID_CENTRO_CUSTO", "aprovacao": "APROVACAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("projects", "PRJ_PROJETOS", {"id": "ID_PROJETO", "nome": "NOME", "id_cliente": "ID_CLIENTE", "responsavel": "RESPONSAVEL", "data_inicio": "DATA_INICIO", "data_fim_prevista": "DATA_FIM_PREVISTA", "data_fim_real": "DATA_FIM_REAL", "status": "STATUS", "orcamento": "ORCAMENTO", "observacoes": "OBSERVACOES"}))
    entities.update(t("tasks", "PRJ_TAREFAS", {"id": "ID_TAREFA", "id_projeto": "ID_PROJETO", "titulo": "TITULO", "responsavel": "RESPONSAVEL", "prioridade": "PRIORIDADE", "status": "STATUS", "data_inicio": "DATA_INICIO", "prazo": "PRAZO", "data_conclusao": "DATA_CONCLUSAO", "horas_estimadas": "HORAS_ESTIMADAS", "horas_realizadas": "HORAS_REALIZADAS", "custo_realizado": "CUSTO_REALIZADO", "percentual": "PERCENTUAL", "observacoes": "OBSERVACOES"}))
    entities.update(t("employees", "PES_COLABORADORES", {"id": "ID_COLABORADOR", "nome": "NOME", "tipo": "TIPO", "departamento": "DEPARTAMENTO", "funcao": "FUNCAO", "email": "EMAIL", "telefone": "TELEFONE", "data_admissao": "DATA_ADMISSAO", "custo_mensal": "CUSTO_MENSAL", "status": "STATUS", "observacoes": "OBSERVACOES"}))
    entities.update(t("campaigns", "MKT_CAMPANHAS", {"id": "ID_CAMPANHA", "nome": "NOME", "canal": "CANAL", "data_inicio": "DATA_INICIO", "data_fim": "DATA_FIM", "investimento": "INVESTIMENTO", "orcamento": "ORCAMENTO", "status": "STATUS", "responsavel": "RESPONSAVEL", "observacoes": "OBSERVACOES"}))
    entities.update(t("documents", "DOC_DOCUMENTOS", {"id": "ID_DOCUMENTO", "categoria": "CATEGORIA", "titulo": "TITULO", "parte_relacionada": "PARTE_RELACIONADA", "id_cliente": "ID_CLIENTE", "id_fornecedor": "ID_FORNECEDOR", "numero": "NUMERO", "data_emissao": "DATA_EMISSAO", "data_validade": "DATA_VALIDADE", "arquivo_local": "ARQUIVO_LOCAL", "responsavel": "RESPONSAVEL", "arquivado": "ARQUIVADO", "observacoes": "OBSERVACOES"}))
    entities.update(t("templates", "TPL_MODELOS", {"id": "ID_TEMPLATE", "codigo": "CODIGO", "nome": "NOME", "categoria": "CATEGORIA", "segmento": "SEGMENTO", "descricao": "DESCRICAO", "conteudo_json": "CONTEUDO_JSON", "instrucoes": "INSTRUCOES", "versao": "VERSAO", "changelog": "CHANGELOG", "dependencias_json": "DEPENDENCIAS_JSON", "builtin": "INTEGRADO", "ativo": "ATIVO", "created_at": "CRIADO_EM", "updated_at": "ATUALIZADO_EM"}))
    entities.update(t("template_instances", "TPL_INSTANCIAS", {"id": "ID_INSTANCIA", "id_template": "ID_TEMPLATE", "id_cliente": "ID_CLIENTE", "nome_personalizado": "NOME_PERSONALIZADO", "conteudo_json": "CONTEUDO_JSON", "personalizacoes_json": "PERSONALIZACOES_JSON", "versao_template_origem": "VERSAO_ORIGEM", "status": "STATUS", "created_at": "CRIADO_EM", "updated_at": "ATUALIZADO_EM"}))
    entities.update(t("kits", "KIT_BIBLIOTECA", {"id": "ID_KIT", "codigo": "CODIGO", "nome": "NOME", "categoria": "CATEGORIA", "segmento": "SEGMENTO", "descricao": "DESCRICAO", "objetivo": "OBJETIVO", "versao": "VERSAO", "status": "STATUS", "builtin": "INTEGRADO", "changelog": "CHANGELOG", "created_at": "CRIADO_EM", "updated_at": "ATUALIZADO_EM"}))
    entities.update(t("kit_components", "KIT_COMPONENTES", {"id": "ID_COMPONENTE", "id_kit": "ID_KIT", "ordem": "ORDEM", "tipo": "TIPO", "id_componente": "ID_REF", "titulo": "TITULO", "obrigatorio": "OBRIGATORIO", "prazo_dias": "PRAZO_DIAS", "instrucoes": "INSTRUCOES"}))
    entities.update(t("kit_executions", "KIT_EXECUCOES", {"id": "ID_EXECUCAO", "id_kit": "ID_KIT", "id_cliente": "ID_CLIENTE", "id_projeto": "ID_PROJETO", "nome": "NOME", "responsavel": "RESPONSIVEL", "status": "STATUS", "data_inicio": "DATA_INICIO", "prazo": "PRAZO", "data_conclusao": "DATA_CONCLUSAO", "resumo": "RESUMO", "created_at": "CRIADO_EM", "updated_at": "ATUALIZADO_EM"}))
    entities.update(t("forms", "OPS_FORMULARIOS", {"id": "ID_FORM", "codigo": "CODIGO", "titulo": "TITULO", "descricao": "DESCRICAO", "categoria": "CATEGORIA", "schema_json": "SCHEMA_JSON", "ativo": "ATIVO"}))
    entities.update(t("form_responses", "OPS_FORM_RESPOSTAS", {"id": "ID_RESPOSTA", "id_form": "ID_FORM", "id_cliente": "ID_CLIENTE", "id_kit_execution": "ID_EXECUCAO", "respondente": "RESPONDENTE", "data_resposta": "DATA_RESPOSTA", "respostas_json": "RESPOSTAS_JSON", "status": "STATUS"}))
    entities.update(t("checklists", "OPS_CHECKLISTS", {"id": "ID_CHECKLIST", "codigo": "CODIGO", "titulo": "TITULO", "descricao": "DESCRICAO", "categoria": "CATEGORIA", "ativo": "ATIVO"}))
    entities.update(t("checklist_items", "OPS_CHECKLIST_ITENS", {"id": "ID_ITEM_CHECKLIST", "id_checklist": "ID_CHECKLIST", "ordem": "ORDEM", "titulo": "TITULO", "descricao": "DESCRICAO", "obrigatorio": "OBRIGATORIO", "prazo_dias": "PRAZO_DIAS"}))
    entities.update(t("procedures", "OPS_POPS", {"id": "ID_POP", "codigo": "CODIGO", "titulo": "TITULO", "objetivo": "OBJETIVO", "conteudo": "CONTEUDO", "categoria": "CATEGORIA", "versao": "VERSAO", "ativo": "ATIVO"}))
    entities.update(t("briefings", "OPS_BRIEFINGS", {"id": "ID_BRIEFING", "codigo": "CODIGO", "titulo": "TITULO", "publico": "PUBLICO", "objetivo": "OBJETIVO", "conteudo": "CONTEUDO", "categoria": "CATEGORIA", "ativo": "ATIVO"}))
    entities.update(t("messages", "OPS_ROTEIROS", {"id": "ID_ROTEIRO", "codigo": "CODIGO", "titulo": "TITULO", "canal": "CANAL", "assunto": "ASSUNTO", "corpo": "CORPO", "categoria": "CATEGORIA", "ativo": "ATIVO"}))
    entities.update(t("journeys", "OPS_JORNADAS", {"id": "ID_JORNADA", "codigo": "CODIGO", "nome": "NOME", "descricao": "DESCRICAO", "objetivo": "OBJETIVO", "etapas_json": "ETAPAS_JSON", "categoria": "CATEGORIA", "ativo": "ATIVO"}))
    entities.update(t("action_plans", "OPS_PLANOS_ACAO", {"id": "ID_PLANO", "codigo": "CODIGO", "nome": "NOME", "descricao": "DESCRICAO", "objetivo": "OBJETIVO", "horizonte": "HORIZONTE", "itens_json": "ITENS_JSON", "categoria": "CATEGORIA", "ativo": "ATIVO"}))
    entities.update(t("manuals", "OPS_MANUAIS", {"id": "ID_MANUAL", "codigo": "CODIGO", "titulo": "TITULO", "descricao": "DESCRICAO", "conteudo": "CONTEUDO", "categoria": "CATEGORIA", "versao": "VERSAO", "ativo": "ATIVO"}))
    # ---- Paridade 0.3.0: novos módulos e entidades antes sem mapeamento
    entities.update(t("settings", "CFG_DASHBOARD", {"id": "CHAVE", "valor": "VALOR", "grupo": "GRUPO", "descricao": "DESCRICAO"}))
    entities.update(t("stock_balances", "EST_SALDOS_DASHBOARD", {"id": "ID_PRODUTO", "codigo": "CODIGO", "descricao": "DESCRICAO", "unidade": "UNIDADE", "saldo_atual": "SALDO_ATUAL", "custo_medio": "CUSTO_MEDIO", "valor_estoque": "VALOR_ESTOQUE", "estoque_minimo": "ESTOQUE_MINIMO", "estoque_maximo": "ESTOQUE_MAXIMO", "status": "STATUS", "total_entradas": "TOTAL_ENTRADAS", "total_saidas": "TOTAL_SAIDAS"}))
    entities["settlements"] = {"targets": [
        {"sheet": "FIN_RECEBIMENTOS", "columns": {"id": "ID_RECEBIMENTO", "data": "DATA", "id_titulo": "ID_TITULO", "id_conta": "ID_CONTA", "forma_pagamento": "FORMA_PAGAMENTO", "valor": "VALOR", "conciliado": "CONCILIADO", "observacao": "OBSERVACAO"}, "filter": {"field": "tipo_titulo", "contains": "receb"}},
        {"sheet": "FIN_PAGAMENTOS", "columns": {"id": "ID_PAGAMENTO", "data": "DATA", "id_titulo": "ID_TITULO", "id_conta": "ID_CONTA", "forma_pagamento": "FORMA_PAGAMENTO", "valor": "VALOR", "conciliado": "CONCILIADO", "observacao": "OBSERVACAO"}, "filter": {"field": "tipo_titulo", "contains": "pag"}},
    ]}
    entities.update(t("quotes", "COM_COTACOES", {"id": "ID_COTACAO", "data": "DATA", "id_compra": "ID_COMPRA", "id_fornecedor": "ID_FORNECEDOR", "id_produto": "CODIGO_PRODUTO", "descricao": "DESCRICAO", "quantidade": "QUANTIDADE", "preco_unitario": "PRECO_UNITARIO", "prazo_entrega_dias": "PRAZO_ENTREGA_DIAS", "condicao_pagamento": "CONDICAO_PAGAMENTO", "status": "STATUS", "observacoes": "OBSERVACOES"}))
    entities.update(t("warehouses", "EST_DEPOSITOS", {"id": "ID_DEPOSITO", "nome": "NOME", "tipo": "TIPO", "endereco": "ENDERECO", "responsavel": "RESPONSAVEL", "situacao": "SITUACAO", "observacoes": "OBSERVACOES"}))
    entities["stock_movements"] = {"targets": [{"sheet": "EST_MOVIMENTOS", "columns": {"id": "ID_MOVIMENTO", "data": "DATA", "tipo": "TIPO", "id_produto": "CODIGO_PRODUTO", "id_deposito": "ID_DEPOSITO", "id_deposito_destino": "ID_DEPOSITO_DESTINO", "quantidade": "QUANTIDADE", "custo_unitario": "CUSTO_UNITARIO", "id_origem": "DOCUMENTO", "descricao": "DESCRICAO", "responsavel": "RESPONSAVEL", "observacoes": "OBSERVACOES"}}]}
    entities.update(t("stock_counts", "EST_INVENTARIO", {"id": "ID_INVENTARIO", "data": "DATA", "id_deposito": "ID_DEPOSITO", "id_produto": "CODIGO_PRODUTO", "qtd_sistema": "QTD_SISTEMA", "qtd_contada": "QTD_CONTADA", "custo_unitario": "CUSTO_UNITARIO", "status": "STATUS", "responsavel": "RESPONSAVEL", "observacoes": "OBSERVACOES"}))
    entities.update(t("bom_items", "PRO_FICHAS", {"id": "ID_FICHA", "id_produto": "CODIGO_PRODUTO", "id_componente": "CODIGO_COMPONENTE", "quantidade_por_unidade": "QUANTIDADE_POR_UNIDADE", "perda_percentual": "PERDA_PERCENTUAL", "unidade": "UNIDADE", "custo_unitario": "CUSTO_UNITARIO", "observacoes": "OBSERVACOES"}))
    entities.update(t("production_orders", "PRO_ORDENS", {"id": "ID_OP", "data_abertura": "DATA_ABERTURA", "id_produto": "CODIGO_PRODUTO", "quantidade_planejada": "QUANTIDADE_PLANEJADA", "quantidade_produzida": "QUANTIDADE_PRODUZIDA", "perdas": "PERDAS", "status": "STATUS", "data_previsao": "DATA_PREVISTA", "data_conclusao": "DATA_CONCLUSAO", "id_deposito": "ID_DEPOSITO", "custo_mao_obra": "CUSTO_MAO_OBRA", "custo_outros": "CUSTO_OUTROS", "observacoes": "OBSERVACOES"}))
    entities.update(t("production_consumptions", "PRO_CONSUMOS", {"id": "ID_CONSUMO", "data": "DATA", "id_ordem": "ID_OP", "id_componente": "CODIGO_COMPONENTE", "quantidade": "QUANTIDADE", "custo_unitario": "CUSTO_UNITARIO", "observacoes": "OBSERVACOES"}))
    entities.update(t("fiscal_documents", "FIS_DOCUMENTOS", {"id": "ID_DOC_FISCAL", "tipo": "TIPO", "numero": "NUMERO", "serie": "SERIE", "chave_acesso": "CHAVE_ACESSO", "data_emissao": "DATA_EMISSAO", "id_fornecedor": "ID_FORNECEDOR", "id_cliente": "ID_CLIENTE", "id_compra": "ID_COMPRA", "cnpj_emitente": "CNPJ_EMITENTE", "valor_total": "VALOR_TOTAL", "base_calculo": "BASE_CALCULO", "icms": "ICMS", "iss": "ISS", "pis": "PIS", "cofins": "COFINS", "irrf": "IRRF", "inss": "INSS", "outros_tributos": "OUTROS_TRIBUTOS", "status": "STATUS", "observacoes": "OBSERVACOES"}))
    entities.update(t("fiscal_obligations", "FIS_OBRIGACOES", {"id": "ID_OBRIGACAO", "tipo": "TIPO", "descricao": "DESCRICAO", "regime": "REGIME", "competencia": "COMPETENCIA", "vencimento": "VENCIMENTO", "valor_estimado": "VALOR_ESTIMADO", "data_pagamento": "DATA_PAGAMENTO", "valor_pago": "VALOR_PAGO", "guia_arquivo": "GUIA_ARQUIVO", "observacoes": "OBSERVACOES"}))
    entities.update(t("timesheets", "PES_HORAS", {"id": "ID_HORA", "data": "DATA", "id_colaborador": "ID_COLABORADOR", "id_projeto": "ID_PROJETO", "id_os": "ID_OS", "tipo": "TIPO", "horas": "HORAS", "descricao": "DESCRICAO", "observacoes": "OBSERVACOES"}))
    entities.update(t("absences", "PES_AUSENCIAS", {"id": "ID_AUSENCIA", "id_colaborador": "ID_COLABORADOR", "tipo": "TIPO", "data_inicio": "DATA_INICIO", "data_fim": "DATA_FIM", "motivo": "MOTIVO", "observacoes": "OBSERVACOES"}))
    entities.update(t("reimbursements", "PES_REEMBOLSOS", {"id": "ID_REEMBOLSO", "data": "DATA", "id_colaborador": "ID_COLABORADOR", "tipo": "TIPO", "descricao": "DESCRICAO", "valor": "VALOR", "status": "STATUS", "data_pagamento": "DATA_PAGAMENTO", "comprovante": "COMPROVANTE", "observacoes": "OBSERVACOES"}))
    entities.update(t("cash_movements", "FIN_MOV_CAIXA", {"id": "ID_MOVIMENTO", "data": "DATA", "id_conta": "ID_CONTA", "tipo": "TIPO", "descricao": "DESCRICAO", "id_categoria": "ID_CATEGORIA", "id_centro_custo": "ID_CENTRO_CUSTO", "valor": "VALOR", "documento": "DOCUMENTO", "conciliado": "CONCILIADO", "observacoes": "OBSERVACOES"}))
    entities.update(t("transfers", "FIN_TRANSFERENCIAS", {"id": "ID_TRANSFERENCIA", "data": "DATA", "id_conta_origem": "ID_CONTA_ORIGEM", "id_conta_destino": "ID_CONTA_DESTINO", "valor": "VALOR", "descricao": "DESCRICAO", "conciliado": "CONCILIADO"}))
    entities.update(t("budgets", "FIN_ORCAMENTO", {"id": "ID_ORCAMENTO", "ano": "ANO", "mes": "MES", "tipo": "TIPO", "id_categoria": "ID_CATEGORIA", "descricao": "DESCRICAO", "valor_orcado": "VALOR_ORCADO", "observacoes": "OBSERVACOES"}))
    entities.update(t("service_time_entries", "SRV_APONTAMENTOS", {"id": "ID_APONTAMENTO", "data": "DATA", "id_os": "ID_OS", "tipo": "TIPO", "descricao": "DESCRICAO", "quantidade": "QUANTIDADE", "custo_unitario": "CUSTO_UNITARIO", "responsavel": "RESPONSAVEL", "observacoes": "OBSERVACOES"}))
    # document booleans need Sim/Não conversion
    bool_fields = {
        "documents": ["arquivado"], "templates": ["builtin", "ativo"], "kits": ["builtin"],
        "kit_components": ["obrigatorio"], "forms": ["ativo"], "checklists": ["ativo"],
        "checklist_items": ["obrigatorio"], "procedures": ["ativo"], "briefings": ["ativo"],
        "messages": ["ativo"], "journeys": ["ativo"], "action_plans": ["ativo"], "manuals": ["ativo"],
        "settlements": ["conciliado"], "cash_movements": ["conciliado"], "transfers": ["conciliado"],
    }
    for ent, fields in bool_fields.items():
        entities[ent]["bool_fields"] = fields
    entities["finance_titles"]["bool_fields"] = ["cancelado"]
    for ent in entities.values():
        for target in ent["targets"]:
            target["bool_fields"] = ent.get("bool_fields", [])
            target["first_row"] = 5
            cols_letters = sheet_info.get(target["sheet"], {}).get("columns", {})
            resolved = {}
            for src, wb_key in target["columns"].items():
                if wb_key in cols_letters:
                    resolved[src] = cols_letters[wb_key]
                elif len(wb_key) <= 2 and wb_key.isalpha() and wb_key.isupper():
                    resolved[src] = wb_key
                else:
                    raise SystemExit(f"coluna não resolvida em {target['sheet']}: {src} -> {wb_key}")
            target["columns"] = resolved
    return {"schema_version": schema.get("schema_version", "1.0.0"), "source_workbook": "02_BUILD/excel/KORVETLIA-SUITE.xlsx",
            "library_sheets": [x[0] for x in lib_specs] + ["BIBLIOTECA"], "sheets": sheet_info, "entities": entities}

def main():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    wb = openpyxl.load_workbook(SRC)
    # remove any library sheets if re-run
    existing_lib = ["BIBLIOTECA"] + [x[0] for x in LIBRARY]
    for name in existing_lib:
        if name in wb.sheetnames:
            del wb[name]
    # add library sheets before REL_VENDAS (after FIS_OBRIGACOES)
    idx = wb.sheetnames.index("REL_VENDAS") if "REL_VENDAS" in wb.sheetnames else len(wb.sheetnames)
    for name, title, cap, cols in LIBRARY:
        ws = wb.create_sheet(name, index=idx)
        idx += 1
        style_sheet(ws, f"{title} ({name})",
                    "Aba operacional da planilha completa Korvetlia Suite. Preencha os registros a partir da linha 5, preservando os IDs estáveis. Listas de validação e formatação condicional auxiliam o preenchimento. Dados exportados do Dashboard representam uma fotografia do momento.",
                    cols, cap, is_library=True)
    add_biblioteca(wb, LIBRARY)
    # Atualiza o painel LICENCA para o fluxo vigente: ativação exclusiva por serial textual no
    # Dashboard (License Manager privado emite o serial; Ed25519 offline). A planilha é componente
    # incluído na licença, não exige segunda ativação nem serial próprio.
    ws = wb["LICENCA"]
    ws["A1"] = "LICENÇA, ATIVAÇÃO POR SERIAL E USO INDEPENDENTE DA PLANILHA"
    ws["A2"] = "Painel informativo de licença do Korvetlia Suite. A planilha é componente incluído na licença comercial e NÃO exige segunda ativação UOL. A ativação é feita no Dashboard."
    ws["C2"] = "Painel informativo. A ativação do Korvetlia Suite é feita exclusivamente no Dashboard, por serial textual emitido pelo License Manager (Ed25519, verificação offline). A planilha não pede ativação adicional."
    ws["C5"] = "INFORMATIVO — ATIVAÇÃO NO DASHBOARD"
    ws["C6"] = "NÃO SE APLICA À PLANILHA"
    ws["B11"] = "VITALICIA / SEM EXPIRACAO"
    ws["C11"] = "VITALÍCIA / SEM EXPIRAÇÃO"
    ws["B14"] = "Planilha coberta pela licença única do Korvetlia Suite (product_id korvetlia-suite). Ative pelo Dashboard; a planilha funciona offline e de forma independente."
    ws["C14"] = "A planilha não possui verificação de licença própria: é componente incluído na licença do Korvetlia Suite e funciona offline, sem Dashboard aberto e sem segunda ativação."
    ws["A17"] = "LICENÇA, ATIVAÇÃO POR SERIAL E USO INDEPENDENTE"
    steps = [
        "1. No Dashboard, o cliente copia o Computer ID e recebe o serial exclusivo emitido pelo Korvetlia Suite License Manager (administração privada).",
        "2. A ativação ocorre exclusivamente no Dashboard: cole o serial textual e selecione ATIVAR LICENÇA. A verificação é criptográfica (Ed25519, offline), sem importar arquivos.",
        "3. Esta planilha é incluída gratuitamente na licença (product_id korvetlia-suite), não exige segunda ativação nem serial próprio e funciona offline, sem Dashboard aberto.",
        "4. Condição comercial: pagamento único, licença vitalícia sem prazo de expiração, sem mensalidade/anuidade/renovação obrigatória, com atualizações oficiais gratuitas do mesmo produto.",
        "5. Consulte a aba BIBLIOTECA (templates, kits, formulários, checklists, POPs, briefings, roteiros, jornadas, planos de ação, manuais) e as demais abas para a gestão completa.",
    ]
    for i, s in enumerate(steps, start=18):
        ws.cell(row=i, column=1, value=s)
    ws["B18"] = "Suporte oficial e contato: jonathandebritolabs@gmail.com · Organização: Korvetlia-Labs."
    ws["B19"] = "Documentação do produto (ativação por serial, licenciamento, manual da planilha): 04_DOCUMENTACAO/."
    ws["B20"] = "O Dashboard opera offline após a ativação; novo dispositivo ou reinstalação exigem recuperação autorizada no License Manager."
    ws["B21"] = "Alterações feitas nesta planilha podem ser reimportadas no Dashboard de forma controlada: pré-visualização, conflitos, confirmação e backup automático."
    ws["B22"] = "A planilha não é sincronizada automaticamente com o Dashboard; alterações separadas exigem exportação ou importação manual."
    ws["A25"] = "•  A licença comercial é vitalícia, sem prazo de expiração, concedida mediante pagamento único; não há mensalidade, anuidade ou renovação obrigatória. Atualizações e novas releases oficiais do mesmo produto são gratuitas quando efetivamente desenvolvidas e disponibilizadas."
    ws["B25"] = "•  Cada licença é vitalícia, emitida para o produto korvetlia-suite e vinculada ao dispositivo autorizado, sem data de expiração automática."
    ws["B26"] = "•  Substituição de dispositivo não é automática: recuperação, substituição ou transferência dependem de autorização e registro no License Manager."
    ws["B27"] = "•  Limitação offline: suspensão ou revogação administrativa posterior não chega automaticamente a um computador sem conexão; passa a valer em nova ativação ou atualização autorizada."
    ws["B28"] = "•  A planilha não executa verificação criptográfica própria: este painel é informativo. A verificação do serial (Ed25519) ocorre no Dashboard."
    ws["B29"] = "•  No Dashboard, o Computer ID usa fingerprint SHA-256 versionado (uol-hw-v1), sem IP ou MAC e sem telemetria. Os dados permanecem locais."
    ws["B30"] = "•  Suporte oficial: jonathandebritolabs@gmail.com  ·  Produto: KORVETLIA SUITE  ·  PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED."
    ws["A31"] = "•  Aviso proprietário: PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · Contato oficial: jonathandebritolabs@gmail.com"
    ws["A32"] = "•  Esta planilha não contém chaves privadas, credenciais ou informações administrativas do UOL."
    # Coerência das orientações de início/ajuda com o fluxo de ativação por serial no Dashboard
    wb["00_INICIO"]["B42"] = "Os dados permanecem no arquivo local. Nenhuma informação é enviada automaticamente. A ativação por serial e a verificação da licença ocorrem exclusivamente no Dashboard; a planilha funciona offline e de forma independente."
    wb["00_AJUDA"]["B54"] = "•  KORVETLIA SUITE é software proprietário. PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato oficial: jonathandebritolabs@gmail.com."
    wb["00_AJUDA"]["B55"] = "•  A ativação do Korvetlia Suite é feita exclusivamente no Dashboard, por serial textual emitido pelo License Manager (Ed25519, verificação offline). Não há importação de arquivos de licença."
    wb["00_AJUDA"]["B56"] = "•  A planilha é incluída gratuitamente na mesma licença, não exige segunda ativação nem serial próprio e funciona offline. O painel LICENCA é apenas informativo."
    wb["00_AJUDA"]["B57"] = "•  Consulte a documentação completa em 04_DOCUMENTACAO/ (Manual completo, Arquitetura, Dicionário de Dados, Compatibilidade e Licenciamento)."
    # save
    OUT_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_XLSX)
    # mapping
    mapping = build_mapping(schema, LIBRARY)
    OUT_MAP.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"xlsx": str(OUT_XLSX), "sheets": len(wb.sheetnames), "mapping": str(OUT_MAP), "mapped_entities": len(mapping["entities"])}, ensure_ascii=False))

if __name__ == "__main__":
    main()
