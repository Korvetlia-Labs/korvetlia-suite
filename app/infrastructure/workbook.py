"""Planilha universal ODS/XLSX (Fase 1, secao 12) + importacao/exportacao.

Decisoes de engenharia (documentadas tambem na aba INICIO):
  - Abas visiveis (28) na ordem da especificacao + tabelas tecnicas por entidade.
  - Sem macros/VBA/scripts. Somente funcoes comuns: SUM, IF, COUNTIF, SUMIF,
    SUMIFS, COUNTIFS, AVERAGE, INDEX, MATCH, ROUND, IFERROR.
  - Valores monetarios nas tabelas tecnicas em CENTAVOS inteiros (colunas
    `*_cents`), identicos ao SQLite: precisao exata e round-trip sem perda.
    As abas de visao exibem unidades monetarias via divisao por 100 nas formulas.
  - Dados ficticios marcados com "DEMO" (removiveis; nao ha identidades reais).
  - Colunas editaveis em fundo claro; celulas de formula em cinza (legenda).

ODS eh gerado a partir do XLSX via LibreOffice headless (scripts/build_workbook.py),
garantindo paridade estrutural dos dois formatos.
"""

import csv
import json
import uuid
from decimal import Decimal
from pathlib import Path

from app.domain import schema_def
from app.infrastructure.database import entity_columns

GRAPHITE = "26262B"
SILVER = "C7CCD4"
LIGHT = "F2F3F5"
INPUT_BG = "FFF8E6"
FORMULA_BG = "EAF0F6"
ACCENT = "5B6472"

VISIBLE_SHEETS = [
    "INICIO", "ASSISTENTE_CONFIG", "DASHBOARD", "CENTRAL_ALERTAS",
    "PESQUISA_GLOBAL", "CRM_PIPELINE", "FICHA_CLIENTE", "VENDAS_ORCAMENTOS",
    "FINANCEIRO_RESUMO", "FLUXO_CAIXA_VIEW", "ESTOQUE_RESUMO", "AGENDA_VIEW",
    "CALCULADORAS", "TEMPLATES_CENTRAL", "TEMPLATE_CONFIG", "KITS_CENTRAL",
    "KIT_EXECUCAO", "FORMULARIOS_CENTRAL", "CHECKLISTS_CENTRAL", "POPS_CENTRAL",
    "BRIEFINGS_ROTEIROS", "DOCUMENTOS_CENTRAL", "PROJETOS_TAREFAS",
    "METAS_PLANEJAMENTO", "RELATORIOS", "MANUAIS_TREINAMENTOS",
    "CONFIGURACOES", "AJUDA",
]

DEMO_NS = uuid.UUID("9f2b6a10-7e3c-4a1b-9c2d-5e6a7b8c9d01")


def _demo_id(key: str) -> str:
    return str(uuid.uuid5(DEMO_NS, key))


