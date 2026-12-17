"""Shell Kivy: sidebar adaptativa, topbar, navegacao por modulos (secao 13.5).

Todas as telas sao ligadas aos servicos reais — sem botoes inertes:
  - Dashboard: KPIs calculados do banco local.
  - Telas de entidade: listagem + cadastro (formulario derivado do schema).
  - Calculadoras: preco por margem/markup com Decimal.
  - Backup: gera ZIP completo na pasta indicada.
Layout adaptativo: em larguras < 720px a sidebar vira barra superior horizontal.
"""

from decimal import Decimal

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

from app.application.i18n import translate
from app.domain import schema_def
from app.ui import branding
from app.ui.theme import resolve_theme

# (rotulo i18n, entidade) — telas genericas derivadas do contrato canonico.
MODULES = [
    ("nav.dashboard", None),
    ("nav.clients", "CLIENTES"),
    ("nav.contacts", "CONTATOS"),
    ("nav.leads", "LEADS"),
    ("nav.opportunities", "OPORTUNIDADES"),
    ("nav.interactions", "INTERACOES"),
    ("nav.loyalty", "FIDELIDADE"),
    ("nav.products", "PRODUTOS"),
    ("nav.services", "SERVICOS"),
    ("nav.packages", "PACOTES"),
    ("nav.sales", "VENDAS"),
    ("nav.quotes", "ORCAMENTOS"),
    ("nav.orders", "PEDIDOS"),
    ("nav.finance", "TITULOS_FINANCEIROS"),
    ("nav.accounts", "CONTAS_FINANCEIRAS"),
    ("nav.cashflow", "LIQUIDACOES_FINANCEIRAS"),
    ("nav.inventory", "MOVIMENTACOES_ESTOQUE"),
    ("nav.purchases", "COMPRAS"),
    ("nav.suppliers", "FORNECEDORES"),
    ("nav.agenda", "AGENDAMENTOS"),
    ("nav.team", "EQUIPE"),
    ("nav.tasks", "TAREFAS"),
    ("nav.projects", "PROJETOS"),
    ("nav.goals", "METAS"),
    ("nav.marketing", "CAMPANHAS"),
    ("nav.aftersales", "POS_VENDA"),
    ("nav.documents", "DOCUMENTOS_MODELOS"),
    ("nav.templates", "TEMPLATES"),
    ("nav.kits", "KITS"),
    ("nav.forms", "FORMULARIOS_MODELOS"),
    ("nav.checklists", "CHECKLIST_MODELOS"),
    ("nav.procedures", "POPS"),
    ("nav.briefings", "BRIEFINGS"),
    ("nav.manuals", "MANUAIS"),
    ("nav.training", "TREINAMENTOS"),
    ("nav.reports", "__reports__"),
    ("nav.io", "__io__"),
    ("nav.licensing", "__licensing__"),
    ("nav.calculators", "__calculators__"),
    ("nav.settings", "__backup__"),
]


def _title_field(entity: str) -> str:
    names = [f["name"] for f in schema_def.ENTITIES[entity]["fields"]]
    for cand in ("nome", "titulo", "descricao"):
        if cand in names:
            return cand
    return names[0]


def _form_fields(entity: str, db_fields: list[str]) -> list[str]:
    """Campos editaveis prioritarios (texto primarios) para o formulario generico."""
    spec = {f["name"]: f for f in schema_def.ENTITIES[entity]["fields"]}
    wanted = [f for f in db_fields if f in spec and (spec[f]["type"]
              in ("text", "longtext", "email", "phone", "int", "money_cents",
                  "date", "datetime", "decimal", "percent")
              or spec[f]["type"].startswith("fk:"))]
    prio = [f for f in wanted if f in
            ("nome", "titulo", "descricao", "email", "telefone", "whatsapp")]
    rest = [f for f in wanted if f not in prio]
    return (prio + rest)[:6]


