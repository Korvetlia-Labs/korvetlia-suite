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
from app.domain.calculations import preco_por_margem, preco_por_markup
from app.ui.theme import resolve_theme

# (rotulo i18n, entidade) — telas genericas derivadas do contrato canonico.
MODULES = [
    ("nav.dashboard", None),
    ("nav.clients", "CLIENTES"),
    ("nav.contacts", "CONTATOS"),
    ("nav.leads", "LEADS"),
    ("nav.opportunities", "OPORTUNIDADES"),
    ("nav.products", "PRODUTOS"),
    ("nav.services", "SERVICOS"),
    ("nav.sales", "VENDAS"),
    ("nav.quotes", "ORCAMENTOS"),
    ("nav.finance", "TITULOS_FINANCEIROS"),
    ("nav.inventory", "MOVIMENTACOES_ESTOQUE"),
    ("nav.purchases", "COMPRAS"),
    ("nav.suppliers", "FORNECEDORES"),
    ("nav.agenda", "AGENDAMENTOS"),
    ("nav.team", "EQUIPE"),
    ("nav.tasks", "TAREFAS"),
    ("nav.templates", "TEMPLATES"),
    ("nav.kits", "KITS"),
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
    wanted = [f for f in db_fields if f in spec and spec[f]["type"]
              in ("text", "longtext", "email", "phone", "int", "money_cents",
                  "date", "datetime", "decimal", "percent")]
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
        self.content = BoxLayout(orientation="vertical", size_hint=(0.78, 1))
        self.topbar = BoxLayout(size_hint_y=None, height=44)
        self.topbar.add_widget(Label(text=translate("nav.dashboard", self.locale), bold=True))
        self.body = BoxLayout(orientation="vertical")
        self.content.add_widget(self.topbar)
        self.content.add_widget(self.body)
        self.root_box.add_widget(self.sidebar)
        self.root_box.add_widget(self.content)
        self._apply_width(Window.width or 1024)
        Window.bind(size=lambda _w, size: self._apply_width(size[0]))
        Clock.schedule_once(lambda _dt: self.show_module(None), 0.1)
        return self.root_box

    def _apply_width(self, width):
        narrow = width < 720
        if narrow:
            self.sidebar.orientation = "horizontal"
            self.sidebar.size_hint = (1, None)
            self.sidebar.height = 44
            self.root_box.orientation = "vertical"
        else:
            self.sidebar.orientation = "vertical"
            self.sidebar.size_hint = (0.22, 1)
            self.root_box.orientation = "horizontal"

    # ---------- telas ----------
    def show_module(self, entity):
        self.body.clear_widgets()
        if entity is None:
            self._show_dashboard()
        elif entity == "__calculators__":
            self._show_calculators()
        elif entity == "__backup__":
            self._show_settings()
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

    def _show_entity(self, entity: str):
        spec = schema_def.ENTITIES[entity]
        title_f = _title_field(entity)
        fields = _form_fields(entity, list(spec["fields"].keys())
                              if isinstance(spec["fields"], dict) else
                              [f["name"] for f in spec["fields"]])
        inputs = {}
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
                "CONTATOS": {"cliente_id": ""},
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
                rec = self.db.insert(entity, merged)
                status.text = f"Salvo: {rec.get('codigo', '')}"
                status.color = self.theme["success"]
                self._show_entity(entity)
            except Exception as e:  # erro catalogado exibido ao usuario
                status.text = str(e)
                status.color = self.theme["error"]

        btn = Button(text=translate("common.add", self.locale), size_hint_y=None, height=42)
        btn.bind(on_press=save)
        self.body.add_widget(form)
        self.body.add_widget(btn)
        self.body.add_widget(status)
        scroll = ScrollView(size_hint=(1, 0.55))
        lst = BoxLayout(orientation="vertical", size_hint_y=None)
        lst.bind(minimum_height=lst.setter("height"))
        rows = self.db.list(entity, limit=100)
        if not rows:
            lst.add_widget(Label(text=translate("common.empty", self.locale),
                                 size_hint_y=None, height=36))
        for rec in rows:
            label = f"{rec.get('codigo','')}  {rec.get(title_f,'') or ''}"
            lst.add_widget(Label(text=label, size_hint_y=None, height=30,
                                 halign="left", text_size=(self.body.width - 20, None)))
        scroll.add_widget(lst)
        self.body.add_widget(scroll)

    def _show_calculators(self):
        custo = TextInput(text="55.00", multiline=False, hint_text="Custo")
        margem = TextInput(text="40", multiline=False, hint_text="Margem %")
        out = Label(text="", size_hint_y=None, height=80)
        def calc(_b):
            try:
                r1 = preco_por_margem(custo.text, margem.text)
                r2 = preco_por_markup(custo.text, margem.text)
                out.text = (f"Preco por margem: R$ {r1['resultado']}\n"
                            f"Preco por markup: R$ {r2['resultado']}\n"
                            f"Formula: {r1['formula']} | Premissas: {r1['premissas']}")
            except Exception as e:
                out.text = str(e)
        btn = Button(text="Calcular", size_hint_y=None, height=42)
        btn.bind(on_press=calc)
        for w in (Label(text="Custo total (R$)"), custo,
                  Label(text="Margem/markup %"), margem, btn, out):
            self.body.add_widget(w)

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