def demo_rows(entity: str) -> list[dict]:
    """Dataset ficticio coerente (removivel). IDs deterministicos."""
    base = {"created_at": "2026-12-01T09:00:00", "updated_at": "2026-12-01T09:00:00",
            "arquivado": False}
    D = lambda key, **kw: {"id": _demo_id(key), **kw, **base}
    data = {
        "EMPRESA_CONFIG": [D("cfg1", codigo="CFG-000001", nome_empresa="Empresa Demo LTDA",
                             nome_fantasia="Demo", tipo_pessoa="JURIDICA",
                             documento="11222333000181", email="contato@demo.example",
                             moeda_padrao="BRL", idioma_padrao="pt-BR",
                             fuso_horario="America/Sao_Paulo")],
        "CLIENTES": [
            D("cli1", codigo="CLI-000001", nome="Cliente Alfa Comercio LTDA",
              tipo_pessoa="JURIDICA", documento="11222333000181", email="alfa@demo.example",
              telefone="11999990001", whatsapp="11999990001", cidade="Sao Paulo", uf="SP",
              segmento="Comercio", status="ATIVO", origem="INDICACAO",
              observacoes="DEMO - dado ficticio removivel."),
            D("cli2", codigo="CLI-000002", nome="Maria Souza (demo)",
              tipo_pessoa="FISICA", documento="52998224725", email="maria@demo.example",
              telefone="11999990002", whatsapp="11999990002", cidade="Campinas", uf="SP",
              segmento="Servicos", status="NOVO", origem="SITE",
              observacoes="DEMO - dado ficticio removivel."),
        ],
        "CONTATOS": [D("con1", codigo="CON-000001", cliente_id=_demo_id("cli1"),
                       nome="Joao Alfa (demo)", cargo="Gerente", principal=True,
                       email="joao@demo.example", telefone="11999990003")],
        "EQUIPE": [
            D("eq1", codigo="EQI-000001", nome="Ana Vendedora (demo)", cargo="Vendedora",
              vinculo="CLT", status="ATIVO", email="ana@demo.example"),
            D("eq2", codigo="EQI-000002", nome="Bruno Tecnico (demo)", cargo="Tecnico",
              vinculo="PJ", status="ATIVO", email="bruno@demo.example"),
        ],
        "FORNECEDORES": [D("for1", codigo="FOR-000001", nome="Fornecedor Demo SA",
                           tipo_pessoa="JURIDICA", cidade="Sao Paulo", uf="SP",
                           status="ATIVO", observacoes="DEMO - removivel.")],
        "LOCAIS_ESTOQUE": [D("loc1", codigo="LOC-000001", nome="Estoque principal (demo)")],
        "PRODUTOS": [
            D("pro1", codigo="PRO-000001", nome="Produto Demo A", sku="DEMO-A",
              tipo="PRODUTO_FISICO", unidade="UN", fornecedor_id=_demo_id("for1"),
              custo_unitario_cents=5000, frete_unitario_cents=200,
              custos_adicionais_cents=300, preco_venda_cents=9900,
              estoque_minimo=Decimal(5), estoque_maximo=Decimal(100),
              estoque_seguranca=Decimal(2), local_id=_demo_id("loc1"),
              status="ATIVO", observacoes="DEMO - removivel."),
            D("pro2", codigo="PRO-000002", nome="Produto Demo B", sku="DEMO-B",
              tipo="PRODUTO_FISICO", unidade="UN", fornecedor_id=_demo_id("for1"),
              custo_unitario_cents=2500, preco_venda_cents=4999,
              estoque_minimo=Decimal(3), estoque_maximo=Decimal(50),
              status="ATIVO", observacoes="DEMO - removivel."),
        ],
        "SERVICOS": [D("ser1", codigo="SER-000001", nome="Servico Demo de Instalacao",
                       codigo_interno="DEMO-SRV1", tipo="SERVICO", duracao_minutos=120,
                       mao_obra_cents=8000, materiais_cents=1500,
                       custos_indiretos_cents=1000, preco_venda_cents=19900,
                       profissional_id=_demo_id("eq2"), comissao_pct=Decimal(5),
                       status="ATIVO", observacoes="DEMO - removivel.")],
        "CONTAS_FINANCEIRAS": [
            D("cta1", codigo="CTA-000001", nome="Caixa demo", tipo="CAIXA",
              saldo_inicial_cents=100000, status="ATIVO"),
            D("cta2", codigo="CTA-000002", nome="Conta demo", tipo="CONTA_CORRENTE",
              saldo_inicial_cents=500000, status="ATIVO"),
        ],
        "CATEGORIAS_FINANCEIRAS": [
            D("cfi1", codigo="CFI-000001", nome="Vendas de produtos", tipo="RECEITA"),
            D("cfi2", codigo="CFI-000002", nome="Compras de estoque", tipo="DESPESA"),
        ],
        "COMPRAS": [D("com1", codigo="CMP2-000001", fornecedor_id=_demo_id("for1"),
                      data="2026-12-02", status="RECEBIDA", frete_cents=1000,
                      observacoes="DEMO - removivel.")],
        "ITENS_COMPRA": [D("icp1", codigo="ICP-000001", compra_id=_demo_id("com1"),
                           produto_id=_demo_id("pro1"),
                           quantidade_pedida=Decimal(20), quantidade_recebida=Decimal(20),
                           custo_unitario_cents=5000)],
        "MOVIMENTACOES_ESTOQUE": [
            D("mov1", codigo="MOV-000001", produto_id=_demo_id("pro1"), tipo="ENTRADA",
              quantidade=Decimal(20), custo_unitario_cents=5000, local_id=_demo_id("loc1"),
              data_hora="2026-12-02T10:00:00", referencia_tipo="COMPRA",
              compra_id=_demo_id("com1"), observacao="DEMO - removivel."),
            D("mov2", codigo="MOV-000002", produto_id=_demo_id("pro2"), tipo="ENTRADA",
              quantidade=Decimal(10), custo_unitario_cents=2500, local_id=_demo_id("loc1"),
              data_hora="2026-12-02T10:30:00", observacao="DEMO - removivel."),
        ],
        "ORCAMENTOS": [D("orc1", codigo="ORC-000001", cliente_id=_demo_id("cli1"),
                         vendedor_id=_demo_id("eq1"), data_emissao="2026-12-05",
                         data_validade="2026-12-20", versao=1, status="APROVADO",
                         condicoes="DEMO - pagamento 30 dias.", desconto_cents=0,
                         frete_cents=0, observacoes="DEMO - removivel.")],
        "ITENS_ORCAMENTO": [D("ior1", codigo="IOR-000001", orcamento_id=_demo_id("orc1"),
                              produto_id=_demo_id("pro1"),
                              descricao_snapshot="Produto Demo A",
                              quantidade=Decimal(2), unidade="UN",
                              preco_unitario_cents=9900, custo_unitario_cents=5500)],
        "VENDAS": [D("ven1", codigo="VEN-000001", cliente_id=_demo_id("cli1"),
                     vendedor_id=_demo_id("eq1"), data="2026-12-06", status="FATURADA",
                     canal="INDICACAO", desconto_cents=500, frete_cents=0,
                     forma_pagamento="Boleto demo", numero_parcelas=2,
                     observacoes="DEMO - removivel.")],
        "ITENS_VENDA": [
            D("ivn1", codigo="IVN-000001", venda_id=_demo_id("ven1"),
              produto_id=_demo_id("pro1"), descricao_snapshot="Produto Demo A",
              quantidade=Decimal(2), unidade="UN", preco_unitario_cents=9900,
              custo_unitario_cents=5500),
            D("ivn2", codigo="IVN-000002", venda_id=_demo_id("ven1"),
              servico_id=_demo_id("ser1"), descricao_snapshot="Servico Demo de Instalacao",
              quantidade=Decimal(1), unidade="UN", preco_unitario_cents=19900,
              custo_unitario_cents=10500),
        ],
        "TITULOS_FINANCEIROS": [
            D("tit1", codigo="TIT-000001", tipo="RECEBER", descricao="Venda demo parcela 1/2",
              cliente_id=_demo_id("cli1"), venda_id=_demo_id("ven1"),
              categoria_id=_demo_id("cfi1"), conta_id=_demo_id("cta2"),
              valor_total_cents=19600, valor_liquido_cents=19600,
              data_emissao="2026-12-06", data_vencimento="2027-01-05",
              data_competencia="2026-12-06", status="PARCIAL",
              numero_parcela=1, total_parcelas=2, observacoes="DEMO - removivel."),
            D("tit2", codigo="TIT-000002", tipo="PAGAR", descricao="Compra demo fornecedor",
              fornecedor_id=_demo_id("for1"), compra_id=_demo_id("com1"),
              categoria_id=_demo_id("cfi2"), conta_id=_demo_id("cta2"),
              valor_total_cents=101000, valor_liquido_cents=101000,
              data_emissao="2026-12-02", data_vencimento="2026-12-15",
              data_competencia="2026-12-02", status="ABERTO",
              numero_parcela=1, total_parcelas=1, observacoes="DEMO - removivel."),
        ],
        "LIQUIDACOES_FINANCEIRAS": [
            D("liq1", codigo="LIQ-000001", titulo_id=_demo_id("tit1"), conta_id=_demo_id("cta2"),
              data_liquidacao="2026-12-10", data_caixa="2026-12-10",
              valor_pago_cents=9600, forma_pagamento="Pix demo",
              observacoes="DEMO - liquidacao parcial removivel."),
        ],
        "TRANSFERENCIAS": [D("trf1", codigo="TRF-000001", conta_origem_id=_demo_id("cta2"),
                             conta_destino_id=_demo_id("cta1"), valor_cents=50000,
                             data="2026-12-10", data_caixa="2026-12-10",
                             descricao="DEMO - transferencia interna (sem efeito no resultado).",
                             efeito_resultado=False)],
        "OPORTUNIDADES": [D("opp1", codigo="OPP-000001", titulo="Oportunidade demo - comercio",
                            cliente_id=_demo_id("cli1"), contato_id=_demo_id("con1"),
                            etapa="NEGOCIACAO", valor_estimado_cents=5000000,
                            probabilidade_pct=Decimal(50), data_abertura="2026-12-03",
                            data_previsao_fechamento="2026-12-28",
                            responsavel_id=_demo_id("eq1"), origem="INDICACAO",
                            proxima_acao="Enviar proposta revisada (demo).",
                            observacoes="DEMO - removivel.")],
        "LEADS": [D("lea1", codigo="LEA-000001", nome="Lead Demo", empresa="Empresa Lead Demo",
                    email="lead@demo.example", telefone="11999990009", origem="SITE",
                    status="EM_CONTATO", responsavel_id=_demo_id("eq1"),
                    necessidade="DEMO - quer proposta comercial.", observacoes="DEMO.")],
        "TAREFAS": [D("tar1", codigo="TAR-000001", titulo="Tarefa demo - ligar para cliente",
                      descricao="DEMO - removivel.", status="PENDENTE",
                      prioridade="ALTA", responsavel_id=_demo_id("eq1"),
                      cliente_id=_demo_id("cli1"), data_vencimento="2026-12-20",
                      recorrencia="UNICA")],
        "AGENDAMENTOS": [D("age1", codigo="AGE-000001", titulo="Instalacao demo",
                           cliente_id=_demo_id("cli1"), servico_id=_demo_id("ser1"),
                           profissional_id=_demo_id("eq2"), local="Cliente (demo)",
                           data_inicio="2026-12-18T09:00:00", duracao_minutos=120,
                           valor_cents=19900, sinal_cents=5000, status="CONFIRMADO",
                           observacoes="DEMO - removivel.")],
        "INTERACOES": [D("int1", codigo="INT-000001", tipo="REUNIAO",
                         cliente_id=_demo_id("cli1"), contato_id=_demo_id("con1"),
                         oportunidade_id=_demo_id("opp1"), responsavel_id=_demo_id("eq1"),
                         data_hora="2026-12-04T14:00:00",
                         resumo="Reuniao demo: apresentou escopo.",
                         proxima_acao="Enviar proposta (demo).")],
        "REGRAS_COMISSAO": [D("rcf1", codigo="RCF-000001", nome="Comissao demo 5%",
                              tipo="PERCENTUAL_VENDA", valor_pct=Decimal(5),
                              equipe_id=_demo_id("eq1"))],
        "METAS": [D("met1", codigo="MET-000001", titulo="Meta demo - faturamento dezembro",
                    indicador="faturamento_cents", valor_alvo=Decimal(10000000),
                    unidade="centavos", data_inicio="2026-12-01", data_fim="2026-12-31",
                    responsavel_id=_demo_id("eq1"), status="ATIVO")],
        "PROJETOS": [D("prj1", codigo="PRJ-000001", nome="Projeto demo - implantacao",
                       cliente_id=_demo_id("cli1"), responsavel_id=_demo_id("eq2"),
                       status="EM_ANDAMENTO", data_inicio="2026-12-01",
                       data_fim_prevista="2026-12-30", orcamento_cents=5000000,
                       escopo="DEMO - escopo ficticio removivel.")],
        "TEMPLATES": [D("tmp1", codigo="TMP-000001", nome="Gestao administrativa geral (demo)",
                        descricao="DEMO - template demonstrativo original Korvetlia.",
                        finalidade="Rotinas administrativas.", categoria="Administrativo",
                        complexidade="BASICA", formato="ODS", versao="1.0.0",
                        licenca="PROPRIETARIA-KORVETLIA", status="ATIVO",
                        observacoes="DEMO - removivel.")],
        "TEMPLATE_CAMPOS": [D("tmc1", codigo="TMC-000001", template_id=_demo_id("tmp1"),
                              nome_campo="responsavel", rotulo="Responsavel",
                              tipo="TEXTO_CURTO", obrigatorio=True, ordem=1)],
        "KITS": [D("kit1", codigo="KIT-000001", nome="Kit prestacao de servicos (demo)",
                   descricao="DEMO - fluxo: solicitacao -> cliente -> briefing -> orcamento -> checklist -> OS -> qualidade -> entrega -> pos-venda.",
                   categoria="SERVICOS", objetivo="DEMO - executavel de servicos.",
                   versao="1.0.0", licenca="PROPRIETARIA-KORVETLIA", status="ATIVO")],
        "CHECKLIST_MODELOS": [D("chm1", codigo="CHM-000001",
                                nome="Checklist preparacao de servico (demo)",
                                categoria="SERVICOS", versao="1.0.0", status="ATIVO")],
        "CHECKLIST_MODELO_ITENS": [
            D("chi1", codigo="CHI-000001", modelo_id=_demo_id("chm1"),
              titulo="Confirmar materiais (demo)", obrigatorio=True, ordem=1),
            D("chi2", codigo="CHI-000002", modelo_id=_demo_id("chm1"),
              titulo="Confirmar agendamento (demo)", obrigatorio=True, ordem=2),
        ],
        "POPS": [D("pop1", codigo="POP-000001", nome="POP execucao de servico (demo)",
                   categoria="SERVICOS", objetivo="DEMO - procedimento operacional.",
                   versao="1.0.0", status="ATIVO")],
        "POP_ETAPAS": [D("poe1", codigo="POE-000001", pop_id=_demo_id("pop1"),
                         tipo="EXECUCAO", titulo="Executar (demo)",
                         instrucoes="DEMO - instrucao ficticia.", ordem=1)],
        "DOCUMENTOS_MODELOS": [D("doc1", codigo="DOC-000001",
                                 nome="Proposta comercial (demo)", tipo="PROPOSTA",
                                 categoria="Comercial",
                                 corpo_template="DEMO {{cliente}} - {{descricao}} - {{valor}}",
                                 versao="1.0.0", status="ATIVO")],
        "MENSAGENS_MODELOS": [D("msg1", codigo="MSG-000001", nome="Confirmacao demo",
                                tipo="CONFIRMACAO", canal_sugerido="WHATSAPP",
                                texto_template="DEMO Ola {{nome}}, confirmamos {{item}}.",
                                status="ATIVO")],
        "ROTEIROS_MODELOS": [D("rot1", codigo="ROT-000001", nome="Primeiro contato (demo)",
                               tipo="PRIMEIRO_CONTATO",
                               roteiro_texto="DEMO - roteiro ficticio de primeiro contato.",
                               status="ATIVO")],
        "DICIONARIO_DE_DADOS": [],
    }
    return data.get(entity, [])


