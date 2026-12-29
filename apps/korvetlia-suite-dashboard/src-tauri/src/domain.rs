//! Regras de negócio derivadas: totais de pedidos, estoque, financeiro, CRM,
//! projetos, campanhas e agregações do dashboard. Nada disso é gravado como
//! saldo/total editável: tudo é recalculado a partir dos fatos.

use crate::db::{config_value, parse_date};
use crate::entities::{query_maps, query_one};
use crate::error::{AppError, AppResult};
use crate::meta::{EntityDef, Meta};
use chrono::{Datelike, NaiveDate};
use rusqlite::types::Value as SqlValue;
use rusqlite::{params, Connection};
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap};

// ------------------------------------------------------------------ small helpers

pub fn cents(v: &Value) -> i64 {
    (v.as_f64().unwrap_or(0.0) * 100.0).round() as i64
}

pub fn reais(c: i64) -> f64 {
    (c as f64) / 100.0
}

pub fn money(c: i64) -> Value {
    json!(reais(c))
}

fn s_of<'a>(rec: &'a Map<String, Value>, key: &str) -> &'a str {
    rec.get(key).and_then(|v| v.as_str()).unwrap_or("")
}

fn date_of(rec: &Map<String, Value>, key: &str) -> Option<NaiveDate> {
    rec.get(key).and_then(|v| v.as_str()).and_then(parse_date)
}

fn round2(x: f64) -> f64 {
    (x * 100.0).round() / 100.0
}

fn div(a: f64, b: f64) -> Option<f64> {
    if b.abs() < 1e-12 {
        None
    } else {
        Some(a / b)
    }
}

pub fn is_revenue_status(status: &str) -> bool {
    matches!(status, "Faturado" | "Entregue")
}

pub fn lookup_field(
    conn: &Connection,
    table: &str,
    id: &str,
    col: &str,
) -> AppResult<Option<Value>> {
    // table/col vêm de constantes internas (nunca de entrada do usuário).
    let sql = format!("SELECT \"{col}\" FROM \"{table}\" WHERE id = ?1");
    let v = query_one(conn, &sql, &[SqlValue::Text(id.to_string())])?;
    Ok(v.and_then(|m| m.get(col).cloned()))
}

pub fn lookup_name(conn: &Connection, entity: &str, id: &str) -> AppResult<Option<String>> {
    let (table, col) = match entity {
        "clients" => ("clients", "nome"),
        "suppliers" => ("suppliers", "razao_social"),
        "products" => ("products", "descricao"),
        "services" => ("services", "descricao"),
        "campaigns" => ("campaigns", "nome"),
        "projects" => ("projects", "nome"),
        "kits" => ("kits", "nome"),
        "templates" => ("templates", "nome"),
        "finance_categories" => ("finance_categories", "nome"),
        "finance_accounts" => ("finance_accounts", "nome"),
        "cost_centers" => ("cost_centers", "nome"),
        "forms" => ("forms", "titulo"),
        "checklists" => ("checklists", "titulo"),
        "procedures" => ("procedures", "titulo"),
        "briefings" => ("briefings", "titulo"),
        "messages" => ("messages", "titulo"),
        "journeys" => ("journeys", "nome"),
        "action_plans" => ("action_plans", "nome"),
        "manuals" => ("manuals", "titulo"),
        _ => return Ok(None),
    };
    Ok(lookup_field(conn, table, id, col)?.and_then(|v| v.as_str().map(|s| s.to_string())))
}

// ------------------------------------------------------------------ estoque

/// Efeito de cada tipo de movimento no saldo consolidado do produto.
pub fn movement_sign(tipo: &str) -> f64 {
    match tipo {
        "Saldo inicial" | "Entrada" | "Devolução" | "Ajuste positivo" => 1.0,
        "Saída" | "Ajuste negativo" | "Perda" => -1.0,
        _ => 0.0, // Transferência não altera o saldo consolidado por produto.
    }
}

#[derive(Debug, Clone, Default)]
pub struct StockAgg {
    pub saldo: f64,
    pub entradas: f64,
    pub saidas: f64,
    pub custo_medio_cents: i64,
    pub valor_estoque_cents: i64,
}

/// Saldo e custo médio derivados exclusivamente de stock_movements.
pub fn product_stock(
    conn: &Connection,
    product_id: &str,
    preco_custo_cents: i64,
) -> AppResult<StockAgg> {
    let rows = query_maps(
        conn,
        "SELECT tipo, quantidade, custo_unitario FROM stock_movements WHERE id_produto = ?1 ORDER BY data ASC, id ASC",
        &[SqlValue::Text(product_id.to_string())],
    )?;
    let mut agg = StockAgg::default();
    let mut cost_qty = 0.0f64;
    let mut cost_sum = 0.0f64;
    for r in &rows {
        let tipo = s_of(r, "tipo");
        let qty = r.get("quantidade").and_then(|v| v.as_f64()).unwrap_or(0.0);
        let sign = movement_sign(tipo);
        agg.saldo += sign * qty;
        if sign > 0.0 {
            agg.entradas += qty;
            if let Some(c) = r.get("custo_unitario").and_then(|v| v.as_i64()) {
                if qty > 0.0 && c > 0 {
                    cost_qty += qty;
                    cost_sum += qty * c as f64;
                }
            }
        } else if sign < 0.0 {
            agg.saidas += qty;
        }
    }
    agg.custo_medio_cents = if cost_qty > 0.0 {
        (cost_sum / cost_qty).round() as i64
    } else {
        preco_custo_cents
    };
    agg.valor_estoque_cents = (agg.saldo * agg.custo_medio_cents as f64).round() as i64;
    Ok(agg)
}

pub fn stock_status(saldo: f64, minimo: f64, maximo: f64) -> &'static str {
    if saldo <= 0.0 && minimo > 0.0 {
        "Sem estoque"
    } else if minimo > 0.0 && saldo < minimo {
        "Abaixo do mínimo"
    } else if maximo > 0.0 && saldo > maximo {
        "Excesso"
    } else {
        "OK"
    }
}

pub fn all_stock_balances(conn: &Connection) -> AppResult<Vec<Value>> {
    let products = query_maps(
        conn,
        "SELECT * FROM products ORDER BY descricao COLLATE NOCASE, id",
        &[],
    )?;
    let mut out = Vec::new();
    for p in &products {
        let pid = s_of(p, "id");
        let agg = product_stock(
            conn,
            pid,
            p.get("preco_custo").and_then(|v| v.as_i64()).unwrap_or(0),
        )?;
        let minimo = p
            .get("estoque_minimo")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.0);
        let maximo = p
            .get("estoque_maximo")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.0);
        out.push(json!({
            "id": pid,
            "codigo": p.get("codigo").cloned().unwrap_or(Value::Null),
            "descricao": p.get("descricao").cloned().unwrap_or(Value::Null),
            "unidade": p.get("unidade").cloned().unwrap_or(Value::Null),
            "saldo_atual": (agg.saldo * 1e6).round() / 1e6,
            "custo_medio": reais(agg.custo_medio_cents),
            "valor_estoque": reais(agg.valor_estoque_cents),
            "estoque_minimo": minimo,
            "estoque_maximo": maximo,
            "status": stock_status(agg.saldo, minimo, maximo),
            "total_entradas": agg.entradas,
            "total_saidas": agg.saidas,
        }));
    }
    Ok(out)
}

pub fn total_stock_value(conn: &Connection) -> AppResult<f64> {
    let mut total = 0i64;
    for b in all_stock_balances(conn)? {
        total += cents(b.get("valor_estoque").unwrap_or(&Value::Null));
    }
    Ok(reais(total))
}

