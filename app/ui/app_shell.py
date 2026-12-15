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
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

from app.application.i18n import translate
from app.domain import schema_def
from app.domain.calculations import (
    cac, juros_compostos, margem_lucro, ponto_equilibrio, preco_por_margem,
    preco_por_markup, ticket_medio,
)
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
        self.theme = resolve_theme(self.theme_mode)

    # ---------- construcao ----------
    def build(self):
        self.root_box = BoxLayout(orientation="horizontal")
        self.sidebar = BoxLayout(orientation="vertical", size_hint=(0.22, 1))
        self.sidebar.add_widget(Label(text="K  Korvetlia Suite", bold=True,
                                      size_hint_y=None, height=48,
                                      color=self.theme["accent"]))
        self.nav_buttons = {}
        for key, entity in MODULES:
            btn = Button(text=translate(key, self.locale), size_hint_y=None, height=38)
            btn.bind(on_press=lambda _b, e=entity: self.show_module(e))
            self.nav_buttons[entity] = btn
            self.sidebar.add_widget(btn)
        # Sidebar rolavel (39+ modulos nao cabem sem rolagem em telas baixas).
        self.sidebar_scroll = ScrollView(size_hint=(0.22, 1))
        self.sidebar_scroll.add_widget(self.sidebar)
        self.content = BoxLayout(orientation="vertical", size_hint=(0.78, 1))
        self.topbar = BoxLayout(size_hint_y=None, height=44)
        self.crumb = Label(text=f"Korvetlia Suite / {translate('nav.dashboard', self.locale)}",
                           bold=True, size_hint_x=0.4)
        self.topbar.add_widget(self.crumb)
        self.global_search = TextInput(multiline=False, hint_text="Busca global (nome/codigo)",
                                       size_hint_x=0.45)
        busca_btn = Button(text="Buscar", size_hint_x=0.15)
        busca_btn.bind(on_press=lambda _b: self._run_global_search())
        self.topbar.add_widget(self.global_search)
        self.topbar.add_widget(busca_btn)
        self.search_results = Label(text="", size_hint_y=None, height=0)
        self.body = BoxLayout(orientation="vertical")
        self.content.add_widget(self.topbar)
        self.content.add_widget(self.search_results)
        self.content.add_widget(self.body)
        self.root_box.add_widget(self.sidebar_scroll)
        self.root_box.add_widget(self.content)
        self._apply_width(Window.width or 1024)
        Window.bind(size=lambda _w, size: self._apply_width(size[0]))
        Clock.schedule_once(lambda _dt: self.show_module(None), 0.1)
        return self.root_box

    def _apply_width(self, width):
        narrow = width < 720
        if narrow:
            self.sidebar.orientation = "horizontal"
            self.sidebar_scroll.size_hint = (1, None)
            self.sidebar_scroll.height = 44
            self.sidebar.size_hint = (None, 1)
            self.sidebar.width = max(len(MODULES) * 150, width)
            self.content.size_hint = (1, 0.92)
            self.root_box.orientation = "vertical"
        else:
            self.sidebar.orientation = "vertical"
            self.sidebar.size_hint = (1, None)
            self.sidebar_scroll.size_hint = (0.22, 1)
            self.content.size_hint = (0.78, 1)
            self.root_box.orientation = "horizontal"

    def _run_global_search(self):
        q = self.global_search.text.strip()
        results = self.service.search_global(q, limit=15)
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
        self.body.clear_widgets()
        key = next((k for k, e in MODULES if e == entity), "nav.dashboard")
        self.crumb.text = f"Korvetlia Suite / {translate(key, self.locale)}"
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
        box.add_widget(Label(text=title, bold=True, color=self.theme["text_muted"]))
        box.add_widget(Label(text=str(value), font_size=22, bold=True,
                             color=self.theme["text"]))
        return box

    def _show_dashboard(self):
        d = self.service.dashboard()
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
        self.body.add_widget(Label(
            text=(f"Clientes: {d['clientes_total']}  |  Leads: {d['leads_total']}  |  "
                  f"Oportunidades abertas: {d['oportunidades_abertas']}  |  "
                  f"Pipeline ponderado (R$): {d['pipeline_ponderado_cents'] / 100:.2f}  |  "
                  f"A receber (R$): {d['a_receber_cents'] / 100:.2f}  |  "
                  f"A pagar (R$): {d['a_pagar_cents'] / 100:.2f}"),
            size_hint_y=None, height=64))
        self.body.add_widget(Label(text=d["nota"], size_hint_y=None, height=48))
        inad = d.get("inadimplencia") or {}
        self.body.add_widget(Label(
            text=(f"Inadimplencia (ref {inad.get('referencia','')}): "
                  f"R$ {inad.get('a_receber_vencido','0,00')} em "
                  f"{inad.get('titulos_receber_vencidos',0)} titulos | "
                  f"Taxa: {inad.get('taxa_inadimplencia_pct','0')}%"),
            size_hint_y=None, height=36))
        self.body.add_widget(self._chart_widget(self.service.revenue_by_month(6)))

    def _chart_widget(self, series):
        """Grafico de barras leve (canvas) — receita mensal, sem dependencias."""
        from kivy.graphics import Color, Rectangle
        chart = Widget(size_hint_y=None, height=170)
        self.chart_widget = chart
        self.chart_series = series
        labels = Label(text="  ".join(s["mes"] for s in series),
                       size_hint_y=None, height=24) if series else \
            Label(text="Sem vendas no periodo.", size_hint_y=None, height=24)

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
            row.add_widget(Label(text=fname, size_hint_x=0.3))
            ti = TextInput(multiline=False, hint_text=fname)
            inputs[fname] = ti
            row.add_widget(ti)
            form.add_widget(row)
        status = Label(text="", size_hint_y=None, height=36,
                       color=self.theme["error"])
        search_box = TextInput(multiline=False, hint_text="Filtrar lista (titulo/codigo)...",
                               size_hint_y=None, height=40)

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
            rows = self.db.list(entity, limit=200)
            shown = 0
            for rec in rows:
                titulo = str(rec.get(title_f) or "")
                if q and q not in titulo.lower() \
                        and q not in str(rec.get("codigo") or "").lower():
                    continue
                shown += 1
                row = BoxLayout(size_hint_y=None, height=36)
                edit_btn = Button(
                    text=f"{rec.get('codigo','')}  {titulo}",
                    halign="left", size_hint_x=0.82)
                edit_btn.bind(on_press=lambda _b, r=rec: load_for_edit(r))
                arch_btn = Button(text="Arquivar", size_hint_x=0.18)
                arch_btn.bind(on_press=lambda _b, r=rec, b=arch_btn:
                              self._archive_two_step(entity, r, b, status))
                row.add_widget(edit_btn)
                row.add_widget(arch_btn)
                lst.add_widget(row)
            if shown == 0:
                lst.add_widget(Label(text=translate("common.empty", self.locale),
                                     size_hint_y=None, height=36))

        btn = Button(text=translate("common.add", self.locale), size_hint_y=None, height=42)
        btn.bind(on_press=save)
        search_box.bind(text=refresh_list)
        self.body.add_widget(form)
        self.body.add_widget(btn)
        self.body.add_widget(search_box)
        self.body.add_widget(status)
        scroll = ScrollView(size_hint=(1, 0.55))
        lst = BoxLayout(orientation="vertical", size_hint_y=None)
        lst.bind(minimum_height=lst.setter("height"))
        scroll.add_widget(lst)
        self.body.add_widget(scroll)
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

    def _show_calculators(self):
        # Entradas genericas A/B/C reutilizadas pelas calculadoras expostas.
        # Todas as 31 funcoes vivem em app/domain/calculations.py (testadas);
        # esta tela expoe as principais com formula+premissas lado a lado.
        in_a = TextInput(text="55.00", multiline=False, hint_text="Valor A")
        in_b = TextInput(text="40", multiline=False, hint_text="Valor B (%)")
        in_c = TextInput(text="100", multiline=False, hint_text="Valor C")
        out = Label(text="", size_hint_y=None, height=110)

        def run(fn):
            def pressed(_b):
                try:
                    r = fn(in_a.text, in_b.text, in_c.text)
                    if isinstance(r, dict) and "resultado" in r:
                        out.text = (f"{r.get('calculadora','calc')}: {r['resultado']}\n"
                                    f"Formula: {r.get('formula','')}\n"
                                    f"Premissas: {r.get('premissas','')}")
                    else:
                        out.text = str(r)
                except Exception as e:
                    out.text = str(e)
            return pressed

        botoes = [
            ("Preço por margem (A=custo, B=margem%)",
             lambda a, b, c: preco_por_margem(a, b)),
            ("Preço por markup (A=custo, B=markup%)",
             lambda a, b, c: preco_por_markup(a, b)),
            ("Margem de lucro (A=preço, C=custo)",
             lambda a, b, c: margem_lucro(a, c)),
            ("Ponto de equilíbrio (A=fixos, B=preço, C=custo var.)",
             lambda a, b, c: ponto_equilibrio(a, b, c)),
            ("Ticket médio (A=receita, C=nº vendas)",
             lambda a, b, c: ticket_medio(a, c)),
            ("CAC (A=custo aquisição, C=clientes novos)",
             lambda a, b, c: cac(a, c)),
            ("Juros compostos (A=capital, B=taxa%, C=períodos)",
             lambda a, b, c: juros_compostos(a, b, int(float(c)))),
        ]
        self.body.add_widget(Label(text="Valor A (custo/preço/receita/capital)"))
        self.body.add_widget(in_a)
        self.body.add_widget(Label(text="Valor B (margem/markup % ou taxa)"))
        self.body.add_widget(in_b)
        self.body.add_widget(Label(text="Valor C (custo/preço var./nº/períodos)"))
        self.body.add_widget(in_c)
        for rotulo, fn in botoes:
            btn = Button(text=rotulo, size_hint_y=None, height=40)
            btn.bind(on_press=run(fn))
            self.body.add_widget(btn)
        self.body.add_widget(out)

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
            self.body.add_widget(Label(text=ln, size_hint_y=None, height=36,
                                       halign="left", text_size=(self.body.width - 16, None)))

    def _show_io(self):
        from pathlib import Path
        status = Label(text="", size_hint_y=None, height=96)
        path_in = TextInput(multiline=False, hint_text="Caminho do .xlsx para importar",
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
            b = Button(text=txt, size_hint_y=None, height=44)
            b.bind(on_press=fn)
            self.body.add_widget(b)
        self.body.add_widget(path_in)
        self.body.add_widget(status)
        self.body.add_widget(Label(
            text="Faca backup ZIP antes de importar. Arquivos sao tratados como nao confiaveis.",
            size_hint_y=None, height=36))

    def _show_licensing(self):
        """Licenciamento offline: estado, .req da instalacao e importacao .lic.

        Falhas aqui NUNCA bloqueiam banco, backup ou exportacao (secao 9).
        """
        import json
        import os
        from pathlib import Path

        from app.infrastructure import licensing as lic_mod
        from app.infrastructure.secure_storage import (
            FileSecureStorage,
            SecureStorageUnavailable,
            get_default_storage,
        )

        data_dir = Path(self.db.path).parent
        status = Label(text="", size_hint_y=None, height=110)

        def storage_or_none():
            try:
                return get_default_storage()
            except SecureStorageUnavailable:
                if os.environ.get("KORVETLIA_ALLOW_INSECURE_DEV_STORAGE") == "1":
                    return FileSecureStorage(data_dir, allow_insecure_dev=True)
                return None

        def identity_or_none():
            storage = storage_or_none()
            if storage is None:
                return None, None
            try:
                ident = lic_mod.get_or_create_installation_identity(storage)
                return ident, storage
            except Exception:
                return None, storage

        def refresh():
            ident, _storage = identity_or_none()
            lic_path = data_dir / "license.lic"
            lines = []
            if ident:
                lines.append(f"Instalacao: {ident['device_id']}")
            else:
                lines.append("Instalacao: armazenamento seguro indisponivel "
                             "(ver docs/licensing/KEY_MANAGEMENT.md)")
            if not lic_path.exists():
                lines.append("Estado: SEM LICENCA — exporte a solicitacao (.req) "
                             "e importe o arquivo .lic recebido do emissor.")
            else:
                try:
                    lic = json.loads(lic_path.read_text(encoding="utf-8"))
                    res = lic_mod.verify_license(
                        lic, device_public_key=(ident or {}).get("public_key_b64", ""))
                    lines.append(f"Estado: {res['status']} ({res.get('reason','')})")
                    if lic.get("licensee_reference"):
                        lines.append(f"Titular: {lic['licensee_reference']}")
                    if lic.get("edition"):
                        lines.append(f"Edicao: {lic['edition']} | Recursos: "
                                     f"{', '.join(res.get('features') or [])}")
                    if lic.get("issued_at"):
                        lines.append(f"Emitida em: {lic['issued_at']}")
                    if lic.get("maintenance_until"):
                        lines.append(f"Manutencao ate: {lic['maintenance_until']} "
                                     f"(uso: {'valida' if res.get('maintenance_valid') else 'vencida — uso continua liberado'})")
                except Exception as e:
                    lines.append(f"Estado: INVALIDA ({e})")
            status.text = "\n".join(lines)

        def export_req(_b):
            from cryptography.hazmat.primitives.serialization import load_pem_private_key
            ident, storage = identity_or_none()
            if ident is None:
                status.text = ("Sem armazenamento seguro: a identidade nao foi "
                               "criada e NADA foi salvo em texto puro. Configure "
                               "keyring/secret-tool ou (dev) "
                               "KORVETLIA_ALLOW_INSECURE_DEV_STORAGE=1.")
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
                status.text = f"Solicitacao exportada: {dest}\nEnvie ao emissor para receber a .lic. Sua chave privada nunca sai da instalacao."
                status.color = self.theme["success"]
            except Exception as e:
                status.text = str(e)
                status.color = self.theme["error"]

        lic_path_input = TextInput(
            text=str(Path.home() / "korvetlia-license.lic"), multiline=False,
            hint_text="Caminho do arquivo .lic recebido", size_hint_y=None, height=42)

        def import_lic(_b):
            src = Path(lic_path_input.text.strip())
            if not src.exists():
                status.text = f"Arquivo nao encontrado: {src}"
                status.color = self.theme["error"]
                return
            try:
                lic = json.loads(src.read_text(encoding="utf-8"))
                ident, _s = identity_or_none()
                res = lic_mod.verify_license(
                    lic, device_public_key=(ident or {}).get("public_key_b64", ""))
                if res["status"] in ("VALIDA", "MANUTENCAO_VENCIDA"):
                    (data_dir / "license.lic").write_bytes(src.read_bytes())
                    status.text = f"Licenca ativada ({res['status']}). Uso e dados liberados."
                    status.color = self.theme["success"]
                else:
                    status.text = f"Nao ativada: {res['status']} — {res.get('reason','')}"
                    status.color = self.theme["error"]
                refresh()
            except Exception as e:
                status.text = str(e)
                status.color = self.theme["error"]

        b1 = Button(text="Exportar solicitação (.req)", size_hint_y=None, height=44)
        b1.bind(on_press=export_req)
        b2 = Button(text="Importar licença (.lic)", size_hint_y=None, height=44)
        b2.bind(on_press=import_lic)
        self.body.add_widget(status)
        self.body.add_widget(b1)
        self.body.add_widget(lic_path_input)
        self.body.add_widget(b2)
        self.body.add_widget(Label(
            text="Sem licenca ativa o sistema continua acessivel (dados, backup e exportacao nao sao bloqueados).",
            size_hint_y=None, height=40))
        refresh()

    def _show_settings(self):
        status = Label(text="", size_hint_y=None, height=60)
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
        btn = Button(text=translate("common.backup", self.locale),
                     size_hint_y=None, height=44)
        btn.bind(on_press=backup)
        ic = self.db.integrity_check()
        self.body.add_widget(Label(
            text=f"Banco: {self.db.path}\nSchema: {ic['schema_version']} | "
                 f"Integridade: {ic['integrity_check']} | FK: {ic['foreign_key_violations']} violacoes",
            size_hint_y=None, height=72))
        self.body.add_widget(btn)
        self.body.add_widget(status)
        self.body.add_widget(Label(
            text="Nunca sincronize o arquivo do banco via nuvem de arquivos; use o ZIP.",
            size_hint_y=None, height=40))