def _col_letter(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _style_header(cell):
    from openpyxl.styles import Alignment, Font, PatternFill
    cell.font = Font(bold=True, color="FFFFFF", size=10)
    cell.fill = PatternFill("solid", fgColor=GRAPHITE)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _enum_validation(values):
    joined = ",".join(values)
    if len(joined) > 240:
        return None
    return f'"{joined}"'


def build_workbook(dest_xlsx, *, rows_provider=None, include_demo=True, logo_path=None):
    """Constroi o XLSX universal. rows_provider(entity)->rows sobrescreve o demo."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    thin = Side(style="thin", color="D0D4DA")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def rows_for(entity):
        if rows_provider is not None:
            return rows_provider(entity)
        return demo_rows(entity) if include_demo else []

    # ---- INICIO ----
    ws = wb.active
    ws.title = "INICIO"
    ws.sheet_properties.tabColor = GRAPHITE
    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 56
    title_font = Font(bold=True, size=18, color=GRAPHITE)
    ws["A1"] = "KORVETLIA SUITE — Planilha Universal"
    ws["A1"].font = title_font
    ws["A2"] = ("Sistema empresarial proprietário: CRM + ERP + templates + kits. "
                "Offline, sem macros. Abra ASSISTENTE_CONFIG para começar.")
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[2].height = 30
    if logo_path and Path(logo_path).exists():
        try:
            from openpyxl.drawing.image import Image as XLImage
            img = XLImage(str(logo_path))
            img.width, img.height = 180, 180
            ws.add_image(img, "A4")
        except Exception:
            pass
    legend = [
        ("Como navegar", "Use os links abaixo (navegação interna, sem macros)."),
        ("Celulas amarelo-claro", "Editaveis pelo usuario."),
        ("Celulas cinza-azuladas", "Formulas — nao editar (podem ser protegidas)."),
        ("Valores *_cents", "Centavos inteiros, identicos ao banco SQLite. Nas visoes, /100."),
        ("Dados DEMO", "Ficticios e removiveis (linhas com DEMO nas observacoes)."),
        ("Formatos", "ODS = nativo; XLSX = interoperabilidade. Sem VBA/macros."),
        ("Limites honestos", "Sem envio automatico, sem assinatura digital, sem sincronizacao."),
    ]
    r = 14
    for label, text in legend:
        ws.cell(row=r, column=1, value=label).font = Font(bold=True)
        c = ws.cell(row=r, column=3, value=text)
        c.alignment = Alignment(wrap_text=True)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Navegacao").font = Font(bold=True, size=13)
    r += 1
    for sheet in VISIBLE_SHEETS[1:]:
        c = ws.cell(row=r, column=1)
        c.value = f'=HYPERLINK("#\'{sheet}\'!A1","{sheet}")'
        c.font = Font(color="1F4E79", underline="single")
        r += 1
    ws.freeze_panes = "A3"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1

    # ---- tabelas tecnicas ----
    tech_sheets = {}
    for entity in schema_def.ENTITIES:
        cols = entity_columns(entity)
        sh = wb.create_sheet(entity)
        sh.sheet_properties.tabColor = ACCENT
        for j, col in enumerate(cols, 1):
            cell = sh.cell(row=1, column=j, value=col["name"])
            _style_header(cell)
            width = 16
            if col["name"] in ("id", "cliente_id", "produto_id", "venda_id", "conta_id"):
                width = 38
            elif col["type"] in ("longtext",):
                width = 42
            elif col["name"] in ("nome", "titulo", "descricao"):
                width = 30
            sh.column_dimensions[get_column_letter(j)].width = width
        rows = rows_for(entity)
        for i, row in enumerate(rows, 2):
            for j, col in enumerate(cols, 1):
                v = row.get(col["name"])
                if isinstance(v, Decimal):
                    v = float(v) if col["type"] not in ("money_cents",) else int(v)
                if col["type"] == "bool" and v is not None:
                    v = "SIM" if v else "NAO"
                if col["type"].startswith("fk:") and v:
                    v = str(v)
                cell = sh.cell(row=i, column=j, value=v)
                cell.border = border
                if col["type"] == "money_cents":
                    cell.number_format = '#,##0'
                elif col["name"] in ("quantidade", "estoque_minimo", "estoque_maximo"):
                    cell.number_format = '0.00'
            sh.row_dimensions[i].height = 15
        # validacoes de enum (listas curtas)
        for j, col in enumerate(cols, 1):
            if col["type"].startswith("enum:"):
                enum_name = col["type"][5:]
                formula = _enum_validation(schema_def.ENUMS[enum_name])
                if formula:
                    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
                    dv.error = "Escolha um valor da lista."
                    dv.errorTitle = "Valor invalido"
                    sh.add_data_validation(dv)
                    dv.add(f"{get_column_letter(j)}2:{get_column_letter(j)}1000")
        # colunas calculadas de apoio (documentadas): itens -> valor do item
        if entity in ("ITENS_VENDA", "ITENS_ORCAMENTO"):
            names = [c["name"] for c in cols]
            qcol = names.index("quantidade") + 1
            pcol = names.index("preco_unitario_cents") + 1
            dcol = names.index("desconto_item_cents") + 1 if "desconto_item_cents" in names else None
            vcol = len(cols) + 1
            hdr = sh.cell(row=1, column=vcol, value="valor_item_cents (formula)")
            _style_header(hdr)
            sh.column_dimensions[get_column_letter(vcol)].width = 18
            last = max(2, 1 + len(rows))
            for i in range(2, last + 300):
                cell = sh.cell(row=i, column=vcol)
                if dcol:
                    cell.value = (f"=ROUND({get_column_letter(qcol)}{i}*"
                                  f"{get_column_letter(pcol)}{i}-"
                                  f"{get_column_letter(dcol)}{i},0)")
                else:
                    cell.value = (f"=ROUND({get_column_letter(qcol)}{i}*"
                                  f"{get_column_letter(pcol)}{i},0)")
                cell.fill = PatternFill("solid", fgColor=FORMULA_BG)
                cell.number_format = '#,##0'
        sh.freeze_panes = "A2"
        sh.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(2, 1 + len(rows))}"
        sh.sheet_properties.pageSetUpPr.fitToPage = True
        tech_sheets[entity] = sh

    def tech_range(entity, field):
        cols = [c["name"] for c in entity_columns(entity)]
        idx = cols.index(field) + 1
        L = get_column_letter(idx)
        return f"'{entity}'!{L}2:{L}5000"

    def tech_col(entity, field):
        cols = [c["name"] for c in entity_columns(entity)]
        return get_column_letter(cols.index(field) + 1)

    # ---- abas visiveis funcionais ----
    def view_sheet(name, heading, lines):
        sh = wb.create_sheet(name, 1 + VISIBLE_SHEETS.index(name))
        sh.sheet_properties.tabColor = SILVER
        sh.column_dimensions["A"].width = 44
        sh.column_dimensions["B"].width = 24
        sh.column_dimensions["C"].width = 60
        sh["A1"] = heading
        sh["A1"].font = Font(bold=True, size=14, color=GRAPHITE)
        c = sh["A2"]
        c.value = '=HYPERLINK("#\'INICIO\'!A1","← Voltar ao INICIO")'
        c.font = Font(color="1F4E79", underline="single")
        row = 4
        for label, formula, note in lines:
            sh.cell(row=row, column=1, value=label).font = Font(bold=True)
            cell = sh.cell(row=row, column=2, value=formula)
            cell.fill = PatternFill("solid", fgColor=FORMULA_BG)
            cell.border = border
            ncell = sh.cell(row=row, column=3, value=note)
            ncell.alignment = Alignment(wrap_text=True)
            sh.row_dimensions[row].height = 30
            row += 1
        sh.freeze_panes = "A3"
        sh.sheet_properties.pageSetUpPr.fitToPage = True
        sh.print_title_rows = "1:2"
        return sh

    R = tech_range
    view_sheet("ASSISTENTE_CONFIG", "Assistente de configuracao",
               [("Empresa (nome)", f"={R('EMPRESA_CONFIG','nome_empresa')}",
                 "Vem de EMPRESA_CONFIG. Edite la."),
                ("Modo avancado (SIM/NAO)", f"={R('EMPRESA_CONFIG','modo_avancado')}",
                 "Liga opcoes avancadas nas instrucoes.")])
    view_sheet("DASHBOARD", "Dashboard — indicadores (formulas sobre as tabelas tecnicas)", [
        ("Total de clientes ativos", f"=COUNTIF({R('CLIENTES','status')},\"ATIVO\")", "COUNTIF em CLIENTES.status."),
        ("Leads novos", f"=COUNTIF({R('LEADS','status')},\"NOVO\")", "COUNTIF."),
        ("Oportunidades abertas", f"=COUNTIF({R('OPORTUNIDADES','etapa')},\"<>GANHO\")", "Exclui ganhos; refine na CRM_PIPELINE."),
        ("Pipeline estimado (R$)", f"=SUMIF({R('OPORTUNIDADES','etapa')},\"<>PERDIDO\",{R('OPORTUNIDADES','valor_estimado_cents')})/100", "Soma valor_estimado_cents/100 (sem ponderacao)."),
        ("Faturamento itens venda (R$)", f"=SUM('ITENS_VENDA'!{get_column_letter(len(entity_columns('ITENS_VENDA'))+1)}2:{get_column_letter(len(entity_columns('ITENS_VENDA'))+1)}5000)/100", "Soma valor_item_cents (formula) dos itens."),
        ("Vendas faturadas", f"=COUNTIF({R('VENDAS','status')},\"FATURADA\")", "COUNTIF."),
        ("A receber em aberto (R$)", f"=SUMIFS({R('TITULOS_FINANCEIROS','valor_liquido_cents')},{R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\",{R('TITULOS_FINANCEIROS','status')},\"ABERTO\")/100 + SUMIFS({R('TITULOS_FINANCEIROS','valor_liquido_cents')},{R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\",{R('TITULOS_FINANCEIROS','status')},\"PARCIAL\")/100", "Titulos RECEBER abertos/parciais (liquido)."),
        ("A pagar em aberto (R$)", f"=SUMIFS({R('TITULOS_FINANCEIROS','valor_liquido_cents')},{R('TITULOS_FINANCEIROS','tipo')},\"PAGAR\",{R('TITULOS_FINANCEIROS','status')},\"ABERTO\")/100 + SUMIFS({R('TITULOS_FINANCEIROS','valor_liquido_cents')},{R('TITULOS_FINANCEIROS','tipo')},\"PAGAR\",{R('TITULOS_FINANCEIROS','status')},\"PARCIAL\")/100", "Titulos PAGAR abertos/parciais."),
        ("Tarefas pendentes", f"=COUNTIF({R('TAREFAS','status')},\"PENDENTE\")", "COUNTIF."),
    ])
    view_sheet("CENTRAL_ALERTAS", "Central de alertas (por formulas/filtros)", [
        ("Produtos com estoque ate o minimo", f"=COUNTIF({R('PRODUTOS','estoque_minimo')},\">0\")", "Refine cruzando com ESTOQUE_RESUMO (saldo calculado)."),
        ("Titulos a pagar abertos", f"=COUNTIFS({R('TITULOS_FINANCEIROS','tipo')},\"PAGAR\",{R('TITULOS_FINANCEIROS','status')},\"ABERTO\")", "COUNTIFS."),
        ("Orcamentos vencendo (status ENVIADO)", f"=COUNTIF({R('ORCAMENTOS','status')},\"ENVIADO\")", "Verifique data_validade manualmente."),
        ("Sem envio externo", "\"—\"", "Alertas funcionam apenas dentro da planilha (sem notificacoes)."),
    ])
    view_sheet("PESQUISA_GLOBAL", "Pesquisa global (INDEX/MATCH sobre tabelas tecnicas)", [
        ("Buscar cliente por codigo (B5)", "=IFERROR(INDEX(CLIENTES!C:C,MATCH($B$5,CLIENTES!B:B,0)),\"Nao localizado\")",
         "Digite CLI-000001 em B5. MATCH/INDEX sem macros."),
    ])
    pg = wb["PESQUISA_GLOBAL"]
    pg["A5"] = "Codigo do cliente:"; pg["B5"] = "CLI-000001"
    pg["B5"].fill = PatternFill("solid", fgColor=INPUT_BG)
    view_sheet("CRM_PIPELINE", "CRM — pipeline comercial", [
        ("Oportunidades em negociacao", f"=COUNTIF({R('OPORTUNIDADES','etapa')},\"NEGOCIACAO\")", "Filtre OPORTUNIDADES por etapa."),
        ("Valor em negociacao (R$)", f"=SUMIF({R('OPORTUNIDADES','etapa')},\"NEGOCIACAO\",{R('OPORTUNIDADES','valor_estimado_cents')})/100", "SUMIF/100."),
        ("Leads qualificados", f"=COUNTIF({R('LEADS','status')},\"QUALIFICADO\")", "COUNTIF."),
    ])
    view_sheet("FICHA_CLIENTE", "Ficha do cliente (resumo)", [
        ("Clientes cadastrados", f"=COUNTA({R('CLIENTES','nome')})", "COUNTA de nomes (inclui DEMO)."),
        ("Clientes VIP", f"=COUNTIF({R('CLIENTES','status')},\"VIP\")", "COUNTIF."),
        ("Contatos", f"=COUNTA({R('CONTATOS','nome')})", "COUNTA."),
    ])
    view_sheet("VENDAS_ORCAMENTOS", "Vendas e orcamentos", [
        ("Orcamentos aprovados", f"=COUNTIF({R('ORCAMENTOS','status')},\"APROVADO\")", "COUNTIF."),
        ("Vendas confirmadas+faturadas", f"=COUNTIF({R('VENDAS','status')},\"CONFIRMADA\")+COUNTIF({R('VENDAS','status')},\"FATURADA\")", "Soma de COUNTIF."),
        ("Valor dos itens vendidos (R$)", f"=SUM('ITENS_VENDA'!{get_column_letter(len(entity_columns('ITENS_VENDA'))+1)}2:{get_column_letter(len(entity_columns('ITENS_VENDA'))+1)}5000)/100", "Coluna formula valor_item_cents."),
    ])
    fin_resumo = view_sheet("FINANCEIRO_RESUMO", "Financeiro — resumo gerencial (DRE simplificado)", [
        ("Receitas de titulos (R$, liquido)", f"=SUMIF({R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\",{R('TITULOS_FINANCEIROS','valor_liquido_cents')})/100", "Competencia (titulos), nao caixa."),
        ("Despesas de titulos (R$, liquido)", f"=SUMIF({R('TITULOS_FINANCEIROS','tipo')},\"PAGAR\",{R('TITULOS_FINANCEIROS','valor_liquido_cents')})/100", "Competencia."),
        ("Liquidado recebido (R$, caixa)", f"=SUMIF({R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\",{R('TITULOS_FINANCEIROS','valor_liquido_cents')})/100", "Refine por LIQUIDACOES.data_caixa na FLUXO_CAIXA_VIEW."),
        ("Transferencias internas (R$)", f"=SUM({R('TRANSFERENCIAS','valor_cents')})/100", "NAO somar como receita/despesa."),
    ])
    # Inadimplencia com data de referencia editavel (sem funcao volatil TODAY).
    fin_resumo.cell(row=9, column=1, value="Data de referencia (inadimplencia)").font = Font(bold=True)
    ref_cell = fin_resumo.cell(row=9, column=2, value="2026-12-15")
    ref_cell.fill = PatternFill("solid", fgColor=INPUT_BG)
    ref_cell.border = border
    fin_resumo.cell(row=9, column=3, value="Edite (AAAA-MM-DD). Celula amarela = entrada.").alignment = Alignment(wrap_text=True)
    fin_resumo.cell(row=10, column=1, value="Titulos RECEBER vencidos em aberto (qtd)").font = Font(bold=True)
    inad_cell = fin_resumo.cell(row=10, column=2,
        value=(f"=COUNTIFS({R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\","
               f"{R('TITULOS_FINANCEIROS','status')},\"ABERTO\","
               f"{R('TITULOS_FINANCEIROS','data_vencimento')},\"<\"&$B$9)"
               f"+COUNTIFS({R('TITULOS_FINANCEIROS','tipo')},\"RECEBER\","
               f"{R('TITULOS_FINANCEIROS','status')},\"PARCIAL\","
               f"{R('TITULOS_FINANCEIROS','data_vencimento')},\"<\"&$B$9)"))
    inad_cell.fill = PatternFill("solid", fgColor=FORMULA_BG)
    inad_cell.border = border
    fin_resumo.cell(row=10, column=3, value="COUNTIFS vencidos ABERTO+PARCIAL ate a data de referencia (B9).").alignment = Alignment(wrap_text=True)
    view_sheet("FLUXO_CAIXA_VIEW", "Fluxo de caixa (liquidacoes por data de caixa)", [
        ("Total liquidado (R$)", f"=SUM({R('LIQUIDACOES_FINANCEIRAS','valor_pago_cents')})/100", "Soma de LIQUIDACOES (caixa)."),
        ("Liquidacoes registradas", f"=COUNTA({R('LIQUIDACOES_FINANCEIRAS','data_caixa')})", "COUNTA."),
    ])
    view_sheet("ESTOQUE_RESUMO", "Estoque — resumo por movimentacoes", [
        ("Entradas (qtd)", f"=SUMIF({R('MOVIMENTACOES_ESTOQUE','tipo')},\"ENTRADA\",{R('MOVIMENTACOES_ESTOQUE','quantidade')})", "Soma entradas."),
        ("Saidas (qtd)", f"=SUMIF({R('MOVIMENTACOES_ESTOQUE','tipo')},\"SAIDA\",{R('MOVIMENTACOES_ESTOQUE','quantidade')})", "Soma saidas."),
        ("Saldo geral aprox. (qtd)", f"=SUMIF({R('MOVIMENTACOES_ESTOQUE','tipo')},\"ENTRADA\",{R('MOVIMENTACOES_ESTOQUE','quantidade')})-SUMIF({R('MOVIMENTACOES_ESTOQUE','tipo')},\"SAIDA\",{R('MOVIMENTACOES_ESTOQUE','quantidade')})", "Entradas - saidas (todas as ligacoes)."),
        ("Produtos abaixo do minimo (contagem de minimos>0)", f"=COUNTIF({R('PRODUTOS','estoque_minimo')},\">0\")", "Cruze com saldos por produto nas tabelas tecnicas."),
    ])
    view_sheet("AGENDA_VIEW", "Agenda", [
        ("Agendamentos confirmados", f"=COUNTIF({R('AGENDAMENTOS','status')},\"CONFIRMADO\")", "COUNTIF."),
        ("Agendamentos (total)", f"=COUNTA({R('AGENDAMENTOS','titulo')})", "COUNTA."),
    ])
    # CALCULADORAS (celulas de entrada vivas)
    calc = view_sheet("CALCULADORAS", "Calculadoras (edite as celulas amarelas abaixo, linhas 12+)", [
        ("Preco por margem: custo/(1-margem%)", "=IF(B13>=100,\"margem<100\",B12/(1-B13/100))", "Entradas B12=custo, B13=margem% (edite abaixo)."),
        ("Markup: preco/custo", "=IF(B15=0,\"custo=0\",(B14-B15)/B15*100)", "B14=preco, B15=custo total."),
        ("Ponto de equilibrio (unid.)", "=IF((B17-B18)<=0,\"MC<=0\",B16/(B17-B18))", "B16=fixos, B17=preco unit., B18=custo var."),
        ("Ticket medio", "=IF(B20=0,\"vendas=0\",B19/B20)", "B19=receita, B20=n. vendas."),
        ("Conversao %", "=IF(B22=0,\"total=0\",B21/B22*100)", "B21=ganhas, B22=total opp."),
        ("ROI %", "=IF(B24=0,\"inv=0\",(B23-B24)/B24*100)", "B23=receita camp., B24=investimento."),
    ])
    calc.cell(row=11, column=1, value="ENTRADAS (edite somente as amarelas)").font = Font(bold=True)
    inputs = [("Custo p/ preco-margem (demo)", 55.00), ("Margem % alvo", 40),
              ("Preco venda", 99.00), ("Custo total", 55.00),
              ("Custos fixos", 10000), ("Preco unit.", 99.00),
              ("Custo var. unit.", 55.00), ("Receita (ticket medio)", 50000),
              ("N. vendas", 120), ("Ganhas", 18), ("Total opp.", 40),
              ("Receita camp. (ROI)", 30000), ("Investimento", 10000)]
    for i, (label, val) in enumerate(inputs):
        r_ = 12 + i
        calc.cell(row=r_, column=1, value=label).border = border
        c = calc.cell(row=r_, column=2, value=val)
        c.border = border
        c.fill = PatternFill("solid", fgColor=INPUT_BG)
        if isinstance(val, float):
            c.number_format = '#,##0.00'
    # views informativas com contagens reais
    for name, entity, label in [
        ("TEMPLATES_CENTRAL", "TEMPLATES", "Templates cadastrados"),
        ("KITS_CENTRAL", "KITS", "Kits cadastrados"),
        ("FORMULARIOS_CENTRAL", "FORMULARIOS_MODELOS", "Formularios modelo"),
        ("CHECKLISTS_CENTRAL", "CHECKLIST_MODELOS", "Checklists modelo"),
        ("POPS_CENTRAL", "POPS", "POPs"),
        ("DOCUMENTOS_CENTRAL", "DOCUMENTOS_MODELOS", "Modelos de documento"),
        ("MANUAIS_TREINAMENTOS", "MANUAIS", "Manuais"),
    ]:
        nc = entity_columns(entity)
        name_col = "nome"
        view_sheet(name, name,
                   [(label, f"=COUNTA({R(entity, name_col)})",
                     "Contagem na tabela tecnica correspondente."),
                    ("Ativos", f"=COUNTIF({R(entity, 'status')},\"ATIVO\")" if any(c['name']=='status' for c in nc) else "\"—\"",
                     "COUNTIF status ATIVO (quando aplicavel).")])
    view_sheet("TEMPLATE_CONFIG", "Configuracao de template/instancia", [
        ("Instancias", f"=COUNTA({R('TEMPLATE_INSTANCIAS','nome')})", "COUNTA."),
        ("Campos definidos", f"=COUNTA({R('TEMPLATE_CAMPOS','rotulo')})", "COUNTA."),
    ])
    view_sheet("KIT_EXECUCAO", "Execucao de kits", [
        ("Execucoes em andamento", f"=COUNTIF({R('KIT_EXECUCOES','status')},\"EM_ANDAMENTO\")", "COUNTIF."),
        ("Execucoes concluidas", f"=COUNTIF({R('KIT_EXECUCOES','status')},\"CONCLUIDO\")", "COUNTIF."),
    ])
    view_sheet("BRIEFINGS_ROTEIROS", "Briefings e roteiros", [
        ("Briefings", f"=COUNTA({R('BRIEFINGS','titulo')})", "COUNTA."),
        ("Roteiros", f"=COUNTA({R('ROTEIROS_MODELOS','nome')})", "COUNTA."),
    ])
    view_sheet("PROJETOS_TAREFAS", "Projetos e tarefas", [
        ("Projetos", f"=COUNTA({R('PROJETOS','nome')})", "COUNTA."),
        ("Tarefas concluidas", f"=COUNTIF({R('TAREFAS','status')},\"CONCLUIDA\")", "COUNTIF."),
    ])
    view_sheet("METAS_PLANEJAMENTO", "Metas e planejamento", [
        ("Metas ativas", f"=COUNTIF({R('METAS','status')},\"ATIVO\")", "COUNTIF."),
        ("Campanhas ativas", f"=COUNTIF({R('CAMPANHAS','status')},\"ATIVA\")", "COUNTIF."),
    ])
    view_sheet("RELATORIOS", "Relatorios gerenciais", [
        ("Usuarios: tabelas tecnicas", "\"78 entidades\"", "Use filtros nas tabelas tecnicas; imprima as visoes."),
        ("Exportacao", "\"Via aplicativo (CSV/JSON/XLSX/ZIP) ou LibreOffice\"", "Sem macros."),
    ])
    view_sheet("CONFIGURACOES", "Configuracoes", [
        ("Empresa", f"={R('EMPRESA_CONFIG','nome_empresa')}", "EMPRESA_CONFIG."),
        ("Moeda padrao", f"={R('EMPRESA_CONFIG','moeda_padrao')}", "ISO 4217."),
        ("Idioma", f"={R('EMPRESA_CONFIG','idioma_padrao')}", "BCP-47."),
    ])
    ajuda = view_sheet("AJUDA", "Ajuda — como usar e limites", [
        ("Primeiro uso", "\"1) ASSISTENTE_CONFIG; 2) apague DEMO se quiser; 3) cadastre nas tabelas tecnicas.\"", "Sem macros: tudo por formulas/listas."),
        ("Seguranca", "\"Planilha nao envia dados; nao use servicos de nuvem com o banco do app.\"", "Ver docs."),
        ("Formulas permitidas", "\"SUM, IF, COUNTIF, SUMIF(S), COUNTIFS, AVERAGE, INDEX, MATCH, ROUND, IFERROR.\"", "Sem XLOOKUP/FILTER/LET/LAMBDA."),
        ("Suporte", "\"docs/ no repositorio privado; diagnostico somente por acao do usuario.\"", "Sem telemetria."),
    ])
    ajuda.column_dimensions["A"].width = 30

    # ordem final: visiveis (28) depois tecnicas — ja criadas visiveis apos INICIO por indice;
    # tecnicas foram criadas antes das visiveis: mover tecnicas para o fim preservando ordem.
    wb._sheets.sort(key=lambda s: (
        VISIBLE_SHEETS.index(s.title) if s.title in VISIBLE_SHEETS else 100,
        list(schema_def.ENTITIES).index(s.title) if s.title in schema_def.ENTITIES else 0))
    wb.active = wb["INICIO"]

    dest = Path(dest_xlsx)
    dest.parent.mkdir(parents=True, exist_ok=True)
    wb.save(dest)
    return dest


def import_workbook_xlsx(path: str | Path):
    """Le tabelas tecnicas do XLSX. Retorna (dados_por_entidade, relatorio).

    Trata a planilha como dado nao confiavel: valida cabecalhos, ignora abas
    de visao e neutraliza formula-injection nos textos.
    """
    from openpyxl import load_workbook

    from app.application.validators import neutralize_formula_injection

    wb = load_workbook(str(path), read_only=True, data_only=False)
    data, report = {}, {"arquivo": str(path), "abas_lidas": [], "erros": []}
    for entity in schema_def.ENTITIES:
        if entity not in wb.sheetnames:
            report["erros"].append(f"Aba tecnica ausente: {entity}")
            data[entity] = []
            continue
        ws = wb[entity]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            data[entity] = []
            continue
        header = [str(h) if h is not None else "" for h in rows[0]]
        cols = [c["name"] for c in entity_columns(entity)]
        if header[:len(cols)] != cols:
            report["erros"].append(f"Cabecalho divergente em {entity}: esperado {cols[:3]}...")
            data[entity] = []
            continue
        parsed = []
        for raw in rows[1:]:
            if raw is None or all(v is None for v in raw):
                continue
            if not raw[0]:
                continue  # ignora linhas so com celulas de formula de apoio
            rec = {}
            for j, name in enumerate(cols):
                v = raw[j] if j < len(raw) else None
                if isinstance(v, str):
                    v = neutralize_formula_injection(v)
                rec[name] = v
            parsed.append(rec)
        data[entity] = parsed
        report["abas_lidas"].append(entity)
    wb.close()
    return data, report


def export_entity_csv(db, entity: str, dest: str | Path):
    cols = [c["name"] for c in entity_columns(entity)]
    rows = db.list(entity, include_archived=True, limit=1000000)
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            out = {}
            for c in cols:
                v = r.get(c)
                if isinstance(v, bool):
                    v = "SIM" if v else "NAO"
                elif isinstance(v, Decimal):
                    v = str(v)
                elif isinstance(v, str) and v[:1] in ("=", "+", "-", "@"):
                    v = "'" + v
                out[c] = v
            w.writerow(out)
    return dest


def export_database_json(db, dest: str | Path):
    payload = {}
    for entity in schema_def.ENTITIES:
        rows = db.list(entity, include_archived=True, limit=1000000)
        clean = []
        for r in rows:
            clean.append({k: (str(v) if isinstance(v, Decimal) else bool(v) if isinstance(v, bool) else v)
                          for k, v in r.items()})
        payload[entity] = clean
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return dest