#[allow(clippy::too_many_arguments)]
pub fn list_virtual(
    conn: &Connection,
    _meta: &Meta,
    entity: &str,
    _ref: NaiveDate,
    search: Option<&str>,
    filters: &[(String, String)],
    limit: i64,
    offset: i64,
) -> AppResult<Value> {
    if entity != "stock_balances" {
        return Err(AppError::not_found(format!(
            "Entidade virtual '{entity}' não encontrada."
        )));
    }
    let term = search.map(|s| s.trim().to_lowercase()).unwrap_or_default();
    let mut rows: Vec<Value> = all_stock_balances(conn)?
        .into_iter()
        .filter(|r| {
            let ok_id = filters.iter().all(|(k, v)| {
                r.get(k)
                    .map(|x| x.as_str() == Some(v.as_str()))
                    .unwrap_or(false)
            });
            let ok_search = term.is_empty() || {
                let hay = format!(
                    "{} {} {}",
                    r.get("codigo").and_then(|v| v.as_str()).unwrap_or(""),
                    r.get("descricao").and_then(|v| v.as_str()).unwrap_or(""),
                    r.get("id").and_then(|v| v.as_str()).unwrap_or("")
                )
                .to_lowercase();
                hay.contains(&term)
            };
            ok_id && ok_search
        })
        .collect();
    let total = rows.len() as i64;
    let limit = limit.clamp(1, 1000);
    let offset = offset.max(0) as usize;
    let items: Vec<Value> = rows.drain(..).skip(offset).take(limit as usize).collect();
    Ok(json!({"items": items, "total": total, "limit": limit, "offset": offset}))
}

// ------------------------------------------------------------------ pedidos

#[derive(Debug, Clone, Default)]
pub struct ItemTotals {
    pub bruto: i64,
    pub desconto: i64,
    pub liquido: i64,
    pub custo_total: i64,
    pub lucro: i64,
    pub margem: f64,
    pub comissao: i64,
}

pub fn item_totals(
    conn: &Connection,
    item: &Map<String, Value>,
    order_comissao_pct: f64,
) -> AppResult<ItemTotals> {
    let qty = item
        .get("quantidade")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0);
    let preco = item
        .get("preco_unitario")
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    let bruto = (qty * preco as f64).round() as i64;
    let desc_pct = item
        .get("desconto_pct")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0);
    let desc_val = item
        .get("desconto_valor")
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    let desconto = ((bruto as f64 * desc_pct).round() as i64 + desc_val).clamp(0, bruto.max(0));
    let liquido = bruto - desconto;

    let custo_unit: i64 = match item.get("custo_unitario").and_then(|v| v.as_i64()) {
        Some(c) => c,
        None => {
            let tipo = item
                .get("tipo_item")
                .and_then(|v| v.as_str())
                .unwrap_or("Produto");
            if tipo == "Serviço" {
                match item.get("id_servico").and_then(|v| v.as_str()) {
                    Some(id) => query_one(
                        conn,
                        "SELECT custo_base AS c FROM services WHERE id = ?1",
                        &[SqlValue::Text(id.to_string())],
                    )?
                    .and_then(|m| m.get("c").and_then(|v| v.as_i64()))
                    .unwrap_or(0),
                    None => 0,
                }
            } else {
                match item.get("id_produto").and_then(|v| v.as_str()) {
                    Some(id) => query_one(
                        conn,
                        "SELECT preco_custo AS c FROM products WHERE id = ?1",
                        &[SqlValue::Text(id.to_string())],
                    )?
                    .and_then(|m| m.get("c").and_then(|v| v.as_i64()))
                    .unwrap_or(0),
                    None => 0,
                }
            }
        }
    };
    let custo_total = (qty * custo_unit as f64).round() as i64;
    let lucro = liquido - custo_total;
    let margem = div(lucro as f64, liquido as f64).unwrap_or(0.0);
    let comissao_pct = item
        .get("comissao_pct")
        .and_then(|v| v.as_f64())
        .unwrap_or(order_comissao_pct);
    let comissao = (liquido as f64 * comissao_pct).round() as i64;
    Ok(ItemTotals {
        bruto,
        desconto,
        liquido,
        custo_total,
        lucro,
        margem,
        comissao,
    })
}

#[derive(Debug, Clone, Default)]
pub struct OrderTotals {
    pub qtd_itens: i64,
    pub receita_bruta: i64,
    pub descontos_itens: i64,
    pub desconto_extra: i64,
    pub descontos: i64,
    pub receita_liquida: i64,
    pub custo_total: i64,
    pub lucro_bruto: i64,
    pub margem: f64,
    pub comissao: i64,
}

pub fn order_totals_for(conn: &Connection, order: &Map<String, Value>) -> AppResult<OrderTotals> {
    let oid = s_of(order, "id");
    let comissao_pct = order
        .get("comissao_perc")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0);
    let items = query_maps(
        conn,
        "SELECT * FROM order_items WHERE id_pedido = ?1 ORDER BY id",
        &[SqlValue::Text(oid.to_string())],
    )?;
    let mut t = OrderTotals::default();
    for it in &items {
        let it_t = item_totals(conn, it, comissao_pct)?;
        t.qtd_itens += 1;
        t.receita_bruta += it_t.bruto;
        t.descontos_itens += it_t.desconto;
        t.custo_total += it_t.custo_total;
        t.comissao += it_t.comissao;
    }
    let max_extra = (t.receita_bruta - t.descontos_itens).max(0);
    let extra = order
        .get("desconto_extra")
        .and_then(|v| v.as_i64())
        .unwrap_or(0)
        .clamp(0, max_extra);
    t.desconto_extra = extra;
    t.descontos = t.descontos_itens + extra;
    t.receita_liquida = t.receita_bruta - t.descontos;
    t.lucro_bruto = t.receita_liquida - t.custo_total;
    t.margem = div(t.lucro_bruto as f64, t.receita_liquida as f64).unwrap_or(0.0);
    Ok(t)
}

pub fn order_totals(conn: &Connection, order_id: &str) -> AppResult<Option<OrderTotals>> {
    let order = query_one(
        conn,
        "SELECT * FROM orders WHERE id = ?1",
        &[SqlValue::Text(order_id.to_string())],
    )?;
    match order {
        Some(o) => Ok(Some(order_totals_for(conn, &o)?)),
        None => Ok(None),
    }
}

fn apply_order_totals(rec: &mut Map<String, Value>, t: &OrderTotals) {
    rec.insert("quantidade_itens".into(), json!(t.qtd_itens));
    rec.insert("receita_bruta".into(), money(t.receita_bruta));
    rec.insert("descontos".into(), money(t.descontos));
    rec.insert("receita_liquida".into(), money(t.receita_liquida));
    rec.insert("custo_total".into(), money(t.custo_total));
    rec.insert("lucro_bruto".into(), money(t.lucro_bruto));
    rec.insert("margem_bruta".into(), json!(t.margem));
    rec.insert("comissao_valor".into(), money(t.comissao));
}

// ------------------------------------------------------------------ CRM

pub fn pipeline_prob_map(conn: &Connection) -> AppResult<HashMap<String, f64>> {
    let mut map = HashMap::new();
    // 1) Parâmetro configurável CFG_PIPELINE_PROBABILIDADES ("Estágio=0.5; Outro=0.2")
    if let Some(raw) = config_value(conn, "CFG_PIPELINE_PROBABILIDADES")? {
        for part in raw.split(';') {
            if let Some((k, v)) = part.split_once('=') {
                if let Ok(n) = v.trim().replace(',', ".").parse::<f64>() {
                    map.insert(k.trim().to_lowercase(), n);
                }
            }
        }
    }
    // 2) Tabela pipeline_stages tem prioridade sobre o parâmetro.
    let rows = query_maps(
        conn,
        "SELECT estagio, probabilidade FROM pipeline_stages WHERE ativo = 1",
        &[],
    )?;
    for r in rows {
        let estagio = s_of(&r, "estagio").to_lowercase();
        let prob = r
            .get("probabilidade")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.0);
        if !estagio.is_empty() {
            map.insert(estagio, prob);
        }
    }
    Ok(map)
}

pub fn lead_probability(conn: &Connection, estagio: &str) -> AppResult<f64> {
    let map = pipeline_prob_map(conn)?;
    Ok(*map.get(&estagio.to_lowercase()).unwrap_or(&0.0))
}

// ------------------------------------------------------------------ financeiro

#[derive(Debug, Clone)]
pub struct TitleCalc {
    pub id: String,
    pub tipo: String,
    pub descricao: String,
    pub vencimento: NaiveDate,
    pub emissao: Option<NaiveDate>,
    pub valor_atual: i64,
    pub liquidado: i64,
    pub saldo: i64,
    pub cancelado: bool,
    pub situacao: String,
    pub dias_atraso: i64,
    pub faixa_aging: String,
    pub juros_multa_est: i64,
}