class KorvetliaApp(App):
    title = "Korvetlia Suite"
    theme_mode = "auto"
    locale = "pt-BR"

    def __init__(self, service, **kwargs):
        super().__init__(**kwargs)
        self.service = service
        self.db = service.db
        self.gate = getattr(service, "gate", None)
        self.license_enforced = getattr(service, "license_enforced",
                                        self.gate is not None)
        self.theme = resolve_theme(self.theme_mode)

    # ---------- construcao ----------
    def _btn(self, text="", **kw):
        b = Button(text=text, **kw)
        b.background_normal = ""
        b.background_down = ""
        b.background_color = self.theme["button"]
        b.color = self.theme["button_text"]
        return b

    def _lbl(self, text="", **kw):
        kw.setdefault("color", self.theme["text"])
        return Label(text=text, **kw)

    def _input(self, **kw):
        ti = TextInput(**kw)
        ti.background_color = self.theme["input"]
        ti.foreground_color = self.theme["input_text"]
        ti.cursor_color = self.theme["text"]
        ti.hint_text_color = self.theme["text_muted"]
        return ti

    def _sync_bg(self, *_args):
        if getattr(self, "_bg_rect", None) is not None:
            self._bg_rect.pos = self.root_box.pos
            self._bg_rect.size = self.root_box.size

    def _wrap_label(self, text, height=48, **kw):
        """Label de texto longo que quebra linha conforme a largura real."""
        lbl = self._lbl(text=text, size_hint_y=None, height=height,
                        halign="left", valign="top", **kw)
        lbl.bind(width=lambda w, val: setattr(w, "text_size", (val, None)))
        return lbl

    def build(self):
        from kivy.graphics import Color, Rectangle

        Window.clearcolor = self.theme["background"]
        Window.minimum_width = 480
        Window.minimum_height = 400
        try:
            Window.set_icon(str(branding.SIMBOLO))
        except Exception:
            pass  # ambiente sem suporte a icone (ex.: headless)

        self.root_box = BoxLayout(orientation="horizontal")
        with self.root_box.canvas.before:
            Color(*self.theme["background"])
            self._bg_rect = Rectangle(pos=self.root_box.pos, size=self.root_box.size)
        self.root_box.bind(pos=self._sync_bg, size=self._sync_bg)

        self.sidebar = BoxLayout(orientation="vertical", size_hint=(1, None),
                                 spacing=2, padding=[8, 8, 8, 8])
        self.sidebar.bind(minimum_height=self.sidebar.setter("height"))
        cabecalho = BoxLayout(orientation="vertical", size_hint_y=None,
                              height=112, spacing=2)
        cabecalho.add_widget(Image(source=str(branding.SIMBOLO_GRANDE),
                                   fit_mode="contain"))
        cabecalho.add_widget(self._lbl(text="Korvetlia Suite", bold=True,
                                       size_hint_y=None, height=24,
                                       halign="center",
                                       color=self.theme["accent"]))
        self.sidebar.add_widget(cabecalho)
        self.nav_buttons = {}
        for key, entity in MODULES:
            btn = self._btn(text=translate(key, self.locale),
                            size_hint_y=None, height=38)
            btn.bind(on_press=lambda _b, e=entity: self.show_module(e))
            self.nav_buttons[entity] = btn
            self.sidebar.add_widget(btn)
        # Sidebar rolavel (40 modulos nao cabem sem rolagem em telas baixas).
        self.sidebar_scroll = ScrollView(size_hint=(0.22, 1), bar_width=6)
        self.sidebar_scroll.add_widget(self.sidebar)

        self.content = BoxLayout(orientation="vertical", size_hint=(0.78, 1))
        self.topbar = BoxLayout(size_hint_y=None, height=44, spacing=6,
                                padding=[8, 6, 8, 0])
        self.crumb = self._lbl(
            text=f"Korvetlia Suite / {translate('nav.dashboard', self.locale)}",
            bold=True, size_hint_x=0.4)
        self.topbar.add_widget(self.crumb)
        self.global_search = self._input(
            multiline=False, hint_text="Busca global (nome/codigo)",
            size_hint_x=0.45)
        busca_btn = self._btn(text="Buscar", size_hint_x=0.15)
        busca_btn.bind(on_press=lambda _b: self._run_global_search())
        self.topbar.add_widget(self.global_search)
        self.topbar.add_widget(busca_btn)
        self.search_results = self._lbl(text="", size_hint_y=None, height=0)

        # Area de conteudo rolavel: formularios longos nao podem estourar a tela.
        self.body = BoxLayout(orientation="vertical", size_hint_y=None,
                              spacing=6, padding=[8, 8, 8, 8])
        self.body.bind(minimum_height=self.body.setter("height"))
        self.body_scroll = ScrollView(size_hint=(1, 1), bar_width=8)
        self.body_scroll.add_widget(self.body)

        self.content.add_widget(self.topbar)
        self.content.add_widget(self.search_results)
        self.content.add_widget(self.body_scroll)
        self.root_box.add_widget(self.sidebar_scroll)
        self.root_box.add_widget(self.content)
        self._apply_width(Window.width or 1024)
        Window.bind(size=lambda _w, size: self._apply_width(size[0]))
        self._refresh_license_ui()
        Clock.schedule_once(lambda _dt: self.show_module(None), 0.1)
        return self.root_box

    def _refresh_license_ui(self):
        ativo = (not self.license_enforced) or self.gate is None \
            or self.gate.is_active()
        for entity, btn in getattr(self, "nav_buttons", {}).items():
            btn.disabled = (not ativo) and entity != "__licensing__"
        if hasattr(self, "global_search"):
            self.global_search.disabled = not ativo

    def _apply_width(self, width):
        narrow = width < 720
        if narrow:
            self.root_box.orientation = "vertical"
            self.sidebar.orientation = "horizontal"
            self.sidebar_scroll.size_hint = (1, None)
            self.sidebar_scroll.height = 56
            for child in self.sidebar.children:
                child.size_hint_x = None
                child.width = 150
            self.sidebar.size_hint_x = None
            self.sidebar.width = len(self.sidebar.children) * 150
            self.content.size_hint = (1, 1)
        else:
            self.root_box.orientation = "horizontal"
            self.sidebar.orientation = "vertical"
            for child in self.sidebar.children:
                child.size_hint_x = 1
            self.sidebar.size_hint_x = 1
            self.sidebar_scroll.size_hint = (0.22, 1)
            self.content.size_hint = (0.78, 1)

    def _run_global_search(self):
        from app.infrastructure.license_gate import LicenseRequired
        q = self.global_search.text.strip()
        try:
            results = self.service.search_global(q, limit=15)
        except LicenseRequired as exc:
            self.search_results.text = str(exc)
            self.search_results.height = 64
            return
        if not q:
            self.search_results.text = ""
            self.search_results.height = 0
            return
        lines = [f"{r['codigo']}  [{r['entity']}] {r['titulo']}" for r in results] \
            or ["Nenhum resultado."]
        self.search_results.text = " | ".join(lines)
        self.search_results.height = 64

    # ---------- telas ----------
    def show_module(self, entity):
        # Sem licenca vitalicia ativa somente a tela de ativacao/estado abre.
        if self.license_enforced and self.gate is not None \
                and not self.gate.is_active() and entity != "__licensing__":
            entity = "__licensing__"
        self.body.clear_widgets()
        self.body_scroll.scroll_y = 1
        key = next((k for k, e in MODULES if e == entity), "nav.dashboard")
        self.crumb.text = f"Korvetlia Suite / {translate(key, self.locale)}"
        if self.license_enforced and self.gate is not None \
                and not self.gate.is_active():
            self.crumb.text = "Korvetlia Suite / Ativação de licença"
        if entity is None:
            self._show_dashboard()
        elif entity == "__calculators__":
            self._show_calculators()
        elif entity == "__backup__":
            self._show_settings()
        elif entity == "__reports__":
            self._show_reports()
        elif entity == "__io__":
            self._show_io()
        elif entity == "__licensing__":
            self._show_licensing()
        else:
            self._show_entity(entity)

    def _card(self, title, value):
        box = BoxLayout(orientation="vertical", size_hint=(0.25, None), height=92)
        box.add_widget(self._lbl(text=title, bold=True, color=self.theme["text_muted"]))
        box.add_widget(self._lbl(text=str(value), font_size=22, bold=True,
                             color=self.theme["text"]))
        return box

    def _show_dashboard(self):
        d = self.service.dashboard()
        self.body.add_widget(Image(source=str(branding.LOGO),
                                   size_hint_y=None, height=150,
                                   fit_mode="contain"))
        row = BoxLayout(size_hint_y=None, height=100)
        row.add_widget(self._card(translate("dashboard.revenue", self.locale),
                                  f"R$ {d['faturamento']}"))
        row.add_widget(self._card(translate("dashboard.open_titles", self.locale),
                                  d["titulos_em_aberto"]))
        row.add_widget(self._card(translate("dashboard.low_stock", self.locale),
                                  d["estoque_baixo"]))
        row.add_widget(self._card(translate("dashboard.overdue_tasks", self.locale),
                                  d["tarefas_vencidas"]))
        self.body.add_widget(row)
        self.body.add_widget(self._wrap_label(
            (f"Clientes: {d['clientes_total']}  |  Leads: {d['leads_total']}  |  "
             f"Oportunidades abertas: {d['oportunidades_abertas']}  |  "
             f"Pipeline ponderado (R$): {d['pipeline_ponderado_cents'] / 100:.2f}  |  "
             f"A receber (R$): {d['a_receber_cents'] / 100:.2f}  |  "
             f"A pagar (R$): {d['a_pagar_cents'] / 100:.2f}"), height=64))
        self.body.add_widget(self._wrap_label(d["nota"], height=48))
        inad = d.get("inadimplencia") or {}
        self.body.add_widget(self._wrap_label(
            (f"Inadimplencia (ref {inad.get('referencia','')}): "
             f"R$ {inad.get('a_receber_vencido','0,00')} em "
             f"{inad.get('titulos_receber_vencidos',0)} titulos | "
             f"Taxa: {inad.get('taxa_inadimplencia_pct','0')}%"), height=36))
        self.body.add_widget(self._chart_widget(self.service.revenue_by_month(6)))

    def _chart_widget(self, series):
        """Grafico de barras leve (canvas) — receita mensal, sem dependencias."""
        from kivy.graphics import Color, Rectangle
        chart = Widget(size_hint_y=None, height=170)
        self.chart_widget = chart
        self.chart_series = series
        labels = self._lbl(text="  ".join(s["mes"] for s in series),
                       size_hint_y=None, height=24) if series else \
            self._lbl(text="Sem vendas no periodo.", size_hint_y=None, height=24)

        def draw(*_args):
            chart.canvas.clear()
            if not series:
                return
            maxv = max(s["valor_cents"] for s in series) or 1
            bw = max((chart.width - 24) / len(series), 10)
            with chart.canvas:
                Color(*self.theme["accent"])
                for i, s in enumerate(series):
                    h = (s["valor_cents"] / maxv) * (chart.height - 16)
                    Rectangle(pos=(12 + i * bw, 8), size=(bw * 0.65, max(h, 2)))
        chart.bind(size=draw, pos=draw)
        box = BoxLayout(orientation="vertical", size_hint_y=None, height=200)
        box.add_widget(chart)
        box.add_widget(labels)
        return box

    def _show_entity(self, entity: str):
        spec = schema_def.ENTITIES[entity]
        title_f = _title_field(entity)
        fields = _form_fields(entity, [f["name"] for f in spec["fields"]])
        inputs = {}
        editing = {"id": None}
        form = BoxLayout(orientation="vertical", size_hint_y=None)
        for fname in fields:
            row = BoxLayout(size_hint_y=None, height=40)
            row.add_widget(self._lbl(text=fname, size_hint_x=0.3, shorten=True, shorten_from="right"))
            ti = self._input(multiline=False, hint_text=fname)
            inputs[fname] = ti
            row.add_widget(ti)
            form.add_widget(row)
        status = self._lbl(text="", size_hint_y=None, height=36,
                       color=self.theme["error"])
        search_box = self._input(multiline=False, hint_text="Filtrar lista (titulo/codigo)...",
                               size_hint_y=None, height=40)
        mostrar_arq = CheckBox(size_hint=(None, None), size=(28, 28), active=False)
        linha_arq = BoxLayout(size_hint_y=None, height=34)
        linha_arq.add_widget(mostrar_arq)
        linha_arq.add_widget(self._lbl(text="Mostrar arquivados (permite reabrir)",
                                      size_hint_x=0.9))

        def save(_btn):
            data = {}
            for fname, ti in inputs.items():
                v = ti.text.strip()
                if not v:
                    continue
                spec_f = next(f for f in spec["fields"] if f["name"] == fname)
                try:
                    if spec_f["type"] == "money_cents":
                        data[fname] = int(Decimal(v.replace(",", ".")) * 100)
                    elif spec_f["type"] in ("decimal", "percent"):
                        data[fname] = v.replace(",", ".")
                    elif spec_f["type"] == "int":
                        data[fname] = int(v)
                    else:
                        data[fname] = v
                except Exception:
                    data[fname] = v
            # defaults obrigatorios minimos por entidade
            defaults = {
                "CLIENTES": {"tipo_pessoa": "FISICA"},
                "CONTATOS": {},
                "LEADS": {}, "OPORTUNIDADES": {"etapa": "LEAD_RECEBIDO"},
                "PRODUTOS": {}, "SERVICOS": {},
                "VENDAS": {"data": "2026-12-15"}, "ORCAMENTOS": {"data_emissao": "2026-12-15"},
                "TITULOS_FINANCEIROS": {"tipo": "RECEBER", "data_vencimento": "2026-12-31"},
                "COMPRAS": {"data": "2026-12-15"},
                "FORNECEDORES": {}, "AGENDAMENTOS": {"data_inicio": "2026-12-15T09:00:00"},
                "EQUIPE": {}, "TAREFAS": {},
                "TEMPLATES": {"categoria": "Geral"}, "KITS": {"categoria": "ADMINISTRATIVO"},
                "MOVIMENTACOES_ESTOQUE": {"data_hora": "2026-12-15T09:00:00"},
            }
            merged = dict(defaults.get(entity, {}))
            merged.update(data)
            try:
                if editing["id"]:
                    rec = self.db.update(entity, editing["id"], merged)
                    status.text = f"Atualizado: {rec.get('codigo', '')}"
                else:
                    rec = self.db.insert(entity, merged)
                    status.text = f"Salvo: {rec.get('codigo', '')}"
                status.color = self.theme["success"]
                self._show_entity(entity)
            except Exception as e:  # erro catalogado exibido ao usuario
                status.text = str(e)
                status.color = self.theme["error"]

        def load_for_edit(rec):
            editing["id"] = rec["id"]
            for fname, ti in inputs.items():
                v = rec.get(fname)
                ti.text = "" if v is None else str(v)
            status.text = f"Editando {rec.get('codigo','')} — Salvar alterações grava a edição."
            status.color = self.theme["info"]
            btn.text = "Salvar alterações"

        def refresh_list(_ti=None, _text=""):
            lst.clear_widgets()
            q = (search_box.text or "").strip().lower()
            rows = self.db.list(entity, limit=200,
                                include_archived=bool(mostrar_arq.active))
            shown = 0
            for rec in rows:
                titulo = str(rec.get(title_f) or "")
                if q and q not in titulo.lower() \
                        and q not in str(rec.get("codigo") or "").lower():
                    continue
                shown += 1
                row = BoxLayout(size_hint_y=None, height=36)
                edit_btn = self._btn(
                    text=f"{rec.get('codigo','')}  {titulo}",
                    halign="left", size_hint_x=0.82,
                    shorten=True, shorten_from="right")
                edit_btn.bind(on_press=lambda _b, r=rec: load_for_edit(r))
                if rec.get("arquivado"):
                    arch_btn = self._btn(text="Reabrir", size_hint_x=0.18)
                    arch_btn.bind(on_press=lambda _b, r=rec:
                                  self._reopen_record(entity, r, status))
                else:
                    arch_btn = self._btn(text="Arquivar", size_hint_x=0.18)
                    arch_btn.bind(on_press=lambda _b, r=rec, b=arch_btn:
                                  self._archive_two_step(entity, r, b, status))
                row.add_widget(edit_btn)
                row.add_widget(arch_btn)
                lst.add_widget(row)
            if shown == 0:
                lst.add_widget(self._lbl(text=translate("common.empty", self.locale),
                                     size_hint_y=None, height=36))

        btn = self._btn(text=translate("common.add", self.locale), size_hint_y=None, height=42)
        btn.bind(on_press=save)
        search_box.bind(text=refresh_list)
        mostrar_arq.bind(active=refresh_list)
        self.body.add_widget(form)
        self.body.add_widget(btn)
        self.body.add_widget(search_box)
        self.body.add_widget(linha_arq)
        self.body.add_widget(status)
        lst = BoxLayout(orientation="vertical", size_hint_y=None)
        lst.bind(minimum_height=lst.setter("height"))
        self.body.add_widget(lst)
        refresh_list()

    def _archive_two_step(self, entity, rec, button, status):
        """Arquivamento em 2 passos (confirmacao): 1o clique arma, 2o executa."""
        if getattr(button, "_armed", False):
            try:
                self.db.archive(entity, rec["id"])
                status.text = f"Arquivado: {rec.get('codigo','')}"
                status.color = self.theme["success"]
                self._show_entity(entity)
            except Exception as e:
                status.text = str(e)
                status.color = self.theme["error"]
        else:
            button._armed = True
            button.text = "Confirmar?"
            status.text = "Clique novamente para arquivar (exclusao logica; historico preservado)."
            Clock.schedule_once(lambda _dt: setattr(button, "_armed", False), 5)

    def _parse_calc(self, nome, texto, default):
        """Converte o texto do campo conforme o parametro real da funcao."""
        import inspect
        from decimal import Decimal
        t = (texto or "").strip()
        if t == "":
            if default is not inspect.Parameter.empty and default is not None:
                return default
            raise ValueError(f"O campo '{nome}' é obrigatório.")
        if isinstance(default, list) or nome in (
                "pesos", "entradas_por_periodo", "saidas_por_periodo"):
            return [Decimal(x.strip().replace(",", "."))
                    for x in t.split(",") if x.strip()]
        if isinstance(default, dict) or nome == "aliquotas_pct":
            out = {}
            for parte in t.split(","):
                k, _, v = parte.partition("=")
                if not v:
                    raise ValueError("Use o formato NOME=VALOR separado por vírgula.")
                out[k.strip()] = Decimal(v.strip().replace(",", "."))
            return out
        if nome == "regra_tipo":
            return t.upper()
        if nome in ("n_parcelas", "periodos", "horas_produtivas_mes", "horas_totais",
                    "lead_time_dias", "compras_por_periodo", "clientes_novos",
                    "oportunidades_ganhas", "oportunidades_total", "numero_vendas"):
            return int(Decimal(t.replace(",", ".")))
        return Decimal(t.replace(",", "."))

    def _reopen_record(self, entity, rec, status):
        try:
            self.db.unarchive(entity, rec["id"])
            status.text = f"Reaberto: {rec.get('codigo', '')}"
            status.color = self.theme["success"]
            self._show_entity(entity)
        except Exception as e:
            status.text = str(e)
            status.color = self.theme["error"]

    def _show_calculators(self):
        """Todas as 31 calculadoras do dominio, com formulario por assinatura."""
        import inspect

        from app.domain import calculations as calc

        lista = [
            ("Preço por margem", calc.preco_por_margem),
            ("Preço por markup", calc.preco_por_markup),
            ("Margem de lucro", calc.margem_lucro),
            ("Markup", calc.markup),
            ("Lucro líquido estimado", calc.lucro_liquido_estimado),
            ("Margem de contribuição unitária", calc.margem_contribuicao_unitaria),
            ("Ponto de equilíbrio (unidades)", calc.ponto_equilibrio),
            ("Ponto de equilíbrio (R$)", calc.ponto_equilibrio_reais),
            ("Capital de giro", calc.capital_giro),
            ("Impacto de desconto", calc.impacto_desconto),
            ("Comissão", calc.comissao),
            ("Parcelamento", calc.parcelamento),
            ("Juros simples", calc.juros_simples),
            ("Juros compostos", calc.juros_compostos),
            ("Valor da hora", calc.valor_hora),
            ("Custo de serviço", calc.custo_servico),
            ("Rateio de frete", calc.rateio_frete),
            ("Simulação de impostos", calc.simulacao_impostos),
            ("Ticket médio", calc.ticket_medio),
            ("CAC", calc.cac),
            ("LTV", calc.ltv),
            ("Conversão", calc.conversao),
            ("ROI", calc.roi),
            ("ROAS", calc.roas),
            ("Projeção de vendas", calc.projecao_vendas),
            ("Valor do estoque", calc.estoque_valor),
            ("Quantidade de reposição", calc.quantidade_reposicao),
            ("Fluxo de caixa projetado", calc.fluxo_caixa_projetado),
            ("Produtividade", calc.produtividade),
            ("Rentabilidade", calc.rentabilidade),
            ("Meta comercial", calc.meta_comercial),
        ]
        por_rotulo = dict(lista)
        estado = {"fn": lista[0][1]}
        entradas = BoxLayout(orientation="vertical", size_hint_y=None, spacing=4)
        entradas.bind(minimum_height=entradas.setter("height"))
        campos = {}
        saida = self._wrap_label("", height=200, color=self.theme["text"])

        def limpar_form(*_args):
            entradas.clear_widgets()
            campos.clear()
            fn = estado["fn"]
            for nome, param in inspect.signature(fn).parameters.items():
                row = BoxLayout(size_hint_y=None, height=38)
                row.add_widget(self._lbl(text=nome.replace("_", " "),
                                         size_hint_x=0.42, shorten=True,
                                         shorten_from="right"))
                default = param.default
                hint = ""
                if isinstance(default, list):
                    hint = "valores separados por vírgula"
                elif isinstance(default, dict):
                    hint = "ex.: ICMS=18, ISS=5"
                elif nome == "regra_tipo":
                    hint = "PERCENTUAL_VENDA / PERCENTUAL_MARGEM / VALOR_FIXO / META_BONUS"
                elif default not in (inspect.Parameter.empty, None):
                    hint = f"padrão: {default}"
                ti = self._input(multiline=False, hint_text=hint)
                if default not in (inspect.Parameter.empty, None) \
                        and not isinstance(default, (list, dict)):
                    ti.text = str(default)
                campos[nome] = (ti, default)
                row.add_widget(ti)
                entradas.add_widget(row)

        def calcular(_b):
            try:
                kwargs = {nome: self._parse_calc(nome, ti.text, default)
                          for nome, (ti, default) in campos.items()}
                r = estado["fn"](**kwargs)
                if isinstance(r, dict):
                    linhas = []
                    for k, v in r.items():
                        if isinstance(v, list):
                            v = ", ".join(str(x) for x in v)
                        elif isinstance(v, dict):
                            v = ", ".join(f"{kk}={vv}" for kk, vv in v.items())
                        linhas.append(f"{k}: {v}")
                    saida.text = "\n".join(linhas)
                else:
                    saida.text = str(r)
                saida.color = self.theme["text"]
            except Exception as e:
                saida.text = f"Erro: {e}"
                saida.color = self.theme["error"]

        spinner = Spinner(text=lista[0][0], values=[rot for rot, _ in lista],
                          size_hint_y=None, height=44,
                          background_color=self.theme["button"],
                          color=self.theme["button_text"])

        def selecionou(_sp, texto):
            estado["fn"] = por_rotulo.get(texto, lista[0][1])
            limpar_form()

        spinner.bind(text=selecionou)
        btn_calc = self._btn(text="Calcular", size_hint_y=None, height=44)
        btn_calc.bind(on_press=calcular)
        self.body.add_widget(self._lbl(
            text="Calculadoras (fórmulas do domínio, testadas)",
            bold=True, size_hint_y=None, height=30))
        self.body.add_widget(spinner)
        self.body.add_widget(entradas)
        self.body.add_widget(btn_calc)
        self.body.add_widget(saida)
        limpar_form()

    def _show_reports(self):
        dre = self.service.dre_gerencial()
        inad = self.service.inadimplencia()
        lines = [
            f"DRE gerencial (competencia): Receita R$ {dre['receita']} | "
            f"Despesas R$ {dre['despesas']} | Resultado R$ {dre['resultado']} "
            f"(margem {dre['margem_pct']}%)",
            dre["nota"],
            f"Inadimplencia: R$ {inad['a_receber_vencido']} vencido "
            f"({inad['titulos_receber_vencidos']} titulos, taxa {inad['taxa_inadimplencia_pct']}%) | "
            f"A pagar vencido: R$ {inad['a_pagar_vencido_cents'] / 100:.2f} "
            f"({inad['titulos_pagar_vencidos']} titulos)",
            "Orcamento vs realizado (mes corrente do banco):",
        ]
        hoje = __import__("datetime").date.today()
        for o in self.service.orcamento_vs_realizado(hoje.year, hoje.month):
            lines.append(f"  {o['categoria']}: planejado R$ {o['planejado']} | "
                         f"realizado R$ {o['realizado']} | desvio R$ "
                         f"{o['desvio_cents'] / 100:.2f}")
        if len(lines) == 4:
            lines.append("  (sem lancamentos de orcamento no mes)")
        for ln in lines:
            self.body.add_widget(self._wrap_label(ln, height=48))

    def _show_io(self):
        from pathlib import Path
        status = self._lbl(text="", size_hint_y=None, height=96)
        path_in = self._input(multiline=False, hint_text="Caminho do .xlsx para importar",
                            size_hint_y=None, height=42)

        def export_json(_b):
            try:
                from app.infrastructure.workbook import export_database_json
                dest = Path.home() / "korvetlia-export.json"
                export_database_json(self.db, dest)
                status.text = f"Exportado: {dest}"
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e); status.color = self.theme["error"]

        def export_csv(_b):
            try:
                from app.infrastructure.workbook import export_entity_csv
                dest = Path.home() / "clientes.csv"
                export_entity_csv(self.db, "CLIENTES", dest)
                status.text = f"CSV de clientes: {dest}"
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e); status.color = self.theme["error"]

        def do_import(_b):
            try:
                from app.infrastructure.workbook import import_workbook_xlsx
                data, report = import_workbook_xlsx(path_in.text.strip())
                if report["erros"]:
                    status.text = "Aviso: " + "; ".join(report["erros"][:3])
                    status.color = self.theme["warning"]
                    return
                rel = self.service.apply_import(data)
                ins = sum(v["inseridos"] for v in rel.values())
                rej = sum(v["rejeitados"] for v in rel.values())
                upd = sum(v["atualizados"] for v in rel.values())
                status.text = (f"Importacao concluida: inseridos={ins} "
                               f"atualizados={upd} rejeitados={rej} (duplicados nao sobrescritos)")
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e); status.color = self.theme["error"]

        for txt, fn in [("Exportar JSON (todas as entidades)", export_json),
                        ("Exportar CSV (clientes)", export_csv),
                        ("Importar XLSX (previa validada; duplicados nao sobrescrevem)", do_import)]:
            b = self._btn(text=txt, size_hint_y=None, height=44)
            b.bind(on_press=fn)
            self.body.add_widget(b)
        self.body.add_widget(path_in)
        self.body.add_widget(status)
        self.body.add_widget(self._lbl(
            text="Faca backup ZIP antes de importar. Arquivos sao tratados como nao confiaveis.",
            size_hint_y=None, height=36))

    def _show_licensing(self):
        """Ativacao/estado da licenca vitalicia.

        Sem licenca ativa, este e o UNICO modulo acessivel (alem de
        diagnostico/exportacao de suporte). A ativacao e offline.
        """
        import json
        import os
        from pathlib import Path

        from app.infrastructure import licensing as lic_mod
        from app.infrastructure.license_gate import LicenseGate
        from app.infrastructure.secure_storage import (
            FileSecureStorage,
            SecureStorageUnavailable,
            get_default_storage,
        )

        data_dir = Path(self.db.path).parent

        def storage_or_none():
            try:
                return get_default_storage()
            except SecureStorageUnavailable:
                if os.environ.get("KORVETLIA_ALLOW_INSECURE_DEV_STORAGE") == "1":
                    return FileSecureStorage(data_dir, allow_insecure_dev=True)
                return None

        gate = self.gate or LicenseGate(data_dir, storage=storage_or_none())

        self.body.add_widget(Image(source=str(branding.LOGO),
                                   size_hint_y=None, height=140,
                                   fit_mode="contain"))
        self.body.add_widget(self._lbl(
            text="Ativação de licença", font_size=22, bold=True,
            size_hint_y=None, height=36, halign="center"))
        self.body.add_widget(self._wrap_label(
            "O Korvetlia Suite é um software proprietário. A licença é adquirida "
            "por pagamento único e dá direito de uso vitalício, sem mensalidade ou "
            "renovação. Baixar o programa não concede licença de uso.",
            height=64, color=self.theme["text_muted"]))

        status = self._lbl(text="", size_hint_y=None, height=170)

        def identity_or_none():
            storage = storage_or_none()
            if storage is None:
                return None, None
            try:
                return lic_mod.get_or_create_installation_identity(storage), storage
            except Exception:
                return None, storage

        def refresh():
            res = gate.status(refresh=True)
            lic = res.get("license") or {}
            linhas = [f"Estado: {res.get('status', '-')} ({res.get('reason', '')})"]
            if res.get("device_id"):
                linhas.append(f"Instalação: {res['device_id']}")
            elif not res.get("has_identity"):
                linhas.append("Instalação: armazenamento seguro indisponível")
            if lic.get("licensee_reference"):
                linhas.append(f"Titular: {lic['licensee_reference']}")
            if lic.get("edition"):
                linhas.append(f"Edição: {lic['edition']}")
            if lic.get("license_type"):
                tipo = lic["license_type"]
                linhas.append("Tipo: " + ("vitalícia (pagamento único)"
                                          if tipo == "perpetual" else tipo))
            if lic.get("issued_at"):
                linhas.append(f"Emitida em: {lic['issued_at']}")
            if lic.get("maintenance_until"):
                linhas.append(f"Manutenção até: {lic['maintenance_until']} "
                              "(não afeta o uso)")
            status.text = "\n".join(linhas)
            status.color = (self.theme["success"] if gate.is_active()
                            else self.theme["text_muted"])

        def sucesso(res):
            refresh()
            self._refresh_license_ui()
            status.text = ("Licença ativada. Uso vitalício liberado, inclusive "
                           "offline. Abrindo o sistema...")
            status.color = self.theme["success"]
            Clock.schedule_once(lambda _dt: self.show_module(None), 1.2)

        def export_req(_b):
            from cryptography.hazmat.primitives.serialization import load_pem_private_key
            ident, storage = identity_or_none()
            if ident is None:
                status.text = ("Sem armazenamento seguro: nenhuma identidade foi "
                               "criada e nada foi salvo em texto puro. Configure "
                               "keyring/secret-tool (ou use "
                               "KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1 em teste).")
                status.color = self.theme["error"]
                return
            try:
                pem = storage.get_secret(ident["account"])
                priv = load_pem_private_key(pem.encode("utf-8"), password=None)
                req = lic_mod.build_activation_request(
                    device_public_key_b64=ident["public_key_b64"],
                    device_id=ident["device_id"], app_version="0.1.0")
                signed = lic_mod.sign_activation_request(req, priv)
                dest = Path.home() / "korvetlia-activation.req"
                dest.write_text(json.dumps(signed, indent=2, ensure_ascii=False),
                                encoding="utf-8")
                status.text = (f"Solicitação exportada: {dest}\nEnvie ao emissor "
                               "para receber a licença. Sua chave privada nunca "
                               "sai desta instalação.")
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e)
                status.color = self.theme["error"]

        cola = self._input(
            multiline=True, hint_text="Cole aqui a chave de licença (.lic) recebida",
            size_hint_y=None, height=110)
        caminho = self._input(
            text=str(Path.home() / "korvetlia-license.lic"), multiline=False,
            hint_text="Ou informe o caminho do arquivo .lic",
            size_hint_y=None, height=42)

        def ativar_texto(_b):
            if not cola.text.strip():
                status.text = "Cole a chave de licença antes de ativar."
                status.color = self.theme["error"]
                return
            try:
                sucesso(gate.activate(cola.text.strip()))
            except Exception as e:
                status.text = f"Não ativada: {e}"
                status.color = self.theme["error"]

        def ativar_arquivo(_b):
            src = Path(caminho.text.strip())
            if not src.exists():
                status.text = f"Arquivo não encontrado: {src}"
                status.color = self.theme["error"]
                return
            try:
                sucesso(gate.activate(json.loads(src.read_text(encoding="utf-8"))))
            except Exception as e:
                status.text = f"Não ativada: {e}"
                status.color = self.theme["error"]

        def exportar_suporte(_b):
            dest = Path.home() / "korvetlia-suporte.json"
            dest.write_text(json.dumps(gate.support_info(), indent=2,
                                       ensure_ascii=False), encoding="utf-8")
            status.text = f"Diagnóstico exportado: {dest}"
            status.color = self.theme["success"]

        b_req = self._btn(text="1. Exportar solicitação (.req)",
                          size_hint_y=None, height=44)
        b_req.bind(on_press=export_req)
        b_texto = self._btn(text="2. Ativar licença colada",
                            size_hint_y=None, height=44)
        b_texto.bind(on_press=ativar_texto)
        b_arq = self._btn(text="Ativar a partir do arquivo",
                          size_hint_y=None, height=44)
        b_arq.bind(on_press=ativar_arquivo)
        b_sup = self._btn(text="Exportar diagnóstico de suporte",
                          size_hint_y=None, height=40)
        b_sup.bind(on_press=exportar_suporte)

        self.body.add_widget(status)
        self.body.add_widget(b_req)
        self.body.add_widget(cola)
        self.body.add_widget(b_texto)
        self.body.add_widget(caminho)
        self.body.add_widget(b_arq)
        self.body.add_widget(b_sup)
        self.body.add_widget(self._wrap_label(
            "A aquisição é feita pelos canais oficiais da Korvetlia Labs. "
            "Após a ativação, o programa funciona offline indefinidamente; "
            "reinstalar ou trocar de computador usa o processo de recuperação "
            "documentado.", height=56, color=self.theme["text_muted"]))
        refresh()

    def _show_settings(self):
        from app import __version__
        self.body.add_widget(Image(source=str(branding.LOGO),
                                   size_hint_y=None, height=130,
                                   fit_mode="contain"))
        self.body.add_widget(self._lbl(
            text=f"Korvetlia Suite {__version__} - software proprietario Korvetlia Labs",
            size_hint_y=None, height=28, halign="center",
            color=self.theme["text_muted"]))
        status = self._lbl(text="", size_hint_y=None, height=60)
        def backup(_b):
            from pathlib import Path
            dest = Path.home() / "korvetlia-backup.zip"
            try:
                self.db.backup_zip(dest)
                status.text = f"Backup gerado: {dest}"
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e)
                status.color = self.theme["error"]
        btn = self._btn(text=translate("common.backup", self.locale),
                     size_hint_y=None, height=44)
        btn.bind(on_press=backup)
        ic = self.db.integrity_check()
        self.body.add_widget(self._lbl(
            text=f"Banco: {self.db.path}\nSchema: {ic['schema_version']} | "
                 f"Integridade: {ic['integrity_check']} | FK: {ic['foreign_key_violations']} violacoes",
            size_hint_y=None, height=72))
        self.body.add_widget(btn)
        self.body.add_widget(status)
        self.body.add_widget(self._lbl(
            text="Nunca sincronize o arquivo do banco via nuvem de arquivos; use o ZIP.",
            size_hint_y=None, height=40))
