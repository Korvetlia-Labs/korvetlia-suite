"""Servicos de aplicacao / casos de uso (secao 15.1).

A API interna do produto eh esta camada: UI, importadores, exportadores,
relatorios e conectores a chamam. Regras de negocio nunca ficam na UI.
"""

import json
from decimal import Decimal

from app.domain.errors import KorvetliaError
from app.domain.money import from_cents, split_installments, to_cents
from app.infrastructure.database import Database, now_iso

OUT_STOCK = {"SAIDA", "PERDA", "AVARIA"}


class KorvetliaService:
    def __init__(self, db: Database):
        self.db = db

    # ---------- helpers ----------
    def _items_total(self, entity_items: str, fk_field: str, parent_id: str) -> int:
        total = 0
        for it in self.db.list(entity_items, filters={fk_field: parent_id}, limit=10000):
            qty = it.get("quantidade") or Decimal(1)
            price = int(it.get("preco_unitario_cents") or 0)
            disc = int(it.get("desconto_item_cents") or 0)
            total += int(Decimal(price) * Decimal(str(qty))) - disc
        return total

    def quote_items(self, quote_id):
        return self.db.list("ITENS_ORCAMENTO", filters={"orcamento_id": quote_id}, limit=10000)

    def sale_items(self, sale_id):
        return self.db.list("ITENS_VENDA", filters={"venda_id": sale_id}, limit=10000)

    # ---------- comercial ----------
    def convert_quote_to_sale(self, quote_id: str, *, seller_id=None, channel=None) -> dict:
        """Converte orcamento aprovado em venda, com snapshot dos itens."""
        quote = self.db.get("ORCAMENTOS", quote_id)
        if not quote:
            raise KorvetliaError("CRM-OPP-001", f"Orcamento nao encontrado: {quote_id}")
        if quote["status"] not in ("APROVADO", "RASCUNHO", "ENVIADO"):
            raise KorvetliaError("CRM-OPP-001",
                                 f"Orcamento em status {quote['status']} nao pode ser convertido.")
        items = self.quote_items(quote_id)
        sale = self.db.insert("VENDAS", {
            "cliente_id": quote.get("cliente_id"),
            "oportunidade_id": quote.get("oportunidade_id"),
            "vendedor_id": seller_id or quote.get("vendedor_id"),
            "orcamento_origem_id": quote_id,
            "data": now_iso()[:10],
            "status": "CONFIRMADA",
            "canal": channel or quote.get("canal"),
            "desconto_cents": quote.get("desconto_cents") or 0,
            "frete_cents": quote.get("frete_cents") or 0,
            "snapshot_json": json.dumps(
                [{"descricao": i.get("descricao_snapshot"),
                  "preco_unitario_cents": i.get("preco_unitario_cents"),
                  "quantidade": str(i.get("quantidade"))} for i in items],
                ensure_ascii=False),
        })
        for it in items:
            self.db.insert("ITENS_VENDA", {
                "venda_id": sale["id"],
                "produto_id": it.get("produto_id"),
                "servico_id": it.get("servico_id"),
                "descricao_snapshot": it.get("descricao_snapshot"),
                "quantidade": it.get("quantidade") or Decimal(1),
                "unidade": it.get("unidade") or "UN",
                "preco_unitario_cents": it.get("preco_unitario_cents") or 0,
                "custo_unitario_cents": it.get("custo_unitario_cents") or 0,
            })
        self.db.update("ORCAMENTOS", quote_id, {"status": "CONVERTIDO"})
        return self.db.get("VENDAS", sale["id"])

    def finalize_sale(self, sale_id: str, *, move_stock=True, create_commission=True) -> dict:
        """Finaliza venda: snapshot, baixa de estoque (produtos) e comissao."""
        sale = self.db.get("VENDAS", sale_id)
        if not sale:
            raise KorvetliaError("CRM-CLI-001", f"Venda nao encontrada: {sale_id}")
        items = self.sale_items(sale_id)
        total_cents = self._items_total("ITENS_VENDA", "venda_id", sale_id)
        total_cents += int(sale.get("acrescimo_cents") or 0) + int(sale.get("frete_cents") or 0)
        total_cents -= int(sale.get("desconto_cents") or 0)
        if move_stock:
            for it in items:
                if it.get("produto_id"):
                    self.register_stock_movement(
                        it["produto_id"], "SAIDA", it.get("quantidade") or Decimal(1),
                        custo_unitario_cents=it.get("custo_unitario_cents") or 0,
                        referencia_tipo="VENDA", referencia_id=sale_id,
                        allow_negative=False)
        snapshot = {
            "total_cents": total_cents,
            "total": str(from_cents(total_cents)),
            "itens": [{"descricao": i.get("descricao_snapshot"),
                       "quantidade": str(i.get("quantidade")),
                       "preco_unitario_cents": i.get("preco_unitario_cents")} for i in items],
            "finalizado_em": now_iso(),
        }
        updated = self.db.update("VENDAS", sale_id, {
            "status": "FATURADA",
            "snapshot_json": json.dumps(snapshot, ensure_ascii=False)})
        if create_commission and sale.get("vendedor_id"):
            self.create_commission_for_sale(updated)
        return updated

    def create_receivable_for_sale(self, sale_id: str, installments: int = 1,
                                   due_date: str = "", description: str = "") -> list[dict]:
        sale = self.db.get("VENDAS", sale_id)
        if not sale:
            raise KorvetliaError("CRM-CLI-001", f"Venda nao encontrada: {sale_id}")
        total = self._items_total("ITENS_VENDA", "venda_id", sale_id)
        total += int(sale.get("acrescimo_cents") or 0) + int(sale.get("frete_cents") or 0)
        total -= int(sale.get("desconto_cents") or 0)
        parts = split_installments(total, installments)
        titles = []
        for idx, part in enumerate(parts, 1):
            titles.append(self.db.insert("TITULOS_FINANCEIROS", {
                "tipo": "RECEBER",
                "descricao": description or f"Venda {sale.get('codigo','')}",
                "cliente_id": sale.get("cliente_id"),
                "venda_id": sale_id,
                "valor_total_cents": part,
                "valor_liquido_cents": part,
                "data_emissao": now_iso()[:10],
                "data_vencimento": due_date or now_iso()[:10],
                "data_competencia": now_iso()[:10],
                "numero_parcela": idx,
                "total_parcelas": installments,
                "status": "ABERTO",
            }))
        return titles

    # ---------- estoque ----------
    def stock_balance(self, product_id: str) -> Decimal:
        rows = self.db.list("MOVIMENTACOES_ESTOQUE",
                            filters={"produto_id": product_id}, limit=100000)
        balance = Decimal(0)
        for r in rows:
            qty = Decimal(str(r.get("quantidade") or 0))
            if r["tipo"] in ("ENTRADA", "DEVOLUCAO"):
                balance += qty
            elif r["tipo"] in OUT_STOCK:
                balance -= qty
            elif r["tipo"] == "AJUSTE":
                balance = qty  # ajuste define o saldo contado
            elif r["tipo"] == "TRANSFERENCIA":
                balance += qty
            elif r["tipo"] == "INVENTARIO":
                balance = qty
        return balance

    def register_stock_movement(self, product_id: str, tipo: str, quantidade,
                                *, custo_unitario_cents=0, referencia_tipo="",
                                referencia_id=None, compra_id=None,
                                allow_negative=False, observacao="") -> dict:
        qty = Decimal(str(quantidade))
        if qty <= 0 and tipo != "AJUSTE":
            raise KorvetliaError("EST-MOV-001", "Quantidade deve ser positiva.")
        product = self.db.get("PRODUTOS", product_id)
        if not product:
            raise KorvetliaError("EST-MOV-001", f"Produto nao encontrado: {product_id}")
        if tipo in OUT_STOCK and not allow_negative:
            if self.stock_balance(product_id) - qty < 0:
                raise KorvetliaError("EST-SAL-001",
                                     "Saldo insuficiente para a saida solicitada.")
        data = {"produto_id": product_id, "tipo": tipo, "quantidade": qty,
                "custo_unitario_cents": int(custo_unitario_cents),
                "data_hora": now_iso(), "observacao": observacao}
        if referencia_tipo:
            data["referencia_tipo"] = referencia_tipo
        if referencia_id:
            data["referencia_id"] = referencia_id
        if compra_id:
            data["compra_id"] = compra_id
        return self.db.insert("MOVIMENTACOES_ESTOQUE", data)

    def low_stock_products(self) -> list[dict]:
        out = []
        for p in self.db.list("PRODUTOS", limit=100000):
            bal = self.stock_balance(p["id"])
            mn = Decimal(str(p.get("estoque_minimo") or 0))
            if mn > 0 and bal <= mn:
                out.append({"produto": p, "saldo": bal, "minimo": mn})
        return out

    # ---------- financeiro ----------
    def title_paid_cents(self, title_id: str) -> int:
        total = 0
        for liq in self.db.list("LIQUIDACOES_FINANCEIRAS",
                                filters={"titulo_id": title_id}, limit=100000):
            if not liq.get("estornada"):
                total += int(liq.get("valor_pago_cents") or 0)
        return total

    def settle_title(self, title_id: str, amount_cents: int, *, account_id=None,
                     settlement_date=None, cash_date=None, forma_pagamento="",
                     juros_cents=0, multa_cents=0, desconto_cents=0) -> dict:
        title = self.db.get("TITULOS_FINANCEIROS", title_id)
        if not title:
            raise KorvetliaError("FIN-PAG-001", f"Titulo nao encontrado: {title_id}")
        if title["status"] in ("QUITADO", "CANCELADO", "ESTORNADO"):
            raise KorvetliaError("FIN-PAG-001", f"Titulo {title['status']} nao aceita liquidacao.")
        total = int(title.get("valor_total_cents") or 0)
        net = int(title.get("valor_liquido_cents") or total)
        paid = self.title_paid_cents(title_id)
        if paid + int(amount_cents) > net:
            raise KorvetliaError(
                "FIN-PAG-001",
                f"Liquidacao excede o saldo (pago {paid} + novo {amount_cents} > liquido {net}).")
        liq = self.db.insert("LIQUIDACOES_FINANCEIRAS", {
            "titulo_id": title_id, "conta_id": account_id,
            "data_liquidacao": settlement_date or now_iso()[:10],
            "data_caixa": cash_date or settlement_date or now_iso()[:10],
            "valor_pago_cents": int(amount_cents),
            "juros_cobrado_cents": int(juros_cents),
            "multa_cobrada_cents": int(multa_cents),
            "desconto_concedido_cents": int(desconto_cents),
            "forma_pagamento": forma_pagamento,
        })
        new_paid = self.title_paid_cents(title_id)
        status = "QUITADO" if new_paid >= net else "PARCIAL"
        self.db.update("TITULOS_FINANCEIROS", title_id, {"status": status})
        return liq

    def transfer_accounts(self, origin_id: str, destination_id: str,
                          amount_cents: int, date: str, description: str = "") -> dict:
        if origin_id == destination_id:
            raise KorvetliaError("FIN-TRF-001", "Conta de origem e destino devem diferir.")
        if int(amount_cents) <= 0:
            raise KorvetliaError("FIN-TRF-001", "Valor da transferencia deve ser positivo.")
        return self.db.insert("TRANSFERENCIAS", {
            "conta_origem_id": origin_id, "conta_destino_id": destination_id,
            "valor_cents": int(amount_cents), "data": date, "data_caixa": date,
            "descricao": description, "efeito_resultado": False})

    def account_balance_cents(self, account_id: str) -> int:
        acct = self.db.get("CONTAS_FINANCEIRAS", account_id)
        if not acct:
            raise KorvetliaError("FIN-TRF-001", f"Conta nao encontrada: {account_id}")
        balance = int(acct.get("saldo_inicial_cents") or 0)
        for t in self.db.list("TITULOS_FINANCEIROS", filters={"conta_id": account_id}, limit=100000):
            pass  # titulos nao movem saldo diretamente; liquidacoes sim (abaixo)
        for liq in self.db.list("LIQUIDACOES_FINANCEIRAS", filters={"conta_id": account_id}, limit=100000):
            if liq.get("estornada"):
                continue
            title = self.db.get("TITULOS_FINANCEIROS", liq["titulo_id"])
            if title and title["tipo"] == "RECEBER":
                balance += int(liq.get("valor_pago_cents") or 0)
            elif title:
                balance -= int(liq.get("valor_pago_cents") or 0)
        for tr in self.db.list("TRANSFERENCIAS", limit=100000):
            if tr["conta_origem_id"] == account_id:
                balance -= int(tr.get("valor_cents") or 0)
            if tr["conta_destino_id"] == account_id:
                balance += int(tr.get("valor_cents") or 0)
        for ap in self.db.list("APORTES_RETIRADAS", filters={"conta_id": account_id}, limit=100000):
            if ap["tipo"] in ("APORTE",):
                balance += int(ap.get("valor_cents") or 0)
            elif ap["tipo"] in ("RETIRADA", "PROLABORE"):
                balance -= int(ap.get("valor_cents") or 0)
        return balance

    # ---------- comissoes ----------
    def create_commission_for_sale(self, sale: dict) -> dict | None:
        seller = sale.get("vendedor_id")
        if not seller:
            return None
        total = self._items_total("ITENS_VENDA", "venda_id", sale["id"])
        rules = self.db.list("REGRAS_COMISSAO", filters={"equipe_id": seller}, limit=1000)
        if not rules:
            return None
        rule = rules[0]
        from app.domain.calculations import comissao
        res = comissao(total, rule["tipo"], valor_pct=rule.get("valor_pct") or 0,
                       valor_fixo_cents=rule.get("valor_fixo_cents") or 0,
                       meta_cents=rule.get("meta_cents"),
                       base_total_cents=total, bonus_cents=rule.get("bonus_cents") or 0)
        valor_cents = to_cents(res["resultado"])
        return self.db.insert("COMISSOES", {
            "equipe_id": seller, "regra_id": rule["id"], "venda_id": sale["id"],
            "base_cents": total, "valor_cents": valor_cents,
            "data_calculo": now_iso()[:10]})

    # ---------- compras ----------
    def receive_purchase_item(self, purchase_item_id: str, quantity_received) -> dict:
        item = self.db.get("ITENS_COMPRA", purchase_item_id)
        if not item:
            raise KorvetliaError("EST-MOV-001", f"Item de compra nao encontrado: {purchase_item_id}")
        qty = Decimal(str(quantity_received))
        new_received = Decimal(str(item.get("quantidade_recebida") or 0)) + qty
        updated = self.db.update("ITENS_COMPRA", purchase_item_id,
                                 {"quantidade_recebida": new_received})
        self.register_stock_movement(
            item["produto_id"], "ENTRADA", qty,
            custo_unitario_cents=item.get("custo_unitario_cents") or 0,
            referencia_tipo="COMPRA", compra_id=item.get("compra_id"))
        purchase = self.db.get("COMPRAS", item["compra_id"])
        items = self.db.list("ITENS_COMPRA", filters={"compra_id": item["compra_id"]},
                             limit=10000)
        fully = all(Decimal(str(i.get("quantidade_recebida") or 0)) >=
                    Decimal(str(i.get("quantidade_pedida") or 0)) for i in items)
        if purchase:
            self.db.update("COMPRAS", item["compra_id"],
                           {"status": "RECEBIDA" if fully else "RECEBIDA_PARCIAL"})
        return updated

    # ---------- CRM ----------
    def convert_lead_to_client(self, lead_id: str) -> dict:
        lead = self.db.get("LEADS", lead_id)
        if not lead:
            raise KorvetliaError("CRM-CLI-001", f"Lead nao encontrado: {lead_id}")
        client = self.db.insert("CLIENTES", {
            "nome": lead.get("empresa") or lead["nome"],
            "tipo_pessoa": "FISICA",
            "telefone": lead.get("telefone"), "whatsapp": lead.get("whatsapp"),
            "email": lead.get("email"), "origem": lead.get("origem"),
            "status": "NOVO", "observacoes": lead.get("necessidade") or ""})
        self.db.update("LEADS", lead_id, {"status": "CONVERTIDO", "cliente_id": client["id"]})
        return client

    def weighted_pipeline_cents(self) -> int:
        total = 0
        for opp in self.db.list("OPORTUNIDADES", limit=100000):
            if opp["etapa"] in ("GANHO", "PERDIDO", "POS_VENDA"):
                continue
            prob = Decimal(str(opp.get("probabilidade_pct") or 0))
            val = int(opp.get("valor_estimado_cents") or 0)
            total += int((Decimal(val) * prob / 100).quantize(Decimal(1)))
        return total

    # ---------- templates / kits ----------
    def instantiate_template(self, template_id: str, name: str, cliente_id=None) -> dict:
        tpl = self.db.get("TEMPLATES", template_id)
        if not tpl:
            raise KorvetliaError("TPL-FLD-001", f"Template nao encontrado: {template_id}")
        inst = self.db.insert("TEMPLATE_INSTANCIAS", {
            "template_id": template_id, "nome": name, "cliente_id": cliente_id,
            "status": "ATIVO"})
        for campo in self.db.list("TEMPLATE_CAMPOS",
                                  filters={"template_id": template_id}, limit=10000):
            self.db.insert("TEMPLATE_INSTANCIA_DADOS", {
                "instancia_id": inst["id"], "campo_id": campo["id"],
                "valor_texto": campo.get("valor_padrao") or ""})
        return inst

    def start_kit_execution(self, kit_instancia_id: str, cliente_id=None) -> dict:
        inst = self.db.get("KIT_INSTANCIAS", kit_instancia_id)
        if not inst:
            raise KorvetliaError("KIT-EXEC-001", f"Instancia de kit nao encontrada: {kit_instancia_id}")
        return self.db.insert("KIT_EXECUCOES", {
            "instancia_id": kit_instancia_id,
            "cliente_id": cliente_id or inst.get("cliente_id"),
            "status": "PREPARACAO", "data_inicio": now_iso()})

    def execute_checklist_model(self, modelo_id: str, titulo: str, cliente_id=None) -> dict:
        modelo = self.db.get("CHECKLIST_MODELOS", modelo_id)
        if not modelo:
            raise KorvetliaError("KIT-EXEC-001", f"Checklist nao encontrado: {modelo_id}")
        exe = self.db.insert("CHECKLIST_EXECUCOES", {
            "modelo_id": modelo_id, "cliente_id": cliente_id, "titulo": titulo,
            "status": "EM_ANDAMENTO", "data_inicio": now_iso()})
        for item in self.db.list("CHECKLIST_MODELO_ITENS",
                                 filters={"modelo_id": modelo_id},
                                 order_by="ordem", limit=10000):
            self.db.insert("CHECKLIST_EXECUCAO_ITENS", {
                "execucao_id": exe["id"], "item_modelo_id": item["id"],
                "titulo_snapshot": item["titulo"],
                "obrigatorio_snapshot": bool(item.get("obrigatorio")),
                "status": "PENDENTE"})
        return exe

    def checklist_progress(self, execucao_id: str) -> dict:
        items = self.db.list("CHECKLIST_EXECUCAO_ITENS",
                             filters={"execucao_id": execucao_id}, limit=10000)
        done = sum(1 for i in items if i["status"] == "FEITO"
                   or i["status"] == "NAO_APLICAVEL")
        pct = (Decimal(done) * 100 / Decimal(len(items))) if items else Decimal(0)
        return {"total": len(items), "concluidos": done, "progresso_pct": str(pct)}

    # ---------- dashboard ----------
    def dashboard(self, *, date_from: str = "", date_to: str = "") -> dict:
        sales = self.db.list("VENDAS", limit=100000)
        if date_from:
            sales = [s for s in sales if (s.get("data") or "") >= date_from]
        if date_to:
            sales = [s for s in sales if (s.get("data") or "") <= date_to]
        revenue = 0
        for s in sales:
            if s["status"] in ("CANCELADA", "DEVOLVIDA"):
                continue
            revenue += self._items_total("ITENS_VENDA", "venda_id", s["id"])
            revenue += int(s.get("acrescimo_cents") or 0) + int(s.get("frete_cents") or 0)
            revenue -= int(s.get("desconto_cents") or 0)
        titles_open = [t for t in self.db.list("TITULOS_FINANCEIROS", limit=100000)
                       if t["status"] in ("ABERTO", "PARCIAL")]
        overdue_tasks = [t for t in self.db.list("TAREFAS", limit=100000)
                         if t["status"] in ("PENDENTE", "EM_ANDAMENTO")
                         and t.get("data_vencimento") and t["data_vencimento"] < now_iso()[:10]]
        return {
            "faturamento_cents": revenue,
            "faturamento": str(from_cents(revenue)),
            "vendas_no_periodo": len(sales),
            "ticket_medio_cents": (revenue // len(sales)) if sales else 0,
            "clientes_total": self.db.count("CLIENTES"),
            "leads_total": self.db.count("LEADS"),
            "oportunidades_abertas": sum(
                1 for o in self.db.list("OPORTUNIDADES", limit=100000)
                if o["etapa"] not in ("GANHO", "PERDIDO", "POS_VENDA")),
            "pipeline_ponderado_cents": self.weighted_pipeline_cents(),
            "titulos_em_aberto": len(titles_open),
            "a_receber_cents": sum(int(t.get("valor_liquido_cents") or 0)
                                   - self.title_paid_cents(t["id"])
                                   for t in titles_open if t["tipo"] == "RECEBER"),
            "a_pagar_cents": sum(int(t.get("valor_liquido_cents") or 0)
                                 - self.title_paid_cents(t["id"])
                                 for t in titles_open if t["tipo"] == "PAGAR"),
            "estoque_baixo": len(self.low_stock_products()),
            "tarefas_vencidas": len(overdue_tasks),
            "nota": "Indicadores gerenciais a partir dos dados locais; definicoes em docs/user/indicadores.md.",
            "inadimplencia": self.inadimplencia(),
        }

    # ---------- auditoria 0.1.0: servicos complementares ----------
    def _period_filter(self, rows, date_from, date_to, fields=("data_competencia", "data_emissao")):
        out = []
        for r in rows:
            d = next((r.get(f) for f in fields if r.get(f)), "")
            if date_from and d < date_from:
                continue
            if date_to and d > date_to:
                continue
            out.append(r)
        return out

    def dre_gerencial(self, date_from="", date_to="") -> dict:
        """DRE gerencial por COMPETENCIA (titulos), separado do caixa."""
        titles = self._period_filter(self.db.list("TITULOS_FINANCEIROS", limit=1000000),
                                     date_from, date_to)
        receita = sum(int(t.get("valor_liquido_cents") or 0) for t in titles if t["tipo"] == "RECEBER")
        despesas = sum(int(t.get("valor_liquido_cents") or 0) for t in titles if t["tipo"] == "PAGAR")
        resultado = receita - despesas
        margem = (Decimal(resultado) * 100 / Decimal(receita)) if receita else Decimal(0)
        return {
            "receita_cents": receita, "despesas_cents": despesas,
            "resultado_cents": resultado,
            "receita": str(from_cents(receita)), "despesas": str(from_cents(despesas)),
            "resultado": str(from_cents(resultado)),
            "margem_pct": str(margem.quantize(Decimal("0.01"))),
            "regime": "competencia (data_competencia; fallback data_emissao)",
            "nota": "Gerencial; nao eh DRE fiscal/contabil oficial. Transferencias excluidas por nao serem titulos.",
            "de": date_from, "ate": date_to}

    def inadimplencia(self, today: str = "") -> dict:
        ref = today or now_iso()[:10]
        vencidos_rec, vencidos_pag = [], []
        total_rec = 0
        for t in self.db.list("TITULOS_FINANCEIROS", limit=1000000):
            saldo = int(t.get("valor_liquido_cents") or 0) - self.title_paid_cents(t["id"])
            if t["tipo"] == "RECEBER":
                total_rec += saldo
            if t["status"] in ("ABERTO", "PARCIAL") and (t.get("data_vencimento") or "") < ref:
                (vencidos_rec if t["tipo"] == "RECEBER" else vencidos_pag).append(saldo)
        venc = sum(vencidos_rec)
        taxa = (Decimal(venc) * 100 / Decimal(total_rec)) if total_rec else Decimal(0)
        return {"referencia": ref,
                "a_receber_vencido_cents": venc, "a_receber_vencido": str(from_cents(venc)),
                "titulos_receber_vencidos": len(vencidos_rec),
                "a_pagar_vencido_cents": sum(vencidos_pag),
                "titulos_pagar_vencidos": len(vencidos_pag),
                "taxa_inadimplencia_pct": str(taxa.quantize(Decimal("0.01")))}

    def orcamento_vs_realizado(self, ano: int, mes: int) -> list[dict]:
        cats = {c["id"]: c for c in self.db.list("CATEGORIAS_FINANCEIRAS", limit=100000)}
        realizados: dict[str, int] = {}
        for t in self.db.list("TITULOS_FINANCEIROS", limit=1000000):
            d = t.get("data_competencia") or t.get("data_emissao") or ""
            try:
                y, m = int(d[:4]), int(d[5:7])
            except ValueError:
                continue
            if (y, m) != (int(ano), int(mes)) or not t.get("categoria_id"):
                continue
            realizados[t["categoria_id"]] = realizados.get(t["categoria_id"], 0) + \
                int(t.get("valor_liquido_cents") or 0)
        out = []
        for o in self.db.list("ORCAMENTO_FINANCEIRO",
                              filters={"ano": int(ano), "mes": int(mes)}, limit=100000):
            cat = cats.get(o.get("categoria_id") or "", {})
            planejado = int(o.get("valor_planejado_cents") or 0)
            real = realizados.get(o.get("categoria_id"), 0)
            out.append({"categoria": cat.get("nome", o.get("categoria_id")),
                        "planejado_cents": planejado, "realizado_cents": real,
                        "desvio_cents": real - planejado,
                        "planejado": str(from_cents(planejado)),
                        "realizado": str(from_cents(real))})
        return out

    def stock_average_cost_cents(self, product_id: str) -> int:
        """Custo medio ponderado pelas ENTRADAS/DEVOLUCOES (centavos inteiros)."""
        num, den = Decimal(0), Decimal(0)
        for r in self.db.list("MOVIMENTACOES_ESTOQUE",
                              filters={"produto_id": product_id}, limit=1000000):
            if r["tipo"] in ("ENTRADA", "DEVOLUCAO"):
                q = Decimal(str(r.get("quantidade") or 0))
                num += q * Decimal(int(r.get("custo_unitario_cents") or 0))
                den += q
        if den == 0:
            return 0
        return int((num / den).quantize(Decimal(1)))

    def abc_curve(self) -> list[dict]:
        valores: dict[str, Decimal] = {}
        for r in self.db.list("MOVIMENTACOES_ESTOQUE", limit=1000000):
            if r["tipo"] == "SAIDA":
                pid = r["produto_id"]
                valores[pid] = valores.get(pid, Decimal(0)) + Decimal(str(r.get("quantidade") or 0)) * \
                    Decimal(int(r.get("custo_unitario_cents") or 0))
        total = sum(valores.values())
        ordenado = sorted(valores.items(), key=lambda kv: kv[1], reverse=True)
        out, acc = [], Decimal(0)
        for pid, val in ordenado:
            antes = (acc * 100 / total) if total else Decimal(0)
            classe = "A" if antes < 80 else ("B" if antes < 95 else "C")
            acc += val
            pct = (acc * 100 / total) if total else Decimal(0)
            prod = self.db.get("PRODUTOS", pid) or {}
            out.append({"produto_id": pid, "produto": prod.get("nome", pid),
                        "valor_saida_cents": int(val), "acumulado_pct": str(pct.quantize(Decimal("0.01"))),
                        "classe": classe})
        return out

    def revenue_by_month(self, months: int = 6) -> list[dict]:
        """Receita de vendas agrupada por mes (YYYY-MM) — ultimos `months` meses com vendas."""
        acc: dict[str, int] = {}
        for s in self.db.list("VENDAS", limit=1000000):
            if s["status"] in ("CANCELADA", "DEVOLVIDA"):
                continue
            mes = (s.get("data") or "")[:7]
            if not mes:
                continue
            total = self._items_total("ITENS_VENDA", "venda_id", s["id"]) \
                + int(s.get("acrescimo_cents") or 0) + int(s.get("frete_cents") or 0) \
                - int(s.get("desconto_cents") or 0)
            acc[mes] = acc.get(mes, 0) + total
        keys = sorted(acc)[-months:]
        return [{"mes": k, "valor_cents": acc[k], "valor": str(from_cents(acc[k]))} for k in keys]

    def generate_document(self, modelo_id: str, variables: dict, *, cliente_id=None,
                          venda_id=None, orcamento_id=None, titulo="") -> dict:
        """Gera documento a partir do modelo, com snapshot final imutavel."""
        modelo = self.db.get("DOCUMENTOS_MODELOS", modelo_id)
        if not modelo:
            raise KorvetliaError("TPL-FLD-001", f"Modelo de documento nao encontrado: {modelo_id}")
        corpo = modelo["corpo_template"]
        content = corpo
        for k, v in (variables or {}).items():
            content = content.replace("{{" + str(k) + "}}", str(v))
        return self.db.insert("DOCUMENTOS_GERADOS", {
            "modelo_id": modelo_id, "cliente_id": cliente_id, "venda_id": venda_id,
            "orcamento_id": orcamento_id, "tipo": modelo.get("tipo"),
            "titulo": titulo or modelo["nome"], "conteudo_snapshot": content,
            "data_geracao": now_iso(), "status": "FINALIZADO"})

    def submit_form_response(self, formulario_id: str, respostas: dict, *,
                             cliente_id=None, kit_execucao_id=None) -> dict:
        """Registra respostas apos validacao; NAO cria/atualiza outros registros
        ate revisao explicita (`review_form_response`)."""
        form = self.db.get("FORMULARIOS_MODELOS", formulario_id)
        if not form:
            raise KorvetliaError("TPL-FLD-001", f"Formulario nao encontrado: {formulario_id}")
        campos = self.db.list("FORMULARIOS_CAMPOS",
                              filters={"formulario_id": formulario_id}, limit=10000)
        faltantes = [c["nome_campo"] for c in campos if c.get("obrigatorio")
                     and not str((respostas or {}).get(c["nome_campo"], "")).strip()]
        if faltantes:
            raise KorvetliaError("VAL-REQ-001",
                                 f"Campos obrigatorios ausentes: {', '.join(faltantes)}")
        return self.db.insert("FORMULARIOS_RESPOSTAS", {
            "formulario_id": formulario_id, "cliente_id": cliente_id,
            "kit_execucao_id": kit_execucao_id,
            "respostas_json": json.dumps(respostas or {}, ensure_ascii=False),
            "status": "ATIVO", "data_envio": now_iso(), "revisado": False})

    def review_form_response(self, resposta_id: str) -> dict:
        """Marca revisao humana; somente apos isto o usuario cria registros derivados."""
        return self.db.update("FORMULARIOS_RESPOSTAS", resposta_id, {"revisado": True})

    def add_kit_component(self, kit_id: str, tipo: str, titulo: str, *, grupo="",
                          etapa="", obrigatorio=True, prazo_dias=0, criterio="",
                          depende_de=None) -> dict:
        kit = self.db.get("KITS", kit_id)
        if not kit:
            raise KorvetliaError("KIT-EXEC-001", f"Kit nao encontrado: {kit_id}")
        existentes = self.db.list("KIT_COMPONENTES", filters={"kit_id": kit_id}, limit=100000)
        ordem = (max((int(c.get("ordem") or 0) for c in existentes), default=0) + 1)
        return self.db.insert("KIT_COMPONENTES", {
            "kit_id": kit_id, "tipo": tipo, "titulo": titulo, "grupo": grupo,
            "etapa": etapa, "obrigatorio": bool(obrigatorio),
            "prazo_dias": int(prazo_dias), "criterio_conclusao": criterio,
            "ordem": ordem,
            "depende_de_json": json.dumps(depende_de or [], ensure_ascii=False)})

    def remove_kit_component(self, component_id: str) -> dict:
        return self.db.archive("KIT_COMPONENTES", component_id)

    def reorder_kit_components(self, kit_id: str, ordered_ids: list[str]) -> list[dict]:
        out = []
        for i, cid in enumerate(ordered_ids, 1):
            out.append(self.db.update("KIT_COMPONENTES", cid, {"ordem": i}))
        return out

    def duplicate_template(self, template_id: str, new_name: str) -> dict:
        tpl = self.db.get("TEMPLATES", template_id)
        if not tpl:
            raise KorvetliaError("TPL-FLD-001", f"Template nao encontrado: {template_id}")
        copia = {k: v for k, v in tpl.items()
                 if k not in ("id", "codigo", "created_at", "updated_at", "arquivado")}
        copia["nome"] = new_name
        novo = self.db.insert("TEMPLATES", copia)
        for campo in self.db.list("TEMPLATE_CAMPOS",
                                  filters={"template_id": template_id}, limit=10000):
            rec = {k: v for k, v in campo.items()
                   if k not in ("id", "codigo", "created_at", "updated_at", "arquivado")}
            rec["template_id"] = novo["id"]
            self.db.insert("TEMPLATE_CAMPOS", rec)
        return novo

    def create_template_version(self, template_id: str, versao: str, resumo="") -> dict:
        tpl = self.db.get("TEMPLATES", template_id)
        if not tpl:
            raise KorvetliaError("TPL-FLD-001", f"Template nao encontrado: {template_id}")
        campos = self.db.list("TEMPLATE_CAMPOS", filters={"template_id": template_id},
                              limit=10000)
        snapshot = {"template": {k: str(v) for k, v in tpl.items() if k != "snapshot_json"},
                    "campos": [{k: str(v) for k, v in c.items()} for c in campos]}
        return self.db.insert("TEMPLATE_VERSOES", {
            "template_id": template_id, "versao": versao, "data": now_iso(),
            "resumo_mudancas": resumo,
            "snapshot_json": json.dumps(snapshot, ensure_ascii=False)})

    def search_global(self, query: str, limit: int = 20) -> list[dict]:
        q = (query or "").strip().lower()
        if not q:
            return []
        alvos = [("CLIENTES", "nome"), ("CONTATOS", "nome"), ("LEADS", "nome"),
                 ("PRODUTOS", "nome"), ("SERVICOS", "nome"), ("FORNECEDORES", "nome"),
                 ("TEMPLATES", "nome"), ("KITS", "nome"), ("PROJETOS", "nome"),
                 ("OPORTUNIDADES", "titulo")]
        out = []
        for entity, field in alvos:
            for rec in self.db.list(entity, limit=100000):
                titulo = str(rec.get(field) or "")
                if q in titulo.lower() or q in str(rec.get("codigo") or "").lower():
                    out.append({"entity": entity, "id": rec["id"],
                                "codigo": rec.get("codigo"), "titulo": titulo})
                    if len(out) >= limit:
                        return out
        return out

    def apply_import(self, data: dict, *, update_existing: bool = False) -> dict:
        """Aplica dados importados (XLSX/JSON) com relatorio por entidade.

        Politica: ID duplicado sem update -> rejeitado (nada sobrescrito);
        registro invalido -> rejeitado com erro catalogado; FK invalida ->
        rejeitado (DB-REL-001). Nada eh aplicado silenciosamente.
        """
        from app.domain import schema_def as _sd
        report = {}
        for entity in _sd.ENTITIES:
            rows = data.get(entity) or []
            rep = {"inseridos": 0, "atualizados": 0, "rejeitados": 0, "erros": []}
            for row in rows:
                rec = {k: v for k, v in row.items()
                       if k and k not in ("valor_item_cents (formula)",)}
                rid = rec.get("id")
                existing = self.db.get(entity, rid) if rid else None
                try:
                    if existing:
                        if not update_existing:
                            rep["rejeitados"] += 1
                            rep["erros"].append(f"{rid}: duplicado (sem sobrescrever)")
                            continue
                        self.db.update(entity, rid,
                                       {k: v for k, v in rec.items()
                                        if k not in ("id", "codigo", "created_at")})
                        rep["atualizados"] += 1
                    else:
                        self.db.insert(entity, rec)
                        rep["inseridos"] += 1
                except KorvetliaError as e:
                    rep["rejeitados"] += 1
                    rep["erros"].append(f"{rid or '?'}: {e.code} {e.message}")
            report[entity] = rep
        return report

    # ---------- OFX / emprestimos / deduplicacao / favoritos ----------
    def import_ofx(self, path, *, account_id=None, apply=False,
                   categoria_receita_id=None, categoria_despesa_id=None,
                   cliente_id=None, fornecedor_id=None) -> dict:
        """Previa (apply=False) ou aplicacao de extrato OFX.

        Na aplicacao, cada lancamento vira titulo (RECEBER se positivo,
        PAGAR se negativo) ja liquidado na data do extrato — representacao
        gerencial; a conciliacao fina com titulos existentes fica para
        mapeamento manual do usuario (nada eh casado silenciosamente).
        """
        from app.infrastructure.ofx import parse_ofx_zip
        txs = parse_ofx_zip(path)
        report = {"arquivo": str(path), "lidos": len(txs), "aplicados": 0,
                  "erros": [], "transacoes": txs}
        if not apply:
            report["modo"] = "previa"
            return report
        for tx in txs:
            try:
                valor = int(tx["valor_cents"])
                if valor == 0:
                    report["erros"].append(f"{tx.get('fitid','?')}: valor zero ignorado")
                    continue
                tipo = "RECEBER" if valor > 0 else "PAGAR"
                titulo = self.db.insert("TITULOS_FINANCEIROS", {
                    "tipo": tipo,
                    "descricao": tx["descricao"][:120],
                    "cliente_id": cliente_id if tipo == "RECEBER" else None,
                    "fornecedor_id": fornecedor_id if tipo == "PAGAR" else None,
                    "categoria_id": (categoria_receita_id if tipo == "RECEBER"
                                     else categoria_despesa_id),
                    "conta_id": account_id,
                    "valor_total_cents": abs(valor),
                    "valor_liquido_cents": abs(valor),
                    "data_emissao": tx["data"],
                    "data_vencimento": tx["data"],
                    "data_competencia": tx["data"],
                    "status": "ABERTO",
                    "observacoes": f"OFX fitid={tx.get('fitid','')} tipo={tx.get('tipo','')}"})
                self.settle_title(titulo["id"], abs(valor), account_id=account_id,
                                  settlement_date=tx["data"], cash_date=tx["data"],
                                  forma_pagamento="OFX")
                report["aplicados"] += 1
            except KorvetliaError as e:
                report["erros"].append(f"{tx.get('fitid','?')}: {e.code} {e.message}")
        report["modo"] = "aplicado"
        return report

    def register_loan(self, *, principal_cents: int, parcelas: int,
                      primeira_data_vencimento: str, descricao: str,
                      categoria_id=None, conta_id=None, fornecedor_id=None) -> list[dict]:
        """Emprestimo/divida parcelado como TITULOS PAGAR (sem entidade propria).

        Juros nao sao embutidos: informe `principal_cents` ja como total a
        pagar, ou crie os titulos com juros/multa pelos campos proprios.
        """
        parts = split_installments(int(principal_cents), int(parcelas))
        from datetime import date, timedelta
        base = date.fromisoformat(primeira_data_vencimento)
        out = []
        for i, part in enumerate(parts, 1):
            venc = base + timedelta(days=30 * (i - 1))
            out.append(self.db.insert("TITULOS_FINANCEIROS", {
                "tipo": "PAGAR", "descricao": f"{descricao} ({i}/{parcelas})",
                "fornecedor_id": fornecedor_id, "categoria_id": categoria_id,
                "conta_id": conta_id, "valor_total_cents": part,
                "valor_liquido_cents": part,
                "data_emissao": base.isoformat(), "data_vencimento": venc.isoformat(),
                "data_competencia": base.isoformat(),
                "numero_parcela": i, "total_parcelas": int(parcelas),
                "status": "ABERTO",
                "observacoes": "Parcela de emprestimo/divida (gerencial)."}))
        return out

    def find_duplicates(self) -> dict:
        """Deduplicacao ASSISTIDA: grupos por documento/e-mail/telefone (so sugere)."""
        def norm(s, digits=False):
            v = str(s or "")
            return "".join(c for c in v if c.isdigit()) if digits else v.strip().lower()

        grupos = {"documento": {}, "email": {}, "telefone": {}}
        for c in self.db.list("CLIENTES", limit=1000000):
            for chave, valor in (("documento", norm(c.get("documento"), True)),
                                 ("email", norm(c.get("email"))),
                                 ("telefone", norm(c.get("telefone"), True))):
                if valor:
                    grupos[chave].setdefault(valor, []).append(c)
        return {k: [{"chave": chave, "clientes": [
                        {"id": c["id"], "codigo": c.get("codigo"), "nome": c.get("nome")}
                        for c in v]}
                    for chave, v in g.items() if len(v) > 1]
                for k, g in grupos.items()}

    def toggle_template_favorite(self, template_id: str) -> dict:
        tpl = self.db.get("TEMPLATES", template_id)
        if not tpl:
            raise KorvetliaError("TPL-FLD-001", f"Template nao encontrado: {template_id}")
        return self.db.update("TEMPLATES", template_id,
                              {"favorito": not bool(tpl.get("favorito"))})