pub fn title_situacao(
    tipo: &str,
    cancelado: bool,
    saldo: i64,
    liquidado: i64,
    vencimento: NaiveDate,
    ref_date: NaiveDate,
) -> String {
    if cancelado {
        "Cancelado".to_string()
    } else if saldo <= 0 {
        if tipo == "Pagar" {
            "Pago".to_string()
        } else {
            "Recebido".to_string()
        }
    } else if vencimento < ref_date {
        "Vencido".to_string()
    } else if liquidado > 0 {
        "Parcial".to_string()
    } else {
        "Em aberto".to_string()
    }
}

pub fn aging_bucket(situacao: &str, dias_atraso: i64) -> String {
    match situacao {
        "Cancelado" => "Cancelado".to_string(),
        "Recebido" | "Pago" => "Liquidado".to_string(),
        "Vencido" => match dias_atraso {
            0..=30 => "1 a 30 dias".to_string(),
            31..=60 => "31 a 60 dias".to_string(),
            61..=90 => "61 a 90 dias".to_string(),
            _ => "Acima de 90 dias".to_string(),
        },
        _ => "A vencer".to_string(),
    }
}

pub fn calc_title(
    title: &Map<String, Value>,
    liquidado: i64,
    ref_date: NaiveDate,
    juros_mora: f64,
    multa: f64,
) -> TitleCalc {
    let tipo = s_of(title, "tipo").to_string();
    let cancelado = title.get("cancelado").and_then(|v| v.as_i64()).unwrap_or(0) != 0;
    let valor_original = title
        .get("valor_original")
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    let desconto = title.get("desconto").and_then(|v| v.as_i64()).unwrap_or(0);
    let juros = title.get("juros").and_then(|v| v.as_i64()).unwrap_or(0);
    let multa_v = title.get("multa").and_then(|v| v.as_i64()).unwrap_or(0);
    let valor_atual = valor_original - desconto + juros + multa_v;
    let saldo = (valor_atual - liquidado).max(0);
    let venc = title
        .get("vencimento")
        .and_then(|v| v.as_str())
        .and_then(parse_date)
        .unwrap_or(ref_date);
    let emissao = title
        .get("data_emissao")
        .and_then(|v| v.as_str())
        .and_then(parse_date);
    let situacao = title_situacao(&tipo, cancelado, saldo, liquidado, venc, ref_date);
    let dias_atraso = if !cancelado && saldo > 0 && venc < ref_date {
        (ref_date - venc).num_days()
    } else {
        0
    };
    let faixa_aging = aging_bucket(&situacao, dias_atraso);
    let juros_multa_est = if dias_atraso > 0 {
        (saldo as f64 * (multa + juros_mora * dias_atraso as f64 / 30.0)).round() as i64
    } else {
        0
    };
    TitleCalc {
        id: s_of(title, "id").to_string(),
        tipo,
        descricao: s_of(title, "descricao").to_string(),
        vencimento: venc,
        emissao,
        valor_atual,
        liquidado,
        saldo,
        cancelado,
        situacao,
        dias_atraso,
        faixa_aging,
        juros_multa_est,
    }
}

pub fn settled_by_title(conn: &Connection) -> AppResult<HashMap<String, i64>> {
    let rows = query_maps(
        conn,
        "SELECT id_titulo, COALESCE(SUM(valor), 0) AS total FROM settlements GROUP BY id_titulo",
        &[],
    )?;
    let mut map = HashMap::new();
    for r in rows {
        if let Some(id) = r.get("id_titulo").and_then(|v| v.as_str()) {
            map.insert(
                id.to_string(),
                r.get("total").and_then(|v| v.as_i64()).unwrap_or(0),
            );
        }
    }
    Ok(map)
}

pub fn all_titles_calc(conn: &Connection, ref_date: NaiveDate) -> AppResult<Vec<TitleCalc>> {
    let titles = query_maps(
        conn,
        "SELECT * FROM finance_titles ORDER BY vencimento ASC, id ASC",
        &[],
    )?;
    let settled = settled_by_title(conn)?;
    let cfg = crate::db::load_config(conn)?;
    let juros_mora = *cfg.get("CFG_JUROS_MORA").unwrap_or(&0.02);
    let multa = *cfg.get("CFG_MULTA").unwrap_or(&0.02);
    Ok(titles
        .iter()
        .map(|t| {
            let liq = settled.get(s_of(t, "id")).copied().unwrap_or(0);
            calc_title(t, liq, ref_date, juros_mora, multa)
        })
        .collect())
}

// ------------------------------------------------------------------ enrichment

