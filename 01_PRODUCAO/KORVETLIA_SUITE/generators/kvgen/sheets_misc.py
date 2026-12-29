"""Planilhas institucionais e de interface: capa, ajuda, licença, intercâmbio e mobile."""
from __future__ import annotations

from pathlib import Path

from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.hyperlink import Hyperlink

from . import styles as S
from .builder import DATA_START, add_internal_link
from .custom_common import (new_custom, merge_set, paint, link_cell, section_bar, note_row, protect)
from .layout import Layout
from .sheets_config import CONFIG_PARAMS

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "branding"
EMPTY_BORDER = Border()
CARD_BORDER = Border(left=Side(style="thin", color=S.C["steel600"]), right=Side(style="thin", color=S.C["steel600"]),
                     top=Side(style="thin", color=S.C["steel600"]), bottom=Side(style="thin", color=S.C["steel600"]))


def build_inicio(wb, layout: Layout) -> None:
    ws = wb.create_sheet("00_INICIO")
    widths = [2, 13, 13, 13, 2, 13, 13, 13, 2, 13, 13, 13]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    max_col = 12
    max_row = 62
    for r in range(1, max_row + 1):
        for c in range(1, max_col + 1):
            ws.cell(r, c).fill = S.FILL["graphite950"]
    ws.row_dimensions[1].height = 12
    for r in range(2, 17):
        ws.row_dimensions[r].height = 17
    ws.row_dimensions[17].height = 6
    # Logo com tipografia (arquivo original redimensionado proporcionalmente)
    logo = XLImage(str(ASSETS / "logo-com-tipografia-520.png"))
    logo.width = 250
    logo.height = 250
    ws.add_image(logo, "B2")
    # Textos institucionais
    merge_set(ws, "F3:L3", "KORVETLIA SUITE", Font(name=S.FONT_NAME, size=30, bold=True, color=S.C["chrome"]),
              align=Alignment(horizontal="left", vertical="center"))
    ws.row_dimensions[3].height = 40
    merge_set(ws, "F5:L5", "GESTÃO EMPRESARIAL INTEGRADA", Font(name=S.FONT_NAME, size=14, bold=True, color=S.C["silver200"]),
              align=Alignment(horizontal="left", vertical="center"))
    merge_set(ws, "F7:L8", "CRM · ERP · BI · FINANCEIRO · COMERCIAL · ESTOQUE · CALCULADORAS",
              Font(name=S.FONT_NAME, size=10, color=S.C["steel300"]), align=Alignment(horizontal="left", vertical="center", wrap_text=True))
    merge_set(ws, "F10:L10", "Software empresarial proprietário baseado em planilhas eletrônicas — Excel (.xlsx) e LibreOffice Calc (.ods)",
              Font(name=S.FONT_NAME, size=9.5, color=S.C["silver200"]), align=Alignment(horizontal="left", vertical="center"))
    merge_set(ws, "F12:L12", "Versão 1.0.0  ·  pt-BR  ·  Offline First  ·  Sem telemetria",
              Font(name=S.FONT_NAME, size=9.5, color=S.C["steel300"]), align=Alignment(horizontal="left", vertical="center"))
    merge_set(ws, "F14:L14", "PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.",
              Font(name=S.FONT_NAME, size=8.5, bold=True, color=S.C["accent"]), align=Alignment(horizontal="left", vertical="center"))

    # KPIs dinâmicos (sem dados fictícios: refletem os registros internos)
    def card(r_label, r_value, c1, c2, label, formula, fmt):
        L1, L2 = get_column_letter(c1), get_column_letter(c2)
        merge_set(ws, f"{L1}{r_label}:{L2}{r_label}", label, Font(name=S.FONT_NAME, size=8, bold=True, color=S.C["steel300"]),
                  fill=S.FILL["graphite800"], align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
        top = merge_set(ws, f"{L1}{r_value}:{L2}{r_value + 1}", layout.fmt("00_INICIO", formula),
                        Font(name=S.FONT_NAME, size=17, bold=True, color=S.C["chrome"]), fill=S.FILL["graphite800"],
                        align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
        top.number_format = S.FMT[fmt]

    ws.row_dimensions[19].height = 18
    ws.row_dimensions[20].height = 18
    ws.row_dimensions[21].height = 18
    ws.row_dimensions[23].height = 18
    ws.row_dimensions[24].height = 18
    ws.row_dimensions[25].height = 18
    cards = [
        (19, 20, 2, 4, "RECEITA LÍQUIDA ANUAL (PEDIDOS FATURADOS)", '=SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ANO},CFG_ANO,{rng:VEN_PEDIDOS.FATURADO},"Sim")', "money"),
        (19, 20, 6, 8, "A RECEBER EM ABERTO", '=SUM({rng:FIN_RECEBER.SALDO})+SUM({rng:FIN_RECEBER_AVULSO.SALDO})', "money"),
        (19, 20, 10, 12, "A PAGAR EM ABERTO", '=SUM({rng:FIN_PAGAR.SALDO})+SUM({rng:FIN_PAGAR_AVULSO.SALDO})', "money"),
        (23, 24, 2, 4, "SALDO DISPONÍVEL (CONTAS)", '=SUM({rng:FIN_SALDOS_CONTAS.SALDO_CALCULADO})', "money"),
        (23, 24, 6, 8, "ITENS EM ESTOQUE CRÍTICO / RUPTURA", '=COUNTIF({rng:EST_SALDOS.STATUS_ESTOQUE},"Crítico")+COUNTIF({rng:EST_SALDOS.STATUS_ESTOQUE},"Ruptura")', "int"),
        (23, 24, 10, 12, "DOCUMENTOS/OBRIGAÇÕES VENCIDOS OU A VENCER", '=COUNTIF({rng:DOC_DOCUMENTOS.SITUACAO_DOC},"Vencido")+COUNTIF({rng:DOC_DOCUMENTOS.SITUACAO_DOC},"A vencer")+COUNTIF({rng:FIS_OBRIGACOES.SITUACAO},"Atrasada")+COUNTIF({rng:FIS_OBRIGACOES.SITUACAO},"A vencer")', "int"),
    ]
    for rl, rv, c1, c2, label, formula, fmt in cards:
        card(rl, rv, c1, c2, label, formula, fmt)

    # Navegação
    merge_set(ws, "B28:L28", "NAVEGAÇÃO RÁPIDA", Font(name=S.FONT_NAME, size=11, bold=True, color=S.C["chrome"]),
              fill=S.FILL["graphite900"], align=Alignment(horizontal="left", vertical="center", indent=1))
    ws.row_dimensions[28].height = 24
    tiles = [
        ("◈  Guia rápido de uso", "00_AJUDA"), ("◈  Dashboard executivo", "DASH_EXECUTIVO"), ("◈  Dashboard financeiro", "DASH_FINANCEIRO"),
        ("◈  CRM — Leads", "CRM_LEADS"), ("◈  CRM — Clientes", "CRM_CLIENTES"), ("◈  CRM — Atividades", "CRM_ATIVIDADES"),
        ("◈  Produtos e serviços", "VEN_PRODUTOS"), ("◈  Pedidos de venda", "VEN_PEDIDOS"), ("◈  Orçamentos", "VEN_ORCAMENTOS"),
        ("◈  Compras", "COM_COMPRAS"), ("◈  Fornecedores", "COM_FORNECEDORES"), ("◈  Estoque — saldos e ABC", "EST_SALDOS"),
        ("◈  Contas a receber", "FIN_RECEBER"), ("◈  Contas a pagar", "FIN_PAGAR"), ("◈  Fluxo de caixa", "FIN_FLUXO"),
        ("◈  Ordens de serviço", "SRV_ORDENS"), ("◈  Ordens de produção", "PRO_ORDENS"), ("◈  Marketing", "MKT_CAMPANHAS"),
        ("◈  Pessoas e equipe", "PES_COLABORADORES"), ("◈  Documentos", "DOC_DOCUMENTOS"), ("◈  Obrigações fiscais", "FIS_OBRIGACOES"),
        ("◈  Central de calculadoras", "CALCULADORAS"), ("◈  Relatórios", "REL_VENDAS"), ("◈  Importar / exportar", "IMP_EXPORT"),
        ("◈  Licença e ativação", "LICENCA"), ("◈  Painel mobile", "MOB_PAINEL"), ("◈  Configurações", "00_CONFIG"),
    ]
    start_row = 29
    for i, (label, target) in enumerate(tiles):
        rr = start_row + i // 3
        col_start = [2, 6, 10][i % 3]
        c1, c2 = col_start, col_start + 2
        rng = f"{get_column_letter(c1)}{rr}:{get_column_letter(c2)}{rr}"
        merge_set(ws, rng, label, Font(name=S.FONT_NAME, size=9.5, color=S.C["chrome"]), fill=S.FILL["graphite800"],
                  align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
        top = ws.cell(rr, col_start)
        top.hyperlink = Hyperlink(ref=top.coordinate, location=f"'{target}'!A1", display=label)
        ws.row_dimensions[rr].height = 22

    bottom = start_row + (len(tiles) + 2) // 3 + 2
    merge_set(ws, f"B{bottom}:L{bottom}", "KORVETLIA SUITE — Gestão Empresarial Integrada",
              Font(name=S.FONT_NAME, size=10, bold=True, color=S.C["chrome"]), align=Alignment(horizontal="center", vertical="center"))
    merge_set(ws, f"B{bottom+1}:L{bottom+1}", "Contato oficial: jonathandebritolabs@gmail.com  ·  PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.",
              Font(name=S.FONT_NAME, size=8.5, color=S.C["steel300"]), align=Alignment(horizontal="center", vertical="center"))
    merge_set(ws, f"B{bottom+2}:L{bottom+2}", "Os dados permanecem no arquivo local. Nenhuma informação é enviada automaticamente. O painel de licença é informativo sem o UOL Agent/adaptadores.",
              Font(name=S.FONT_NAME, size=8, color=S.C["steel400"]), align=Alignment(horizontal="center", vertical="center"))

    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = S.C["graphite900"]
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.protection = S.sheet_protection()


def build_ajuda(wb, layout: Layout) -> None:
    ws = new_custom(wb, "00_AJUDA", "GUIA RÁPIDO E CONVENÇÕES", "Aprenda a operar o Korvetlia Suite em poucos minutos e entenda as convenções visuais.",
                    [4, 30, 30, 30, 30, 30, 4], S.C["steel400"], nav_target="00_INICIO")
    last = 7
    r = 5
    section_bar(ws, r, last, "1. PRIMEIROS PASSOS"); r += 1
    steps = [
        ("1", "Configure a empresa", "Preencha 00_EMPRESAS e 00_FILIAIS. Cadastre centros de custo, categorias financeiras, contas e formas de pagamento em 00_*."),
        ("2", "Ajuste parâmetros", "Em 00_CONFIG, revise DATA_REFERENCIA, juros, multa, comissão, taxas, limites ABC e alíquotas estimadas. Tudo é configurável."),
        ("3", "Cadastre produtos e serviços", "Em VEN_PRODUTOS e VEN_SERVICOS. O custo médio usa compras recebidas; o estoque é calculado em EST_SALDOS."),
        ("4", "Alimente o CRM", "Registre leads em CRM_LEADS, clientes em CRM_CLIENTES e acompanhe o funil em CRM_PIPELINE e as atividades em CRM_ATIVIDADES."),
        ("5", "Opere vendas e compras", "Pedidos: cabeçalho em VEN_PEDIDOS e itens em VEN_ITENS. Compras: COM_COMPRAS (uma linha por produto comprado)."),
        ("6", "Registre financeiro", "Recebimentos em FIN_RECEBIMENTOS e pagamentos em FIN_PAGAMENTOS usando o ID_TITULO. Despesas avulsas em FIN_PAGAR_AVULSO; receitas avulsas em FIN_RECEBER_AVULSO."),
        ("7", "Use dashboards e calculadoras", "DASH_EXECUTIVO e os dashboards especializados respondem aos filtros de período. A central CALCULADORAS traz 45 calculadoras com memória de cálculo."),
        ("8", "Exporte e faça backup", "Use IMP_EXPORT para modelos CSV e a CLI de intercâmbio. Guarde cópias versionadas do arquivo; a planilha não faz backup automático."),
    ]
    for n, title, text in steps:
        ws.cell(r, 2, n).font = Font(name=S.FONT_NAME, size=12, bold=True, color=S.C["graphite700"])
        ws.cell(r, 2).alignment = Alignment(horizontal="center", vertical="center")
        merge_set(ws, f"C{r}:G{r}", f"{title} — {text}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    section_bar(ws, r, last, "2. CONVENÇÃO VISUAL (LEGENDA)"); r += 1
    legend = [
        ("input", "ENTRADA MANUAL", "Células brancas com borda aço: digite ou selecione o valor. Campos obrigatórios ficam amarelos quando vazios."),
        ("formula", "FÓRMULA AUTOMÁTICA", "Células cinza-prata: calculadas pelo sistema. Protegidas contra edição acidental; não digite nelas."),
        ("result", "RESULTADO / DESTAQUE", "Células claras com borda prata e negrito: totais e indicadores principais."),
        ("config", "CONFIGURAÇÃO", "Células cinza claro: parâmetros alteráveis em 00_CONFIG e cadastros."),
        ("alert", "ATENÇÃO / ERRO", "Preenchimento amarelo ou vermelho suave indica pendência, vencimento, vínculo inexistente ou valor inválido."),
    ]
    for kind, label, desc in legend:
        c1 = ws.cell(r, 2, label)
        st = S.KIND_STYLE.get(kind, S.KIND_STYLE["config"])
        c1.fill = S.FILL["alert"] if kind == "alert" else st["fill"]
        c1.font = S.Font(name=S.FONT_NAME, size=9, bold=True, color=S.C["graphite900"])
        c1.border = st["border"]
        c1.alignment = Alignment(horizontal="center", vertical="center")
        merge_set(ws, f"C{r}:G{r}", desc, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 28
        r += 1
    r += 1
    section_bar(ws, r, last, "3. REGRAS DE PREENCHIMENTO E INTEGRIDADE"); r += 1
    rules = [
        "IDs são únicos e definidos por você (ex.: CLI-0001, PED-0001). Nunca use o número da linha como identidade; IDs não mudam ao ordenar ou filtrar.",
        "Preencha sempre a partir da primeira linha vazia. As tabelas já vêm dimensionadas para centenas ou milhares de linhas; não é necessário inserir linhas.",
        "Colunas cinza-prata contêm fórmulas e ficam bloqueadas. Para desbloquear, use Revisão → Desproteger Planilha (sem senha). A proteção é apenas contra edição acidental.",
        "Relações são validadas por cor: um ID estrangeiro inexistente (ex.: cliente não cadastrado) fica vermelho. Corrija o cadastro ou o vínculo.",
        "Datas no formato DD/MM/AAAA. Moeda em R$. Percentuais em %. Use ponto para decimais conforme o locale pt-BR do seu aplicativo (vírgula).",
        "O status 'Faturado' ou 'Entregue' no pedido reconhece receita, gera parcelas em FIN_RECEBER e baixa estoque dos itens do tipo Produto.",
        "A compra 'Recebida' entra no estoque e no custo médio; compras 'Aprovada', 'Enviada' ou 'Recebida' geram parcelas em FIN_PAGAR.",
        "Baixas financeiras são lançadas em FIN_RECEBIMENTOS / FIN_PAGAMENTOS usando o ID_TITULO (ex.: PED-0001-01 ou CMP-0001-03). Não digite baixas em FIN_RECEBER / FIN_PAGAR.",
        "Ordens de produção concluídas dão entrada do produto acabado; os componentes consumidos são lançados em PRO_CONSUMOS.",
        "Ajustes de inventário não alteram o saldo sozinhos: registre o ajuste em EST_MOVIMENTOS (Ajuste positivo/negativo) após a contagem.",
        "Documentos com DATA_VALIDADE geram alertas em DOC_DOCUMENTOS; obrigações em FIS_OBRIGACOES. O controle fiscal é gerencial e não substitui a apuração oficial.",
        "Não há macros obrigatórias, links externos obrigatórios nem telemetria. O arquivo funciona offline.",
    ]
    for text in rules:
        merge_set(ws, f"B{r}:G{r}", "•  " + text, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    section_bar(ws, r, last, "4. FLUXO INTEGRADO DE DADOS"); r += 1
    flow = [
        "CRM_LEADS/CRM_CLIENTES → VEN_ORCAMENTOS → VEN_PEDIDOS + VEN_ITENS → FIN_RECEBER → FIN_RECEBIMENTOS → FIN_FLUXO / DRE / Dashboards.",
        "VEN_ITENS (Produto, pedido faturado/entregue) → SAÍDAS em EST_SALDOS → valor imobilizado, giro, cobertura, ABC e alertas de reposição.",
        "COM_COMPRAS (Recebida) → ENTRADAS em EST_SALDOS e custo médio em VEN_PRODUTOS; COM_COMPRAS (Aprovada/Enviada/Recebida) → FIN_PAGAR → FIN_PAGAMENTOS.",
        "PRO_FICHAS → planejamento de custo em PRO_ORDENS; PRO_CONSUMOS → consumo real e baixa de componentes; PRO_ORDENS (Concluída) → entrada do produto acabado.",
        "SRV_APONTAMENTOS → custo de SRV_ORDENS; PRJ_TAREFAS → progresso/custo de PRJ_PROJETOS e produtividade em PES_COLABORADORES.",
        "CRM_LEADS (CAMPANHA) + VEN_PEDIDOS (CAMPANHA) → MKT_CAMPANHAS (leads, conversões, receita atribuída, CPL, CAC, ROI, ROAS).",
        "00_CATEGORIAS define o grupo no DRE; FIN_PAGAR_AVULSO (Despesa) e VEN_PEDIDOS (Faturado) alimentam FIN_DRE, FIN_ORCAMENTO e FIN_FLUXO.",
    ]
    for text in flow:
        merge_set(ws, f"B{r}:G{r}", text, S.SMALL_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 26
        r += 1
    r += 1
    section_bar(ws, r, last, "5. CAPACIDADES, LIMITES E CUIDADOS"); r += 1
    limits = [
        "Capacidades planejadas: CRM_LEADS 1.000; CRM_CLIENTES 1.000; VEN_PEDIDOS 500; VEN_ITENS 1.500; COM_COMPRAS 500; EST_MOVIMENTOS 1.000; FIN_RECEBER e FIN_PAGAR 6.000 parcelas cada (500 × 12); FIN_RECEBIMENTOS e FIN_PAGAMENTOS 1.500.",
        "As tabelas derivadas FIN_RECEBER e FIN_PAGAR são calculadas (parcelas automáticas). Não digite nelas. Para mais linhas, amplie os intervalos e fórmulas com apoio técnico.",
        "O saldo de estoque é consolidado por produto (não por depósito) nesta versão. Depósitos são registrados nos movimentos; transferências não alteram o total consolidado.",
        "A planilha utiliza fórmulas consolidadas (IF, SUMIFS, COUNTIFS, INDEX/MATCH, EDATE, SUMPRODUCT etc.). Evite inserir colunas no meio das tabelas: fórmulas usam referências absolutas.",
        "O arquivo não é criptografado. A proteção de planilha não é criptografia. Guarde backups em local seguro e controle o acesso ao arquivo.",
        "Testado com LibreOffice Calc 26.2 (Linux). Excel Desktop, OnlyOffice, WPS e apps móveis exigem validação no respectivo ambiente (ver COMPATIBILIDADE.md).",
    ]
    for text in limits:
        merge_set(ws, f"B{r}:G{r}", "•  " + text, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 34
        r += 1
    r += 1
    section_bar(ws, r, last, "6. LICENCIAMENTO E SUPORTE"); r += 1
    lic = [
        "KORVETLIA SUITE é software proprietário. PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato oficial: jonathandebritolabs@gmail.com.",
        "A ativação offline UOL usa UOL Agent no desktop: gere a solicitação (.uolreq), receba a licença (.uollic) e ative. O painel LICENCA mostra o estado atual.",
        "Sem macros/adaptadores (ou em aplicativos móveis), o painel de licença é apenas informativo: não há verificação criptográfica nesse ambiente.",
        "Consulte a documentação completa em 04_DOCUMENTACAO/ (Manual completo, Arquitetura, Dicionário de Dados, Compatibilidade e Licenciamento).",
    ]
    for text in lic:
        merge_set(ws, f"B{r}:G{r}", "•  " + text, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 26
        r += 1
    protect(ws)


def build_licenca(wb, layout: Layout) -> None:
    ws = new_custom(wb, "LICENCA", "LICENÇA E ATIVAÇÃO OFFLINE — UOL",
                    "Painel de licenciamento do Korvetlia Suite. Em desktop suportado, o adaptador (Excel VBA / LibreOffice Basic) chama o UOL Agent e atualiza os campos abaixo.",
                    [3, 34, 56, 34], S.C["steel500"], nav_target="00_INICIO")
    last = 4
    r = 4
    section_bar(ws, r, last, "SITUAÇÃO ATUAL DA LICENÇA", fill=S.FILL["graphite700"]); r = 5
    fields = [
        ("Estado", "NÃO VERIFICADO", "LIC_ESTADO", "NÃO VERIFICADO (modo compatibilidade)"),
        ("Válido neste dispositivo?", "NAO", "LIC_VALIDO", "NAO"),
        ("Produto", "korvetlia-suite", "LIC_PRODUTO", "korvetlia-suite"),
        ("ID da licença", "", "LIC_ID", ""),
        ("Titular", "", "LIC_TITULAR", ""),
        ("E-mail do titular", "", "LIC_EMAIL", ""),
        ("Validade", "PERPETUA", "LIC_VALIDADE", "PERPETUA"),
        ("Identificação da chave", "", "LIC_CHAVE", ""),
        ("Dispositivo (fingerprint)", "", "LIC_DISPOSITIVO", ""),
        ("Mensagem", "Licença ainda não verificada pelo UOL Agent. Execute o adaptador de licenciamento em desktop suportado ou consulte as instruções abaixo.", "LIC_MENSAGEM", "Licença ainda não verificada pelo UOL Agent. Execute o adaptador de licenciamento em desktop suportado ou consulte as instruções abaixo."),
        ("Verificado em", "", "LIC_VERIFICADO_EM", ""),
    ]
    for label, default, name, _ in fields:
        c = ws.cell(r, 2, label)
        c.font = S.BOLD_FONT
        c.fill = S.FILL["chrome"]
        c.border = S.THIN_FORMULA
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        v = ws.cell(r, 3, default)
        v.font = S.BASE_FONT
        v.fill = S.FILL["config"]
        v.border = S.THIN_INPUT
        v.protection = S.UNLOCKED
        v.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        if name in ("LIC_MENSAGEM",):
            ws.row_dimensions[r].height = 42
        h = ws.cell(r, 4, f"Intervalo nomeado: {name}")
        h.font = S.NOTE_FONT
        h.fill = S.FILL["chrome"]
        h.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        wb.defined_names.add(DefinedName(name, attr_text=f"'LICENCA'!$C${r}"))
        r += 1

    r += 1
    section_bar(ws, r, last, "COMO ATIVAR EM 5 PASSOS", fill=S.FILL["graphite700"]); r += 1
    steps = [
        "1. Instale o UOL Agent no computador (Windows ou Linux desktop suportado). O Agent não contém chave privada nem dados sigilosos.",
        "2. Gere a solicitação de ativação:  uol-agent request --product korvetlia-suite --name \"Seu Nome\" --email \"seu@email.com\" --out minha-licenca.uolreq",
        "3. Envie o arquivo .uolreq ao suporte oficial (jonathandebritolabs@gmail.com) ou importe-o no Korvetlia Suite License Manager para análise e emissão.",
        "4. Receba o arquivo .uollic e ative no dispositivo:  uol-agent activate minha-licenca.uollic --product korvetlia-suite",
        "5. Verifique o estado:  uol-agent status --product korvetlia-suite --json  (ou --format kv para adaptadores). Depois execute o adaptador de licenciamento na planilha.",
    ]
    for text in steps:
        merge_set(ws, f"B{r}:D{r}", text, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 34
        r += 1

    r += 1
    section_bar(ws, r, last, "DIAGNÓSTICO, LIMITES E SUPORTE", fill=S.FILL["graphite700"]); r += 1
    notes = [
        "Cada licença UOL é válida para um produto, um dispositivo e uma ativação. A licença é perpétua por padrão; modalidade temporária é opcional e definida pelo administrador.",
        "Substituição de dispositivo não é automática: depende de análise e aprovação do suporte, com registro de histórico.",
        "Limitação offline: suspensão ou revogação administrativa não se propaga sozinha a um computador sem conexão; passa a valer quando uma nova licença/lista assinada é importada.",
        "Modo compatibilidade: em aplicativos móveis, visualizadores ou ambientes sem macros/adaptadores, este painel é apenas informativo. Não há verificação criptográfica do arquivo de licença nesses ambientes.",
        "Os dados de licenciamento ficam no computador local. O Agent calcula um fingerprint SHA-256 versionado (uol-hw-v1) sem usar IP ou MAC e sem enviar telemetria.",
        "Suporte oficial: jonathandebritolabs@gmail.com  ·  Produto: KORVETLIA SUITE  ·  PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.",
    ]
    for text in notes:
        merge_set(ws, f"B{r}:D{r}", "•  " + text, S.SMALL_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 30
        r += 1
    ws.column_dimensions["A"].width = 3
    protect(ws)


def build_imp_export(wb, layout: Layout) -> None:
    ws = new_custom(wb, "IMP_EXPORT", "CENTRAL DE INTERCÂMBIO E BACKUP",
                    "Importe e exporte dados com validação prévia, detecção de duplicidades, relatório de erros e preservação dos dados existentes.",
                    [3, 24, 24, 42, 46], S.C["steel400"], nav_target="00_INICIO")
    last = 5
    r = 4
    section_bar(ws, r, last, "FORMATOS SUPORTADOS", fill=S.FILL["graphite700"]); r += 1
    heads = ["Formato", "Uso principal", "Como gerar/consumir", "Observações"]
    for i, h in enumerate(heads, start=2):
        c = ws.cell(r, i, h); c.font = S.HEADER_FONT; c.fill = S.FILL["graphite800"]; c.border = S.THIN_HEADER; c.alignment = S.ALIGNMENTS["header"]
    ws.row_dimensions[r].height = 24; r += 1
    formats = [
        ("XLSX", "Arquivo oficial Excel", "Gerado por 01_PRODUCAO/KORVETLIA_SUITE/generators/build.py", "Fórmulas sem macros; recalcula ao abrir no Excel."),
        ("ODS", "Arquivo oficial LibreOffice Calc", "Gerado a partir do mesmo modelo lógico com recálculo no LibreOffice", "Equivalência funcional validada em teste automatizado."),
        ("CSV UTF-8", "Importação/exportação de dados tabulares", "Modelos em 01_PRODUCAO/KORVETLIA_SUITE/interfaces/modelos/ e CLI intercambio.py", "Separador vírgula, codificação UTF-8, cabeçalho na primeira linha."),
        ("PDF", "Relatórios, dashboards e manual", "Exportação do LibreOffice / CLI intercambio.py exportar-pdf", "Não editável; use para envio e arquivamento."),
        ("JSON", "Intercâmbio estruturado e backups", "CLI intercambio.py exportar-json / backup", "Inclui versão de esquema e hash SHA-256 do conteúdo."),
    ]
    for row in formats:
        for i, v in enumerate(row, start=2):
            c = ws.cell(r, i, v); c.font = S.SMALL_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        ws.row_dimensions[r].height = 30; r += 1
    r += 1
    section_bar(ws, r, last, "MODELOS DE IMPORTAÇÃO (CSV UTF-8) E CHAVES ÚNICAS", fill=S.FILL["graphite700"]); r += 1
    for i, h in enumerate(["Módulo", "Planilha destino", "Modelo CSV", "Chave única / cuidado"], start=2):
        c = ws.cell(r, i, h); c.font = S.HEADER_FONT; c.fill = S.FILL["graphite800"]; c.border = S.THIN_HEADER; c.alignment = S.ALIGNMENTS["header"]
    ws.row_dimensions[r].height = 24; r += 1
    models = [
        ("Clientes", "CRM_CLIENTES", "modelo_clientes.csv", "ID_CLIENTE único; documento só dígitos; validar duplicidade por documento/e-mail."),
        ("Fornecedores", "COM_FORNECEDORES", "modelo_fornecedores.csv", "ID_FORNECEDOR único; documento só dígitos."),
        ("Produtos", "VEN_PRODUTOS", "modelo_produtos.csv", "CODIGO (SKU) único; preços e custos numéricos."),
        ("Serviços", "VEN_SERVICOS", "modelo_servicos.csv", "CODIGO_SERVICO único."),
        ("Leads", "CRM_LEADS", "modelo_leads.csv", "ID_LEAD único; estágio e situação devem existir nas listas."),
        ("Pedidos (cabeçalho)", "VEN_PEDIDOS", "modelo_pedidos.csv", "ID_PEDIDO único; cliente existente; parcelas 1–12."),
        ("Itens de pedido", "VEN_ITENS", "modelo_itens_pedido.csv", "ID_ITEM único; ID_PEDIDO existente; código deve existir no catálogo."),
        ("Compras", "COM_COMPRAS", "modelo_compras.csv", "ID_COMPRA único; fornecedor e produto existentes."),
        ("Movimentos de estoque", "EST_MOVIMENTOS", "modelo_movimentos_estoque.csv", "ID_MOVIMENTO único; produto existente; tipos da lista."),
        ("Contas a receber avulsas", "FIN_RECEBER_AVULSO", "modelo_receber_avulso.csv", "ID_TITULO único; categoria existente."),
        ("Contas a pagar avulsas", "FIN_PAGAR_AVULSO", "modelo_pagar_avulso.csv", "ID_TITULO único; categoria existente."),
        ("Recebimentos", "FIN_RECEBIMENTOS", "modelo_recebimentos.csv", "ID_RECEBIMENTO único; ID_TITULO deve existir em FIN_RECEBER ou FIN_RECEBER_AVULSO."),
        ("Pagamentos", "FIN_PAGAMENTOS", "modelo_pagamentos.csv", "ID_PAGAMENTO único; ID_TITULO deve existir em FIN_PAGAR ou FIN_PAGAR_AVULSO."),
        ("Documentos", "DOC_DOCUMENTOS", "modelo_documentos.csv", "ID_DOCUMENTO único."),
    ]
    for row in models:
        for i, v in enumerate(row, start=2):
            c = ws.cell(r, i, v); c.font = S.SMALL_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        ws.row_dimensions[r].height = 24; r += 1
    r += 1
    section_bar(ws, r, last, "COMANDOS DA CLI DE INTERCÂMBIO", fill=S.FILL["graphite700"]); r += 1
    cmds = [
        ("Validar importação", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar --planilha KORVETLIA-SUITE.xlsx --modelo clientes --arquivo modelo_clientes.csv --validar"),
        ("Importar (com backup automático)", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar --planilha KORVETLIA-SUITE.xlsx --modelo clientes --arquivo clientes.csv --aplicar"),
        ("Exportar cadastro/relatório", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py exportar --planilha KORVETLIA-SUITE.xlsx --aba CRM_CLIENTES --formato csv --saida clientes_exportados.csv"),
        ("Exportar todas as abas (XLSX/ODS/JSON)", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py exportar --planilha KORVETLIA-SUITE.xlsx --tudo --formato json --saida backup_dados.json"),
        ("Backup com integridade", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py backup --planilha KORVETLIA-SUITE.xlsx --destino 06_BACKUPS/"),
        ("Restaurar backup", "python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py restaurar --backup 06_BACKUPS/backup_AAAAMMDD-HHMMSS.zip --destino restaurado.xlsx"),
    ]
    for label, cmd in cmds:
        c = ws.cell(r, 2, label); c.font = S.BOLD_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        merge_set(ws, f"C{r}:E{r}", cmd, Font(name="Consolas", size=9, color=S.C["graphite900"]), S.FILL["infoLight"],
                  Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 30; r += 1
    r += 1
    section_bar(ws, r, last, "POLÍTICA DE IMPORTAÇÃO E BACKUP", fill=S.FILL["graphite700"]); r += 1
    policy = [
        "A importação sempre valida antes de gravar: formato, colunas obrigatórias, tipos, listas, chaves estrangeiras, CPF/CNPJ (dígitos verificadores) e duplicidades.",
        "Duplicidades são detectadas pela chave única da tabela e por documento/e-mail quando aplicável. O relatório de erros é gerado linha a linha.",
        "A importação NUNCA exclui dados automaticamente. Registros válidos são acrescentados na primeira linha vazia; o arquivo original é copiado para backup antes da gravação.",
        "Backup = cópia integral do arquivo + manifesto.json com SHA-256, data/hora, versão e contagem de registros. Guarde os backups em local seguro e teste a restauração.",
        "Restauração = verificação do SHA-256, extração para novo arquivo e validação de integridade. Nunca sobrescreva o original sem confirmar.",
        "Limites: o importador trabalha com os arquivos .xlsx (e .ods convertido via LibreOffice quando disponível). Importe primeiro cadastros e depois transações para preservar os vínculos.",
    ]
    for text in policy:
        merge_set(ws, f"B{r}:E{r}", "•  " + text, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 30; r += 1
    protect(ws)


def _kpi_card(ws, r_label: int, r_value: int, label: str, formula: str, fmt: str, last=4):
    merge_set(ws, f"A{r_label}:D{r_label}", label, Font(name=S.FONT_NAME, size=8.5, bold=True, color=S.C["steel300"]),
              fill=S.FILL["graphite800"], align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
    top = merge_set(ws, f"A{r_value}:D{r_value + 1}", formula, Font(name=S.FONT_NAME, size=17, bold=True, color=S.C["chrome"]),
                    fill=S.FILL["graphite800"], align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
    top.number_format = S.FMT.get(fmt, "General")
    ws.row_dimensions[r_label].height = 18
    ws.row_dimensions[r_value].height = 20
    ws.row_dimensions[r_value + 1].height = 20
    return top.coordinate


def _mobile_base(wb, name, title, desc, layout: Layout, tab_color=S.C["steel500"]):
    ws = new_custom(wb, name, title, desc, [22, 20, 16, 16], tab_color, nav_target="00_INICIO", zoom=100)
    # Filtro de período (linha 4, células de entrada)
    a = ws.cell(4, 1, "Período (início / fim)"); a.font = S.BOLD_FONT; a.fill = S.FILL["chrome"]; a.border = S.THIN_FORMULA; a.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    b = ws.cell(4, 2, layout.fmt(name, "=DATE(YEAR(DATA_REFERENCIA),MONTH(DATA_REFERENCIA),1)")); b.number_format = S.FMT["date"]; b.fill = S.FILL["config"]; b.border = S.THIN_INPUT; b.protection = S.UNLOCKED; b.font = S.BASE_FONT; b.alignment = Alignment(horizontal="center", vertical="center")
    c = ws.cell(4, 3, "Fim"); c.font = S.BOLD_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="right", vertical="center")
    d = ws.cell(4, 4, layout.fmt(name, "=DATA_REFERENCIA")); d.number_format = S.FMT["date"]; d.fill = S.FILL["config"]; d.border = S.THIN_INPUT; d.protection = S.UNLOCKED; d.font = S.BASE_FONT; d.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[4].height = 24
    return ws


def _mobile_links(ws, r: int, links: list[tuple[str, str]]) -> int:
    section_bar(ws, r, 4, "ATALHOS", fill=S.FILL["graphite700"], height=22); r += 1
    for label, target in links:
        rng = f"A{r}:D{r}"
        merge_set(ws, rng, label, Font(name=S.FONT_NAME, size=10, color=S.C["chrome"]), fill=S.FILL["graphite850"],
                  align=Alignment(horizontal="left", vertical="center", indent=1), border=CARD_BORDER)
        top = ws.cell(r, 1)
        top.hyperlink = Hyperlink(ref=top.coordinate, location=f"'{target}'!A1", display=label)
        ws.row_dimensions[r].height = 26
        r += 1
    return r


def build_mobile(wb, layout: Layout) -> None:
    # MOB_PAINEL
    ws = _mobile_base(wb, "MOB_PAINEL", "MOBILE — PAINEL ESSENCIAL", "Visão de bolso: indicadores essenciais em coluna única para telas pequenas.", layout, S.C["steel500"])
    r = 6
    _kpi_card(ws, r, r + 1, "RECEITA LÍQUIDA NO PERÍODO", layout.fmt("MOB_PAINEL", '=SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.FATURADO},"Sim")'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "A RECEBER EM ABERTO", layout.fmt("MOB_PAINEL", '=SUM({rng:FIN_RECEBER.SALDO})+SUM({rng:FIN_RECEBER_AVULSO.SALDO})'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "A PAGAR EM ABERTO", layout.fmt("MOB_PAINEL", '=SUM({rng:FIN_PAGAR.SALDO})+SUM({rng:FIN_PAGAR_AVULSO.SALDO})'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "SALDO DISPONÍVEL", layout.fmt("MOB_PAINEL", '=SUM({rng:FIN_SALDOS_CONTAS.SALDO_CALCULADO})'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "ITENS EM ESTOQUE CRÍTICO / RUPTURA", layout.fmt("MOB_PAINEL", '=COUNTIF({rng:EST_SALDOS.STATUS_ESTOQUE},"Crítico")+COUNTIF({rng:EST_SALDOS.STATUS_ESTOQUE},"Ruptura")'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "ATIVIDADES DE CRM ATRASADAS", layout.fmt("MOB_PAINEL", '=COUNTIF({rng:CRM_ATIVIDADES.ATRASADA},"Sim")'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "DOCUMENTOS VENCIDOS", layout.fmt("MOB_PAINEL", '=COUNTIF({rng:DOC_DOCUMENTOS.SITUACAO_DOC},"Vencido")'), "int")
    r += 4
    _mobile_links(ws, r, [("▸  Painel financeiro mobile", "MOB_FINANCEIRO"), ("▸  Painel comercial mobile", "MOB_COMERCIAL"),
                           ("▸  Dashboard executivo completo", "DASH_EXECUTIVO"), ("▸  Voltar ao início", "00_INICIO")])
    protect(ws)

    # MOB_FINANCEIRO
    ws = _mobile_base(wb, "MOB_FINANCEIRO", "MOBILE — FINANCEIRO", "Entradas, saídas, resultado de caixa e vencidos do período.", layout, S.C["graphite900"])
    r = 6
    ent = _kpi_card(ws, r, r + 1, "ENTRADAS NO PERÍODO",
                    layout.fmt("MOB_FINANCEIRO", '=SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.DATA},">="&$B$4,{rng:FIN_RECEBIMENTOS.DATA},"<="&$D$4)+SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.DATA},">="&$B$4,{rng:FIN_MOV_CAIXA.DATA},"<="&$D$4,{rng:FIN_MOV_CAIXA.EFEITO},">0")'), "money")
    r += 4
    sai = _kpi_card(ws, r, r + 1, "SAÍDAS NO PERÍODO",
                    layout.fmt("MOB_FINANCEIRO", '=SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.DATA},">="&$B$4,{rng:FIN_PAGAMENTOS.DATA},"<="&$D$4)-SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.DATA},">="&$B$4,{rng:FIN_MOV_CAIXA.DATA},"<="&$D$4,{rng:FIN_MOV_CAIXA.EFEITO},"<0")'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "RESULTADO DE CAIXA NO PERÍODO", layout.fmt("MOB_FINANCEIRO", f"={ent}-{sai}"), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "A RECEBER VENCIDO", layout.fmt("MOB_FINANCEIRO", '=SUMIFS({rng:FIN_RECEBER.SALDO},{rng:FIN_RECEBER.SITUACAO},"Vencido")+SUMIFS({rng:FIN_RECEBER_AVULSO.SALDO},{rng:FIN_RECEBER_AVULSO.SITUACAO},"Vencido")'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "A PAGAR VENCIDO", layout.fmt("MOB_FINANCEIRO", '=SUMIFS({rng:FIN_PAGAR.SALDO},{rng:FIN_PAGAR.SITUACAO},"Vencido")+SUMIFS({rng:FIN_PAGAR_AVULSO.SALDO},{rng:FIN_PAGAR_AVULSO.SITUACAO},"Vencido")'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "SALDO DISPONÍVEL", layout.fmt("MOB_FINANCEIRO", '=SUM({rng:FIN_SALDOS_CONTAS.SALDO_CALCULADO})'), "money")
    r += 4
    _mobile_links(ws, r, [("▸  Contas a receber", "FIN_RECEBER"), ("▸  Contas a pagar", "FIN_PAGAR"),
                           ("▸  Recebimentos", "FIN_RECEBIMENTOS"), ("▸  Pagamentos", "FIN_PAGAMENTOS"), ("◂  Painel mobile", "MOB_PAINEL")])
    protect(ws)

    # MOB_COMERCIAL
    ws = _mobile_base(wb, "MOB_COMERCIAL", "MOBILE — COMERCIAL E CRM", "Vendas, pedidos, orçamentos, conversão e leads do período.", layout, S.C["steel300"])
    r = 6
    _kpi_card(ws, r, r + 1, "VENDAS FATURADAS NO PERÍODO", layout.fmt("MOB_COMERCIAL", '=SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.FATURADO},"Sim")'), "money")
    r += 4
    _kpi_card(ws, r, r + 1, "PEDIDOS FATURADOS", layout.fmt("MOB_COMERCIAL", '=COUNTIFS({rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.FATURADO},"Sim")'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "PEDIDOS PENDENTES NO PERÍODO", layout.fmt("MOB_COMERCIAL", '=COUNTIFS({rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.STATUS},"Aguardando aprovação")+COUNTIFS({rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.STATUS},"Em separação")+COUNTIFS({rng:VEN_PEDIDOS.DATA},">="&$B$4,{rng:VEN_PEDIDOS.DATA},"<="&$D$4,{rng:VEN_PEDIDOS.STATUS},"Orçamento")'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "ORÇAMENTOS EMITIDOS", layout.fmt("MOB_COMERCIAL", '=COUNTIFS({rng:VEN_ORCAMENTOS.DATA},">="&$B$4,{rng:VEN_ORCAMENTOS.DATA},"<="&$D$4)'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "TAXA DE CONVERSÃO DE ORÇAMENTOS", layout.fmt("MOB_COMERCIAL", '=IFERROR(COUNTIFS({rng:VEN_ORCAMENTOS.DATA},">="&$B$4,{rng:VEN_ORCAMENTOS.DATA},"<="&$D$4,{rng:VEN_ORCAMENTOS.STATUS},"Aprovado")/COUNTIFS({rng:VEN_ORCAMENTOS.DATA},">="&$B$4,{rng:VEN_ORCAMENTOS.DATA},"<="&$D$4),0)'), "pct")
    r += 4
    _kpi_card(ws, r, r + 1, "LEADS NO PERÍODO", layout.fmt("MOB_COMERCIAL", '=COUNTIFS({rng:CRM_LEADS.DATA_ENTRADA},">="&$B$4,{rng:CRM_LEADS.DATA_ENTRADA},"<="&$D$4)'), "int")
    r += 4
    _kpi_card(ws, r, r + 1, "CLIENTES ATIVOS (CARTEIRA)", layout.fmt("MOB_COMERCIAL", '=COUNTIFS({rng:CRM_CLIENTES.SITUACAO},"Ativo")'), "int")
    r += 4
    _mobile_links(ws, r, [("▸  Pedidos de venda", "VEN_PEDIDOS"), ("▸  Orçamentos", "VEN_ORCAMENTOS"),
                           ("▸  Leads", "CRM_LEADS"), ("▸  Clientes", "CRM_CLIENTES"), ("◂  Painel mobile", "MOB_PAINEL")])
    protect(ws)