pub fn enrich_record(
    conn: &Connection,
    entity: &str,
    def: &EntityDef,
    rec: &mut Map<String, Value>,
    ref_date: NaiveDate,
) -> AppResult<()> {
    let _ = def;
    let id = rec
        .get("id")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    match entity {
        "leads" => {
            let prob = lead_probability(conn, s_of(rec, "estagio"))?;
            let vp = rec
                .get("valor_potencial")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            rec.insert("probabilidade".into(), json!(prob));
            rec.insert("valor_ponderado".into(), json!(round2(vp * prob)));
            let situacao = s_of(rec, "situacao").to_string();
            let start = date_of(rec, "data_entrada");
            let end = if matches!(situacao.as_str(), "Convertido" | "Perdido" | "Descartado") {
                date_of(rec, "data_conversao").unwrap_or(ref_date)
            } else {
                ref_date
            };
            rec.insert(
                "dias_em_aberto".into(),
                start
                    .map(|s| json!((end - s).num_days().max(0)))
                    .unwrap_or(Value::Null),
            );
        }
        "pipeline_stages" => {
            let estagio = s_of(rec, "estagio").to_string();
            let leads = query_maps(
                conn,
                "SELECT valor_potencial FROM leads WHERE lower(estagio) = lower(?1)",
                &[SqlValue::Text(estagio)],
            )?;
            let prob = rec
                .get("probabilidade")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            let mut total = 0i64;
            for l in &leads {
                total += l
                    .get("valor_potencial")
                    .and_then(|v| v.as_i64())
                    .unwrap_or(0);
            }
            rec.insert("qtd_leads".into(), json!(leads.len() as i64));
            rec.insert("valor_potencial".into(), money(total));
            rec.insert(
                "valor_ponderado".into(),
                money((total as f64 * prob).round() as i64),
            );
        }
        "clients" => {
            let orders = query_maps(
                conn,
                "SELECT * FROM orders WHERE id_cliente = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            let mut count = 0i64;
            let mut receita = 0i64;
            let mut last: Option<String> = None;
            for o in &orders {
                if !is_revenue_status(s_of(o, "status")) {
                    continue;
                }
                let t = order_totals_for(conn, o)?;
                count += 1;
                receita += t.receita_liquida;
                if let Some(d) = o.get("data").and_then(|v| v.as_str()) {
                    if last.as_deref().map(|l| d > l).unwrap_or(true) {
                        last = Some(d.to_string());
                    }
                }
            }
            rec.insert("total_pedidos".into(), json!(count));
            rec.insert("receita_total".into(), money(receita));
            rec.insert(
                "ticket_medio".into(),
                if count > 0 {
                    money(receita / count)
                } else {
                    json!(0.0)
                },
            );
            rec.insert(
                "ultima_compra".into(),
                last.map(Value::String).unwrap_or(Value::Null),
            );
        }
        "activities" => {
            let status = s_of(rec, "status");
            let atrasada = matches!(status, "Pendente" | "Em andamento")
                && date_of(rec, "prazo").map(|p| p < ref_date).unwrap_or(false);
            rec.insert("atrasada".into(), json!(atrasada));
        }
        "products" => {
            let preco_custo = cents(rec.get("preco_custo").unwrap_or(&Value::Null));
            let preco_venda = cents(rec.get("preco_venda").unwrap_or(&Value::Null));
            let agg = product_stock(conn, &id, preco_custo)?;
            let minimo = rec
                .get("estoque_minimo")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            let maximo = rec
                .get("estoque_maximo")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            rec.insert(
                "estoque_atual".into(),
                json!((agg.saldo * 1e6).round() / 1e6),
            );
            rec.insert("custo_medio".into(), money(agg.custo_medio_cents));
            rec.insert("valor_estoque".into(), money(agg.valor_estoque_cents));
            rec.insert(
                "margem_bruta".into(),
                json!(div((preco_venda - preco_custo) as f64, preco_venda as f64).unwrap_or(0.0)),
            );
            rec.insert(
                "markup".into(),
                json!(div((preco_venda - preco_custo) as f64, preco_custo as f64).unwrap_or(0.0)),
            );
            rec.insert(
                "status_estoque".into(),
                json!(stock_status(agg.saldo, minimo, maximo)),
            );
        }
        "services" => {
            let preco = cents(rec.get("preco_base").unwrap_or(&Value::Null));
            let custo = cents(rec.get("custo_base").unwrap_or(&Value::Null));
            rec.insert(
                "margem_bruta".into(),
                json!(div((preco - custo) as f64, preco as f64).unwrap_or(0.0)),
            );
            rec.insert(
                "markup".into(),
                json!(div((preco - custo) as f64, custo as f64).unwrap_or(0.0)),
            );
        }
        "orders" => {
            let raw = query_one(
                conn,
                "SELECT * FROM orders WHERE id = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            if let Some(raw) = raw {
                let t = order_totals_for(conn, &raw)?;
                apply_order_totals(rec, &t);
            }
        }
        "order_items" => {
            let raw = query_one(
                conn,
                "SELECT * FROM order_items WHERE id = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            if let Some(raw) = raw {
                let order_comissao = match raw.get("id_pedido").and_then(|v| v.as_str()) {
                    Some(pid) => query_one(
                        conn,
                        "SELECT comissao_perc FROM orders WHERE id = ?1",
                        &[SqlValue::Text(pid.to_string())],
                    )?
                    .and_then(|m| m.get("comissao_perc").and_then(|v| v.as_f64()))
                    .unwrap_or(0.0),
                    None => 0.0,
                };
                let t = item_totals(conn, &raw, order_comissao)?;
                rec.insert("receita_bruta".into(), money(t.bruto));
                rec.insert("desconto".into(), money(t.desconto));
                rec.insert("receita_liquida".into(), money(t.liquido));
                rec.insert("custo_total".into(), money(t.custo_total));
                rec.insert("lucro_bruto".into(), money(t.lucro));
                rec.insert("margem_bruta".into(), json!(t.margem));
            }
        }
        "purchases" => {
            let qty = rec
                .get("quantidade")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            let unit = cents(rec.get("preco_unitario").unwrap_or(&Value::Null));
            let frete = cents(rec.get("frete").unwrap_or(&Value::Null));
            let outras = cents(rec.get("outras_despesas").unwrap_or(&Value::Null));
            let total = (qty * unit as f64).round() as i64;
            let custo_total = total + frete + outras;
            rec.insert("total".into(), money(total));
            rec.insert("custo_total".into(), money(custo_total));
            rec.insert(
                "custo_unitario_final".into(),
                if qty > 0.0 {
                    money((custo_total as f64 / qty).round() as i64)
                } else {
                    json!(0.0)
                },
            );
            let pedido = date_of(rec, "data_pedido");
            let receb = date_of(rec, "data_recebimento");
            let prev = date_of(rec, "data_prevista");
            rec.insert(
                "dias_entrega".into(),
                match (pedido, receb) {
                    (Some(p), Some(r)) => json!((r - p).num_days()),
                    _ => Value::Null,
                },
            );
            let status = s_of(rec, "status");
            let atrasada = if status == "Cancelada" {
                "Não".to_string()
            } else if let Some(prev) = prev {
                match receb {
                    Some(r) if r > prev => "Sim (recebida com atraso)".to_string(),
                    None if status != "Recebida" && prev < ref_date => "Sim".to_string(),
                    _ => "Não".to_string(),
                }
            } else {
                "Não".to_string()
            };
            rec.insert("entrega_atrasada".into(), json!(atrasada));
        }
        "suppliers" => {
            let compras = query_maps(
                conn,
                "SELECT quantidade, preco_unitario, frete, outras_despesas, data_recebimento FROM purchases WHERE id_fornecedor = ?1 AND status = 'Recebida'",
                &[SqlValue::Text(id.clone())],
            )?;
            let mut total = 0i64;
            let mut last: Option<String> = None;
            for c in &compras {
                let qty = c.get("quantidade").and_then(|v| v.as_f64()).unwrap_or(0.0);
                let unit = c
                    .get("preco_unitario")
                    .and_then(|v| v.as_i64())
                    .unwrap_or(0);
                let frete = c.get("frete").and_then(|v| v.as_i64()).unwrap_or(0);
                let outras = c
                    .get("outras_despesas")
                    .and_then(|v| v.as_i64())
                    .unwrap_or(0);
                total += (qty * unit as f64).round() as i64 + frete + outras;
                if let Some(d) = c.get("data_recebimento").and_then(|v| v.as_str()) {
                    if last.as_deref().map(|l| d > l).unwrap_or(true) {
                        last = Some(d.to_string());
                    }
                }
            }
            let _ = last;
            rec.insert("qtd_compras".into(), json!(compras.len() as i64));
            rec.insert("total_comprado".into(), money(total));
            rec.insert(
                "ultima_compra".into(),
                last.map(Value::String).unwrap_or(Value::Null),
            );
        }
        "stock_movements" => {
            let qty = rec
                .get("quantidade")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            rec.insert(
                "efeito_saldo".into(),
                json!(movement_sign(s_of(rec, "tipo")) * qty),
            );
        }
        "finance_accounts" => {
            let ini = cents(rec.get("saldo_inicial").unwrap_or(&Value::Null));
            let moves = query_one(
                conn,
                "SELECT COALESCE(SUM(CASE WHEN t.tipo = 'Pagar' THEN -s.valor ELSE s.valor END), 0) AS total
                 FROM settlements s JOIN finance_titles t ON t.id = s.id_titulo
                 WHERE s.id_conta = ?1 AND t.cancelado = 0",
                &[SqlValue::Text(id.clone())],
            )?;
            let delta = moves
                .and_then(|m| m.get("total").and_then(|v| v.as_i64()))
                .unwrap_or(0);
            rec.insert("saldo_atual".into(), money(ini + delta));
        }
        "finance_titles" => {
            let raw = query_one(
                conn,
                "SELECT * FROM finance_titles WHERE id = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            if let Some(raw) = raw {
                let liq = query_one(
                    conn,
                    "SELECT COALESCE(SUM(valor), 0) AS total FROM settlements WHERE id_titulo = ?1",
                    &[SqlValue::Text(id.clone())],
                )?
                .and_then(|m| m.get("total").and_then(|v| v.as_i64()))
                .unwrap_or(0);
                let cfg = crate::db::load_config(conn)?;
                let jm = *cfg.get("CFG_JUROS_MORA").unwrap_or(&0.02);
                let mu = *cfg.get("CFG_MULTA").unwrap_or(&0.02);
                let t = calc_title(&raw, liq, ref_date, jm, mu);
                rec.insert("valor_atual".into(), money(t.valor_atual));
                rec.insert("valor_liquidado".into(), money(t.liquidado));
                rec.insert("saldo".into(), money(t.saldo));
                rec.insert("situacao".into(), json!(t.situacao));
                rec.insert("dias_atraso".into(), json!(t.dias_atraso));
                rec.insert("faixa_aging".into(), json!(t.faixa_aging));
                rec.insert("juros_multa_est".into(), money(t.juros_multa_est));
                let grupo = match s_of(rec, "id_categoria") {
                    "" => None,
                    cat => lookup_field(conn, "finance_categories", cat, "grupo")?
                        .and_then(|v| v.as_str().map(|s| s.to_string())),
                };
                rec.insert(
                    "grupo_categoria".into(),
                    grupo.map(Value::String).unwrap_or(Value::Null),
                );
                let contraparte = if s_of(rec, "tipo") == "Pagar" {
                    match s_of(rec, "id_fornecedor") {
                        "" => None,
                        fid => lookup_name(conn, "suppliers", fid)?,
                    }
                } else {
                    match s_of(rec, "id_cliente") {
                        "" => None,
                        cid => lookup_name(conn, "clients", cid)?,
                    }
                };
                rec.insert(
                    "contraparte".into(),
                    contraparte.map(Value::String).unwrap_or(Value::Null),
                );
            }
        }
        "settlements" => {
            let tipo = match s_of(rec, "id_titulo") {
                "" => None,
                tid => lookup_field(conn, "finance_titles", tid, "tipo")?,
            };
            rec.insert("tipo_titulo".into(), tipo.unwrap_or(Value::Null));
        }
        "service_orders" => {
            let aberta = date_of(rec, "data_abertura");
            let concl = date_of(rec, "data_conclusao");
            let prev = date_of(rec, "data_previsao");
            let status = s_of(rec, "status").to_string();
            let fim = concl.unwrap_or(ref_date);
            rec.insert(
                "dias_execucao".into(),
                aberta
                    .map(|a| json!((fim - a).num_days().max(0)))
                    .unwrap_or(Value::Null),
            );
            let situacao = if status == "Cancelada" {
                "Cancelada"
            } else if let Some(c) = concl {
                if prev.map(|p| c > p).unwrap_or(false) {
                    "Concluída com atraso"
                } else {
                    "Concluída"
                }
            } else if let Some(p) = prev {
                if p < ref_date && status != "Concluída" {
                    "Atrasada"
                } else {
                    "No prazo"
                }
            } else {
                "No prazo"
            };
            rec.insert("situacao_prazo".into(), json!(situacao));
        }
        "projects" => {
            let tasks = query_maps(
                conn,
                "SELECT * FROM tasks WHERE id_projeto = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            let total = tasks.len() as i64;
            let mut concluidas = 0i64;
            let mut pct_sum = 0.0f64;
            let mut custo = 0i64;
            let mut atrasadas = 0i64;
            for t in &tasks {
                let st = s_of(t, "status");
                let done = st == "Concluída";
                if done {
                    concluidas += 1;
                }
                pct_sum += t
                    .get("percentual")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(if done { 1.0 } else { 0.0 });
                custo += t
                    .get("custo_realizado")
                    .and_then(|v| v.as_i64())
                    .unwrap_or(0);
                let prazo = t.get("prazo").and_then(|v| v.as_str()).and_then(parse_date);
                if !matches!(st, "Concluída" | "Cancelada")
                    && prazo.map(|p| p < ref_date).unwrap_or(false)
                {
                    atrasadas += 1;
                }
            }
            rec.insert("total_tarefas".into(), json!(total));
            rec.insert("tarefas_concluidas".into(), json!(concluidas));
            rec.insert(
                "percentual_concluido".into(),
                json!(if total > 0 {
                    pct_sum / total as f64
                } else {
                    0.0
                }),
            );
            rec.insert("custo_tarefas".into(), money(custo));
            let orc = cents(rec.get("orcamento").unwrap_or(&Value::Null));
            rec.insert("resultado_estimado".into(), money(orc - custo));
            rec.insert("tarefas_atrasadas".into(), json!(atrasadas));
            let status = s_of(rec, "status");
            let dias = match date_of(rec, "data_fim_prevista") {
                Some(f) if !matches!(status, "Concluído" | "Cancelado") => {
                    json!((f - ref_date).num_days())
                }
                _ => Value::Null,
            };
            rec.insert("dias_restantes".into(), dias);
        }
        "tasks" => {
            let status = s_of(rec, "status");
            let prazo = date_of(rec, "prazo");
            let atrasada = matches!(status, "Pendente" | "Em andamento")
                && prazo.map(|p| p < ref_date).unwrap_or(false);
            rec.insert("atrasada".into(), json!(atrasada));
            rec.insert(
                "dias_atraso".into(),
                if atrasada {
                    prazo
                        .map(|p| json!((ref_date - p).num_days()))
                        .unwrap_or(json!(0))
                } else {
                    json!(0)
                },
            );
        }
        "employees" => {
            let nome = s_of(rec, "nome").to_string();
            let rows = query_maps(
                conn,
                "SELECT status FROM tasks WHERE responsavel = ?1",
                &[SqlValue::Text(nome)],
            )?;
            let abertas = rows
                .iter()
                .filter(|t| matches!(s_of(t, "status"), "Pendente" | "Em andamento"))
                .count() as i64;
            let concluidas = rows
                .iter()
                .filter(|t| s_of(t, "status") == "Concluída")
                .count() as i64;
            rec.insert("tarefas_abertas".into(), json!(abertas));
            rec.insert("tarefas_concluidas".into(), json!(concluidas));
        }
        "campaigns" => {
            let invest = cents(rec.get("investimento").unwrap_or(&Value::Null));
            let orc = rec.get("orcamento").map(cents);
            let leads = query_maps(
                conn,
                "SELECT situacao FROM leads WHERE id_campanha = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            let n_leads = leads.len() as i64;
            let conv = leads
                .iter()
                .filter(|l| s_of(l, "situacao") == "Convertido")
                .count() as i64;
            let orders = query_maps(
                conn,
                "SELECT * FROM orders WHERE id_campanha = ?1",
                &[SqlValue::Text(id.clone())],
            )?;
            let mut receita = 0i64;
            for o in &orders {
                if is_revenue_status(s_of(o, "status")) {
                    receita += order_totals_for(conn, o)?.receita_liquida;
                }
            }
            rec.insert("leads_gerados".into(), json!(n_leads));
            rec.insert("conversoes".into(), json!(conv));
            rec.insert(
                "taxa_conversao".into(),
                json!(div(conv as f64, n_leads as f64).unwrap_or(0.0)),
            );
            rec.insert("receita_atribuida".into(), money(receita));
            rec.insert(
                "custo_por_lead".into(),
                if n_leads > 0 {
                    money(invest / n_leads)
                } else {
                    Value::Null
                },
            );
            rec.insert(
                "cac".into(),
                if conv > 0 {
                    money(invest / conv)
                } else {
                    Value::Null
                },
            );
            rec.insert(
                "roi".into(),
                div((receita - invest) as f64, invest as f64)
                    .map(|v| json!(v))
                    .unwrap_or(Value::Null),
            );
            rec.insert(
                "roas".into(),
                div(receita as f64, invest as f64)
                    .map(|v| json!(v))
                    .unwrap_or(Value::Null),
            );
            let status_orc = match orc {
                Some(o) if o > 0 => {
                    if invest > o {
                        "Acima do orçamento"
                    } else if invest as f64 >= o as f64 * 0.9 {
                        "No limite"
                    } else {
                        "Dentro do orçamento"
                    }
                }
                _ => "Sem orçamento",
            };
            rec.insert("status_orcamento".into(), json!(status_orc));
        }
        "documents" => {
            let arquivado = rec
                .get("arquivado")
                .and_then(|v| v.as_bool())
                .unwrap_or(false);
            let validade = date_of(rec, "data_validade");
            let dias = validade.map(|v| (v - ref_date).num_days());
            let situacao = if arquivado {
                "Arquivado"
            } else {
                match dias {
                    None => "Sem validade",
                    Some(d) if d < 0 => "Vencido",
                    Some(d) if d <= 30 => "A vencer",
                    Some(_) => "Vigente",
                }
            };
            rec.insert(
                "dias_para_vencer".into(),
                dias.map(|d| json!(d)).unwrap_or(Value::Null),
            );
            rec.insert("situacao_doc".into(), json!(situacao));
        }
        "kits" => {
            let n: i64 = conn.query_row(
                "SELECT COUNT(*) FROM kit_components WHERE id_kit = ?1",
                params![id],
                |r| r.get(0),
            )?;
            rec.insert("total_componentes".into(), json!(n));
        }
        "kit_components" => {
            let tipo = s_of(rec, "tipo").to_string();
            let comp_id = s_of(rec, "id_componente").to_string();
            let ent = component_entity_for_tipo(&tipo);
            let nome = match ent {
                Some(e) => lookup_name(conn, e, &comp_id)?,
                None => None,
            };
            rec.insert(
                "componente_nome".into(),
                nome.map(Value::String).unwrap_or(Value::Null),
            );
        }
        "kit_executions" => {
            enrich_execution_progress(conn, rec)?;
        }
        _ => {}
    }
    Ok(())
}

pub fn component_entity_for_tipo(tipo: &str) -> Option<&'static str> {
    match tipo {
        "Formulário" => Some("forms"),
        "Checklist" => Some("checklists"),
        "POP" => Some("procedures"),
        "Briefing" => Some("briefings"),
        "Mensagem" => Some("messages"),
        "Jornada" => Some("journeys"),
        "Plano de Ação" => Some("action_plans"),
        "Manual" => Some("manuals"),
        _ => None,
    }
}

pub fn enrich_execution_progress(conn: &Connection, rec: &mut Map<String, Value>) -> AppResult<()> {
    let id = rec
        .get("id")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let row = query_one(
        conn,
        "SELECT COUNT(*) AS total, COALESCE(SUM(CASE WHEN status = 'Concluído' THEN 1 ELSE 0 END), 0) AS done FROM kit_execution_items WHERE id_execution = ?1",
        &[SqlValue::Text(id)],
    )?;
    let total = row
        .as_ref()
        .and_then(|r| r.get("total").and_then(|v| v.as_i64()))
        .unwrap_or(0);
    let done = row
        .as_ref()
        .and_then(|r| r.get("done").and_then(|v| v.as_i64()))
        .unwrap_or(0);
    rec.insert("total_itens".into(), json!(total));
    rec.insert("itens_concluidos".into(), json!(done));
    rec.insert(
        "progresso_percentual".into(),
        json!(if total > 0 {
            done as f64 / total as f64
        } else {
            0.0
        }),
    );
    let status = rec.get("status").and_then(|v| v.as_str()).unwrap_or("");
    let atrasada = status == "Em andamento"
        && rec
            .get("prazo")
            .and_then(|v| v.as_str())
            .and_then(parse_date)
            .map(|p| p < parse_date(&crate::db::today_string()).unwrap_or(p))
            .unwrap_or(false);
    rec.insert("atrasada".into(), json!(atrasada));
    Ok(())
}

// ------------------------------------------------------------------ dashboard

fn month_key(d: NaiveDate) -> String {
    format!("{:04}-{:02}", d.year(), d.month())
}

fn add_month(year: i32, month: u32, delta: i32) -> (i32, u32) {
    let total = year * 12 + (month as i32 - 1) + delta;
    (total.div_euclid(12), (total.rem_euclid(12) + 1) as u32)
}

pub fn dashboard(conn: &Connection, ref_date: NaiveDate) -> AppResult<Value> {
    let cfg = crate::db::load_config(conn)?;
    let jm = *cfg.get("CFG_JUROS_MORA").unwrap_or(&0.02);
    let mu = *cfg.get("CFG_MULTA").unwrap_or(&0.02);

    // ---- Vendas
    let orders = query_maps(conn, "SELECT * FROM orders ORDER BY data ASC, id ASC", &[])?;
    let mut total_pedidos = 0i64;
    let mut receita_liquida = 0i64;
    let mut custo_total = 0i64;
    let mut lucro_bruto = 0i64;
    let mut descontos = 0i64;
    let mut campaign_revenue: HashMap<String, i64> = HashMap::new();
    let mut sales_by_month: BTreeMap<String, (i64, i64)> = BTreeMap::new();
    let mut monthly_fin_prev: BTreeMap<String, (i64, i64)> = BTreeMap::new();
    let mut monthly_fin_real: BTreeMap<String, (i64, i64)> = BTreeMap::new();
    let mut product_sales: HashMap<String, (String, f64, i64)> = HashMap::new();
    let mut receita_ano = 0i64;

    for o in &orders {
        if !is_revenue_status(s_of(o, "status")) {
            continue;
        }
        let t = order_totals_for(conn, o)?;
        total_pedidos += 1;
        receita_liquida += t.receita_liquida;
        custo_total += t.custo_total;
        lucro_bruto += t.lucro_bruto;
        descontos += t.descontos;
        if let Some(cid) = o
            .get("id_campanha")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            *campaign_revenue.entry(cid.to_string()).or_insert(0) += t.receita_liquida;
        }
        if let Some(d) = o.get("data").and_then(|v| v.as_str()).and_then(parse_date) {
            let e = sales_by_month.entry(month_key(d)).or_insert((0, 0));
            e.0 += t.receita_liquida;
            e.1 += t.custo_total;
            if d.year() == ref_date.year() {
                receita_ano += t.receita_liquida;
            }
        }
        // Top produtos/serviços
        let items = query_maps(
            conn,
            "SELECT * FROM order_items WHERE id_pedido = ?1",
            &[SqlValue::Text(s_of(o, "id").to_string())],
        )?;
        let oc = o
            .get("comissao_perc")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.0);
        for it in &items {
            let itt = item_totals(conn, it, oc)?;
            let qty = it.get("quantidade").and_then(|v| v.as_f64()).unwrap_or(0.0);
            let tipo = it
                .get("tipo_item")
                .and_then(|v| v.as_str())
                .unwrap_or("Produto");
            let (key, label) =
                if tipo == "Serviço" {
                    let sid = it.get("id_servico").and_then(|v| v.as_str()).unwrap_or("");
                    let nome = match sid {
                        "" => it
                            .get("descricao")
                            .and_then(|v| v.as_str())
                            .unwrap_or("Serviço")
                            .to_string(),
                        _ => lookup_name(conn, "services", sid)?
                            .unwrap_or_else(|| "Serviço".to_string()),
                    };
                    (format!("S:{sid}:{nome}"), nome)
                } else {
                    let pid = it.get("id_produto").and_then(|v| v.as_str()).unwrap_or("");
                    let nome = match pid {
                        "" => it
                            .get("descricao")
                            .and_then(|v| v.as_str())
                            .unwrap_or("Produto")
                            .to_string(),
                        _ => lookup_name(conn, "products", pid)?
                            .unwrap_or_else(|| "Produto".to_string()),
                    };
                    (format!("P:{pid}:{nome}"), nome)
                };
            let e = product_sales.entry(key).or_insert((label, 0.0, 0));
            e.1 += qty;
            e.2 += itt.liquido;
        }
    }

    // ---- Financeiro
    let titles = query_maps(conn, "SELECT * FROM finance_titles", &[])?;
    let settled = settled_by_title(conn)?;
    let mut rec_total = 0i64;
    let mut rec_liq = 0i64;
    let mut rec_aberto = 0i64;
    let mut rec_vencido = 0i64;
    let mut pag_total = 0i64;
    let mut pag_liq = 0i64;
    let mut pag_aberto = 0i64;
    let mut pag_vencido = 0i64;
    let mut vencidos_qtd = 0i64;
    let mut despesas_cat: BTreeMap<String, i64> = BTreeMap::new();
    let mut titulos_por_id: HashMap<String, (String, bool)> = HashMap::new();
    let six_months: Vec<String> = (0..6)
        .rev()
        .map(|d| {
            let (y, m) = add_month(ref_date.year(), ref_date.month(), -d);
            format!("{y:04}-{m:02}")
        })
        .collect();

    for t in &titles {
        let id = s_of(t, "id").to_string();
        let liq = settled.get(&id).copied().unwrap_or(0);
        let ct = calc_title(t, liq, ref_date, jm, mu);
        titulos_por_id.insert(id, (ct.tipo.clone(), ct.cancelado));
        if ct.cancelado {
            continue;
        }
        let mk = month_key(ct.vencimento);
        if ct.tipo == "Pagar" {
            pag_total += ct.valor_atual;
            pag_liq += ct.liquidado.min(ct.valor_atual.max(ct.liquidado));
            pag_aberto += ct.saldo;
            if ct.situacao == "Vencido" {
                pag_vencido += ct.saldo;
            }
            if six_months.contains(&mk) {
                monthly_fin_prev.entry(mk).or_insert((0, 0)).1 += ct.valor_atual;
            }
            let grupo = match t.get("id_categoria").and_then(|v| v.as_str()) {
                Some(cid) if !cid.is_empty() => {
                    lookup_field(conn, "finance_categories", cid, "grupo")?
                        .and_then(|v| v.as_str().map(|s| s.to_string()))
                        .unwrap_or_else(|| "Sem categoria".to_string())
                }
                _ => "Sem categoria".to_string(),
            };
            *despesas_cat.entry(grupo).or_insert(0) += ct.valor_atual;
        } else {
            rec_total += ct.valor_atual;
            rec_liq += ct.liquidado;
            rec_aberto += ct.saldo;
            if ct.situacao == "Vencido" {
                rec_vencido += ct.saldo;
                vencidos_qtd += 1;
            }
            if six_months.contains(&mk) {
                monthly_fin_prev.entry(mk).or_insert((0, 0)).0 += ct.valor_atual;
            }
        }
    }
    // Realizado por data de liquidação
    let settlements = query_maps(
        conn,
        "SELECT s.data, s.valor, s.id_titulo FROM settlements s",
        &[],
    )?;
    for s in &settlements {
        let tid = s_of(s, "id_titulo");
        let (tipo, cancelado) = match titulos_por_id.get(tid) {
            Some(x) => x.clone(),
            None => continue,
        };
        if cancelado {
            continue;
        }
        if let Some(d) = s.get("data").and_then(|v| v.as_str()).and_then(parse_date) {
            let mk = month_key(d);
            if six_months.contains(&mk) {
                let e = monthly_fin_real.entry(mk).or_insert((0, 0));
                if tipo == "Pagar" {
                    e.1 += s.get("valor").and_then(|v| v.as_i64()).unwrap_or(0);
                } else {
                    e.0 += s.get("valor").and_then(|v| v.as_i64()).unwrap_or(0);
                }
            }
        }
    }
    let _ = rec_liq;
    let _ = pag_liq;

    // ---- Contas / caixa
    let accounts = query_maps(conn, "SELECT * FROM finance_accounts ORDER BY nome", &[])?;
    let mut saldo_inicial_total = 0i64;
    let mut contas_out = Vec::new();
    for a in &accounts {
        let aid = s_of(a, "id").to_string();
        let ini = a.get("saldo_inicial").and_then(|v| v.as_i64()).unwrap_or(0);
        let delta = query_one(
            conn,
            "SELECT COALESCE(SUM(CASE WHEN t.tipo = 'Pagar' THEN -s.valor ELSE s.valor END), 0) AS total
             FROM settlements s JOIN finance_titles t ON t.id = s.id_titulo
             WHERE s.id_conta = ?1 AND t.cancelado = 0",
            &[SqlValue::Text(aid.clone())],
        )?
        .and_then(|m| m.get("total").and_then(|v| v.as_i64()))
        .unwrap_or(0);
        saldo_inicial_total += ini;
        contas_out.push(json!({
            "id": aid,
            "nome": a.get("nome").cloned().unwrap_or(Value::Null),
            "tipo": a.get("tipo").cloned().unwrap_or(Value::Null),
            "saldo_inicial": reais(ini),
            "saldo_atual": reais(ini + delta),
        }));
    }
    let saldo_atual_total: i64 = contas_out
        .iter()
        .map(|c| cents(c.get("saldo_atual").unwrap_or(&Value::Null)))
        .sum();

    // ---- Estoque
    let balances = all_stock_balances(conn)?;
    let mut estoque_valor = 0i64;
    let mut abaixo_minimo = 0i64;
    let mut sem_estoque = 0i64;
    let mut estoque_status: BTreeMap<String, i64> = BTreeMap::new();
    for b in &balances {
        estoque_valor += cents(b.get("valor_estoque").unwrap_or(&Value::Null));
        match b.get("status").and_then(|v| v.as_str()).unwrap_or("OK") {
            "Abaixo do mínimo" | "Sem estoque" => {
                abaixo_minimo += 1;
                if b.get("status").and_then(|v| v.as_str()) == Some("Sem estoque") {
                    sem_estoque += 1;
                }
            }
            _ => {}
        }
        *estoque_status
            .entry(
                b.get("status")
                    .and_then(|v| v.as_str())
                    .unwrap_or("OK")
                    .to_string(),
            )
            .or_insert(0) += 1;
    }

    // ---- CRM
    let leads = query_maps(conn, "SELECT * FROM leads", &[])?;
    let prob_map = pipeline_prob_map(conn)?;
    let mut leads_abertos = 0i64;
    let mut pipeline_potencial = 0i64;
    let mut pipeline_ponderado = 0i64;
    let mut convertidos = 0i64;
    let mut funil: BTreeMap<String, (i64, i64, i64)> = BTreeMap::new();
    for l in &leads {
        let sit = s_of(l, "situacao");
        let estagio = s_of(l, "estagio").to_string();
        let vp = l
            .get("valor_potencial")
            .and_then(|v| v.as_i64())
            .unwrap_or(0);
        let prob = *prob_map.get(&estagio.to_lowercase()).unwrap_or(&0.0);
        if sit == "Convertido" {
            convertidos += 1;
        }
        if matches!(sit, "Aberto" | "Em andamento" | "Qualificado") {
            leads_abertos += 1;
            pipeline_potencial += vp;
            pipeline_ponderado += (vp as f64 * prob).round() as i64;
        }
        if !matches!(sit, "Perdido" | "Descartado") {
            let e = funil.entry(estagio).or_insert((0, 0, 0));
            e.0 += 1;
            e.1 += vp;
            e.2 += (vp as f64 * prob).round() as i64;
        }
    }
    let total_leads = leads.len() as i64;
    let clientes_ativos: i64 = conn.query_row(
        "SELECT COUNT(*) FROM clients WHERE situacao = 'Ativo'",
        [],
        |r| r.get(0),
    )?;
    let stages = query_maps(
        conn,
        "SELECT estagio, ordem FROM pipeline_stages WHERE ativo = 1 ORDER BY ordem, id",
        &[],
    )?;
    let mut funil_out: Vec<Value> = Vec::new();
    let mut seen: Vec<String> = Vec::new();
    for st in &stages {
        let nome = s_of(st, "estagio").to_lowercase();
        let mut qtd = 0i64;
        let mut pot = 0i64;
        let mut pond = 0i64;
        for (k, v) in &funil {
            if k.to_lowercase() == nome {
                qtd += v.0;
                pot += v.1;
                pond += v.2;
            }
        }
        seen.push(nome);
        funil_out.push(json!({"estagio": s_of(st, "estagio"), "qtd": qtd, "valor_potencial": reais(pot), "valor_ponderado": reais(pond)}));
    }
    for (k, v) in &funil {
        if !seen.contains(&k.to_lowercase()) && !k.is_empty() {
            funil_out.push(json!({"estagio": k, "qtd": v.0, "valor_potencial": reais(v.1), "valor_ponderado": reais(v.2)}));
        }
    }

    // ---- Compras
    let purchases = query_maps(
        conn,
        "SELECT status, quantidade, preco_unitario, frete, outras_despesas FROM purchases",
        &[],
    )?;
    let mut compras_valor = 0i64;
    let mut compras_recebidas = 0i64;
    let mut compras_recebidas_valor = 0i64;
    for p in &purchases {
        if s_of(p, "status") == "Cancelada" {
            continue;
        }
        let qty = p.get("quantidade").and_then(|v| v.as_f64()).unwrap_or(0.0);
        let unit = p
            .get("preco_unitario")
            .and_then(|v| v.as_i64())
            .unwrap_or(0);
        let frete = p.get("frete").and_then(|v| v.as_i64()).unwrap_or(0);
        let outras = p
            .get("outras_despesas")
            .and_then(|v| v.as_i64())
            .unwrap_or(0);
        let v = (qty * unit as f64).round() as i64 + frete + outras;
        compras_valor += v;
        if s_of(p, "status") == "Recebida" {
            compras_recebidas += 1;
            compras_recebidas_valor += v;
        }
    }

    // ---- Operações
    let os_rows = query_maps(conn, "SELECT * FROM service_orders", &[])?;
    let mut os_abertas = 0i64;
    let mut os_atrasadas = 0i64;
    for o in &os_rows {
        let st = s_of(o, "status");
        if !matches!(st, "Concluída" | "Cancelada") {
            os_abertas += 1;
            if o.get("data_previsao")
                .and_then(|v| v.as_str())
                .and_then(parse_date)
                .map(|p| p < ref_date)
                .unwrap_or(false)
            {
                os_atrasadas += 1;
            }
        }
    }
    let projetos_ativos: i64 = conn.query_row(
        "SELECT COUNT(*) FROM projects WHERE status = 'Em andamento'",
        [],
        |r| r.get(0),
    )?;
    let tasks = query_maps(conn, "SELECT status, prazo FROM tasks", &[])?;
    let tarefas_atrasadas = tasks
        .iter()
        .filter(|t| {
            matches!(s_of(t, "status"), "Pendente" | "Em andamento")
                && t.get("prazo")
                    .and_then(|v| v.as_str())
                    .and_then(parse_date)
                    .map(|p| p < ref_date)
                    .unwrap_or(false)
        })
        .count() as i64;

    // ---- Marketing
    let campaigns = query_maps(conn, "SELECT id, investimento, status FROM campaigns", &[])?;
    let mut investimento = 0i64;
    let mut receita_campanhas = 0i64;
    for c in &campaigns {
        investimento += c.get("investimento").and_then(|v| v.as_i64()).unwrap_or(0);
        if let Some(cid) = c.get("id").and_then(|v| v.as_str()) {
            receita_campanhas += campaign_revenue.get(cid).copied().unwrap_or(0);
        }
    }
    let leads_por_campanha: i64 = leads
        .iter()
        .filter(|l| {
            l.get("id_campanha")
                .and_then(|v| v.as_str())
                .map(|s| !s.is_empty())
                .unwrap_or(false)
        })
        .count() as i64;

    // ---- Documentos
    let docs = query_maps(conn, "SELECT data_validade, arquivado FROM documents", &[])?;
    let documentos_vencidos = docs
        .iter()
        .filter(|d| {
            d.get("arquivado").and_then(|v| v.as_i64()).unwrap_or(0) == 0
                && d.get("data_validade")
                    .and_then(|v| v.as_str())
                    .and_then(parse_date)
                    .map(|v| v < ref_date)
                    .unwrap_or(false)
        })
        .count() as i64;

    // ---- Séries
    let vendas_mensais: Vec<Value> = six_months
        .iter()
        .map(|mk| {
            let (receita, custo) = sales_by_month.get(mk).copied().unwrap_or((0, 0));
            json!({"mes": mk, "receita": reais(receita), "custos": reais(custo), "lucro": reais(receita - custo)})
        })
        .collect();
    let financeiro_mensal: Vec<Value> = six_months
        .iter()
        .map(|mk| {
            let (rp, pp) = monthly_fin_prev.get(mk).copied().unwrap_or((0, 0));
            let (rr, pr) = monthly_fin_real.get(mk).copied().unwrap_or((0, 0));
            json!({
                "mes": mk,
                "receber_previsto": reais(rp),
                "receber_realizado": reais(rr),
                "pagar_previsto": reais(pp),
                "pagar_realizado": reais(pr),
            })
        })
        .collect();
    let mut top_produtos: Vec<Value> = product_sales
        .values()
        .map(|(nome, qty, receita)| json!({"descricao": nome, "quantidade": (qty * 1e6).round() / 1e6, "receita": reais(*receita)}))
        .collect();
    top_produtos.sort_by(|a, b| {
        b.get("receita")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.0)
            .partial_cmp(&a.get("receita").and_then(|v| v.as_f64()).unwrap_or(0.0))
            .unwrap_or(std::cmp::Ordering::Equal)
    });
    top_produtos.truncate(5);

    // ---- Metas
    let meta_fat = *cfg.get("CFG_META_FAT").unwrap_or(&0.0);
    let meta_margem = *cfg.get("CFG_META_MARGEM").unwrap_or(&0.0);
    let margem_atual = div(lucro_bruto as f64, receita_liquida as f64).unwrap_or(0.0);

    // ---- Últimos pedidos
    let mut recentes: Vec<&Map<String, Value>> = orders.iter().collect();
    recentes.sort_by(|a, b| {
        s_of(b, "data")
            .cmp(s_of(a, "data"))
            .then_with(|| s_of(b, "id").cmp(s_of(a, "id")))
    });
    let mut ultimos_pedidos = Vec::new();
    for o in recentes.iter().take(6) {
        let t = order_totals_for(conn, o)?;
        let cliente = match s_of(o, "id_cliente") {
            "" => Value::Null,
            cid => lookup_name(conn, "clients", cid)?
                .map(Value::String)
                .unwrap_or(Value::Null),
        };
        ultimos_pedidos.push(json!({
            "id": s_of(o, "id"),
            "data": o.get("data").cloned().unwrap_or(Value::Null),
            "cliente": cliente,
            "status": o.get("status").cloned().unwrap_or(Value::Null),
            "receita_liquida": reais(t.receita_liquida),
            "lucro_bruto": reais(t.lucro_bruto),
            "margem_bruta": t.margem,
        }));
    }

    let margem_meta_atingida = meta_margem > 0.0 && margem_atual >= meta_margem;
    let pct = |part: f64, total: f64| div(part, total).map(round6).unwrap_or(0.0);

    Ok(json!({
        "data_referencia": ref_date.format("%Y-%m-%d").to_string(),
        "kpis": {
            "vendas": {
                "pedidos": total_pedidos,
                "receita_bruta": reais(receita_liquida + descontos),
                "descontos": reais(descontos),
                "receita_liquida": reais(receita_liquida),
                "custo_total": reais(custo_total),
                "lucro_bruto": reais(lucro_bruto),
                "margem_bruta": margem_atual,
                "ticket_medio": if total_pedidos > 0 { reais(receita_liquida / total_pedidos) } else { 0.0 },
            },
            "receber": {
                "total": reais(rec_total),
                "liquidado": reais(rec_liq),
                "em_aberto": reais(rec_aberto),
                "vencido": reais(rec_vencido),
                "a_vencer": reais(rec_aberto - rec_vencido),
                "inadimplencia_pct": pct(rec_vencido as f64, rec_aberto as f64),
                "titulos_vencidos": vencidos_qtd,
            },
            "pagar": {
                "total": reais(pag_total),
                "liquidado": reais(pag_liq),
                "em_aberto": reais(pag_aberto),
                "vencido": reais(pag_vencido),
                "a_vencer": reais(pag_aberto - pag_vencido),
            },
            "caixa": {
                "saldo_inicial": reais(saldo_inicial_total),
                "saldo_atual": reais(saldo_atual_total),
                "contas": contas_out,
            },
            "estoque": {
                "valor_custo": reais(estoque_valor),
                "itens": balances.len() as i64,
                "abaixo_minimo": abaixo_minimo,
                "sem_estoque": sem_estoque,
            },
            "crm": {
                "total_leads": total_leads,
                "leads_abertos": leads_abertos,
                "convertidos": convertidos,
                "taxa_conversao": pct(convertidos as f64, total_leads as f64),
                "pipeline_potencial": reais(pipeline_potencial),
                "pipeline_ponderado": reais(pipeline_ponderado),
                "clientes_ativos": clientes_ativos,
            },
            "compras": {
                "total": purchases.iter().filter(|p| s_of(p, "status") != "Cancelada").count() as i64,
                "valor": reais(compras_valor),
                "recebidas": compras_recebidas,
                "valor_recebido": reais(compras_recebidas_valor),
            },
            "operacoes": {
                "os_abertas": os_abertas,
                "os_atrasadas": os_atrasadas,
                "projetos_ativos": projetos_ativos,
                "tarefas_atrasadas": tarefas_atrasadas,
            },
            "marketing": {
                "campanhas": campaigns.len() as i64,
                "investimento": reais(investimento),
                "receita_atribuida": reais(receita_campanhas),
                "roi": div((receita_campanhas - investimento) as f64, investimento as f64).unwrap_or(0.0),
                "leads_atribuidos": leads_por_campanha,
            },
            "metas": {
                "meta_faturamento_ano": meta_fat,
                "receita_ano": reais(receita_ano),
                "atingimento_faturamento": div(receita_ano as f64, meta_fat).unwrap_or(0.0),
                "meta_margem": meta_margem,
                "margem_atual": margem_atual,
                "margem_meta_atingida": margem_meta_atingida,
            },
        },
        "alertas": {
            "titulos_vencidos": vencidos_qtd,
            "titulos_vencidos_valor": reais(rec_vencido),
            "estoque_baixo": abaixo_minimo,
            "tarefas_atrasadas": tarefas_atrasadas,
            "os_atrasadas": os_atrasadas,
            "documentos_vencidos": documentos_vencidos,
        },
        "series": {
            "vendas_mensais": vendas_mensais,
            "financeiro_mensal": financeiro_mensal,
            "funil_crm": funil_out,
            "top_produtos": top_produtos,
            "despesas_categoria": despesas_cat.iter().map(|(k, v)| json!({"grupo": k, "valor": reais(*v)})).collect::<Vec<_>>(),
            "estoque_status": estoque_status.iter().map(|(k, v)| json!({"status": k, "itens": v})).collect::<Vec<_>>(),
        },
        "contas": contas_out,
        "ultimos_pedidos": ultimos_pedidos,
    }))
}

fn round6(x: f64) -> f64 {
    (x * 1e6).round() / 1e6
}
