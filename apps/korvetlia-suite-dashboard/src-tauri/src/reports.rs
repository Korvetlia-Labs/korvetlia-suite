//! Relatórios gerenciais, exportação PDF/CSV e modelos CSV por entidade.
//!
//! - `list_reports` / `build_report`: dados reais do SQLite (vendas, financeiro,
//!   estoque, clientes).
//! - `report_csv`: CSV UTF-8 com BOM, separador `;` (pt-BR).
//! - `report_pdf`: gerador PDF 1.4 nativo (sem dependências externas), fonte
//!   Helvetica, texto em Latin-1/WinAnsi simplificado (acentos pt-BR suportados).
//! - `csv_models`: modelos CSV (cabeçalho = chaves dos campos persistidos) para
//!   todas as entidades físicas, usados como base de importação.

use crate::db::{now_rfc3339, PRODUCT_ID};
use crate::domain;
use crate::entities;
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use chrono::Datelike;
use rusqlite::Connection;
use serde_json::{json, Value};
use std::collections::BTreeMap;

pub const REPORTS: &[(&str, &str, &str)] = &[
    (
        "vendas",
        "Relatório de vendas",
        "Pedidos com totais derivados dos itens, cliente, status, custo e margem.",
    ),
    (
        "financeiro",
        "Relatório financeiro",
        "Títulos a receber e a pagar com liquidações, saldo, situação e aging.",
    ),
    (
        "estoque",
        "Relatório de estoque",
        "Saldos derivados dos movimentos, custo médio, valor em estoque e status.",
    ),
    (
        "clientes",
        "Relatório de clientes",
        "Carteira de clientes com pedidos, receita líquida e ticket médio.",
    ),
    (
        "dre",
        "DRE gerencial mensal",
        "Demonstrativo gerencial por mês: receita líquida, custos, lucro bruto, despesas e resultado.",
    ),
];

pub fn list_reports() -> Value {
    json!({
        "product_id": PRODUCT_ID,
        "formats": ["json", "csv", "pdf"],
        "reports": REPORTS.iter().map(|(code, title, desc)| json!({
            "code": code, "title": title, "description": desc,
            "json": format!("/api/reports/{code}"),
            "csv": format!("/api/reports/{code}?format=csv"),
            "pdf": format!("/api/reports/{code}?format=pdf"),
        })).collect::<Vec<_>>(),
    })
}

fn col(key: &str, label: &str, typ: &str) -> Value {
    json!({ "key": key, "label": label, "type": typ })
}

fn cell_text(v: &Value) -> String {
    match v {
        Value::Null => String::new(),
        Value::String(s) => s.clone(),
        Value::Bool(b) => {
            if *b {
                "Sim".into()
            } else {
                "Não".into()
            }
        }
        Value::Number(n) => n.to_string(),
        other => other.to_string(),
    }
}

fn fmt_money(v: f64) -> String {
    // Formatação estável em pt-BR sem depender de locale do sistema.
    let neg = v < 0.0;
    let abs = v.abs();
    let s = format!("{abs:.2}");
    let (int_part, dec_part) = s.split_once('.').unwrap_or((&s, "00"));
    let mut out = String::new();
    let bytes = int_part.as_bytes();
    for (i, b) in bytes.iter().enumerate() {
        if i > 0 && (bytes.len() - i) % 3 == 0 {
            out.push('.');
        }
        out.push(*b as char);
    }
    format!(
        "{}R$ {},{}{}",
        if neg { "-" } else { "" },
        out,
        dec_part,
        ""
    )
}

fn fmt_pct(v: f64) -> String {
    format!("{:.2}%", v * 100.0)
}

pub fn build_report(
    conn: &Connection,
    meta: &Meta,
    code: &str,
    ref_date: chrono::NaiveDate,
) -> AppResult<Value> {
    let _ = meta;
    let code_l = code.trim().to_lowercase();
    let (title, columns, rows): (&str, Vec<Value>, Vec<Value>) = match code_l.as_str() {
        "vendas" => {
            let orders = entities::query_maps(
                conn,
                "SELECT * FROM orders ORDER BY data DESC, id DESC",
                &[],
            )?;
            let mut rows = Vec::new();
            for o in &orders {
                let id = o.get("id").and_then(|v| v.as_str()).unwrap_or("");
                let t = domain::order_totals(conn, id)?.unwrap_or_default();
                let cliente = match o.get("id_cliente").and_then(|v| v.as_str()) {
                    Some(cid) if !cid.is_empty() => domain::lookup_name(conn, "clients", cid)?
                        .unwrap_or_else(|| cid.to_string()),
                    _ => String::new(),
                };
                let data = fmt_date(o.get("data"));
                rows.push(json!({
                    "id": id, "data": data, "cliente": cliente,
                    "status": o.get("status").cloned().unwrap_or(Value::Null),
                    "receita_liquida": domain::reais(t.receita_liquida),
                    "custo_total": domain::reais(t.custo_total),
                    "lucro_bruto": domain::reais(t.lucro_bruto),
                    "margem_bruta": t.margem,
                }));
            }
            (
                "Relatório de vendas",
                vec![
                    col("id", "Pedido", "text"),
                    col("data", "Data", "date"),
                    col("cliente", "Cliente", "text"),
                    col("status", "Status", "text"),
                    col("receita_liquida", "Receita líquida", "money"),
                    col("custo_total", "Custo total", "money"),
                    col("lucro_bruto", "Lucro bruto", "money"),
                    col("margem_bruta", "Margem bruta", "percent"),
                ],
                rows,
            )
        }
        "financeiro" => {
            let titles = entities::query_maps(
                conn,
                "SELECT * FROM finance_titles ORDER BY vencimento ASC, id ASC",
                &[],
            )?;
            let settled = domain::settled_by_title(conn)?;
            let cfg = crate::db::load_config(conn)?;
            let jm = *cfg.get("CFG_JUROS_MORA").unwrap_or(&0.02);
            let mu = *cfg.get("CFG_MULTA").unwrap_or(&0.02);
            let mut rows = Vec::new();
            for t in &titles {
                let id = t.get("id").and_then(|v| v.as_str()).unwrap_or("");
                let liq = settled.get(id).copied().unwrap_or(0);
                let ct = domain::calc_title(t, liq, ref_date, jm, mu);
                let contraparte = if t.get("tipo").and_then(|v| v.as_str()) == Some("Pagar") {
                    match t.get("id_fornecedor").and_then(|v| v.as_str()) {
                        Some(fid) if !fid.is_empty() => {
                            domain::lookup_name(conn, "suppliers", fid)?.unwrap_or_default()
                        }
                        _ => String::new(),
                    }
                } else {
                    match t.get("id_cliente").and_then(|v| v.as_str()) {
                        Some(cid) if !cid.is_empty() => {
                            domain::lookup_name(conn, "clients", cid)?.unwrap_or_default()
                        }
                        _ => String::new(),
                    }
                };
                rows.push(json!({
                    "tipo": ct.tipo, "id": id,
                    "descricao": t.get("descricao").cloned().unwrap_or(Value::Null),
                    "contraparte": contraparte,
                    "vencimento": ct.vencimento.format("%Y-%m-%d").to_string(),
                    "valor_atual": domain::reais(ct.valor_atual),
                    "liquidado": domain::reais(ct.liquidado),
                    "saldo": domain::reais(ct.saldo),
                    "situacao": ct.situacao,
                    "dias_atraso": ct.dias_atraso,
                    "faixa_aging": ct.faixa_aging,
                }));
            }
            (
                "Relatório financeiro",
                vec![
                    col("tipo", "Tipo", "text"),
                    col("id", "Título", "text"),
                    col("descricao", "Descrição", "text"),
                    col("contraparte", "Cliente/Fornecedor", "text"),
                    col("vencimento", "Vencimento", "date"),
                    col("valor_atual", "Valor atual", "money"),
                    col("liquidado", "Liquidado", "money"),
                    col("saldo", "Saldo", "money"),
                    col("situacao", "Situação", "text"),
                    col("dias_atraso", "Dias de atraso", "integer"),
                    col("faixa_aging", "Aging", "text"),
                ],
                rows,
            )
        }
        "estoque" => {
            let balances = domain::all_stock_balances(conn)?;
            let rows: Vec<Value> = balances
                .into_iter()
                .map(|b| {
                    json!({
                        "codigo": b.get("codigo").cloned().unwrap_or(Value::Null),
                        "descricao": b.get("descricao").cloned().unwrap_or(Value::Null),
                        "saldo_atual": b.get("saldo_atual").cloned().unwrap_or(Value::Null),
                        "custo_medio": b.get("custo_medio").cloned().unwrap_or(Value::Null),
                        "valor_estoque": b.get("valor_estoque").cloned().unwrap_or(Value::Null),
                        "estoque_minimo": b.get("estoque_minimo").cloned().unwrap_or(Value::Null),
                        "status": b.get("status").cloned().unwrap_or(Value::Null),
                    })
                })
                .collect();
            (
                "Relatório de estoque",
                vec![
                    col("codigo", "Código", "text"),
                    col("descricao", "Produto", "text"),
                    col("saldo_atual", "Saldo atual", "number"),
                    col("custo_medio", "Custo médio", "money"),
                    col("valor_estoque", "Valor em estoque", "money"),
                    col("estoque_minimo", "Estoque mínimo", "number"),
                    col("status", "Status", "text"),
                ],
                rows,
            )
        }
        "clientes" => {
            let clients = entities::query_maps(
                conn,
                "SELECT * FROM clients ORDER BY nome COLLATE NOCASE",
                &[],
            )?;
            let orders = entities::query_maps(conn, "SELECT * FROM orders", &[])?;
            let mut rows = Vec::new();
            for c in &clients {
                let cid = c.get("id").and_then(|v| v.as_str()).unwrap_or("");
                let mut count = 0i64;
                let mut receita = 0i64;
                for o in &orders {
                    if o.get("id_cliente").and_then(|v| v.as_str()) != Some(cid) {
                        continue;
                    }
                    if domain::is_revenue_status(
                        o.get("status").and_then(|v| v.as_str()).unwrap_or(""),
                    ) {
                        let t = domain::order_totals_for(conn, o)?;
                        count += 1;
                        receita += t.receita_liquida;
                    }
                }
                rows.push(json!({
                    "id": cid,
                    "nome": c.get("nome").cloned().unwrap_or(Value::Null),
                    "documento": c.get("documento").cloned().unwrap_or(Value::Null),
                    "cidade": c.get("cidade").cloned().unwrap_or(Value::Null),
                    "uf": c.get("uf").cloned().unwrap_or(Value::Null),
                    "situacao": c.get("situacao").cloned().unwrap_or(Value::Null),
                    "total_pedidos": count,
                    "receita_total": domain::reais(receita),
                    "ticket_medio": if count > 0 { domain::reais(receita / count) } else { 0.0 },
                }));
            }
            (
                "Relatório de clientes",
                vec![
                    col("id", "ID", "text"),
                    col("nome", "Nome", "text"),
                    col("documento", "CPF/CNPJ", "text"),
                    col("cidade", "Cidade", "text"),
                    col("uf", "UF", "text"),
                    col("situacao", "Situação", "text"),
                    col("total_pedidos", "Pedidos", "integer"),
                    col("receita_total", "Receita líquida", "money"),
                    col("ticket_medio", "Ticket médio", "money"),
                ],
                rows,
            )
        }
        "dre" => {
            let orders = entities::query_maps(conn, "SELECT * FROM orders", &[])?;
            let titles = entities::query_maps(conn, "SELECT * FROM finance_titles", &[])?;
            let settled = domain::settled_by_title(conn)?;
            let cfg = crate::db::load_config(conn)?;
            let jm = *cfg.get("CFG_JUROS_MORA").unwrap_or(&0.02);
            let mu = *cfg.get("CFG_MULTA").unwrap_or(&0.02);
            let mut months: BTreeMap<String, (i64, i64, i64)> = BTreeMap::new();
            let mut cash: BTreeMap<String, (i64, i64)> = BTreeMap::new();
            for back in (0..6i32).rev() {
                let y = ref_date.year();
                let mon = ref_date.month() as i32 - back;
                let (yy, mm) = if mon <= 0 {
                    (y - 1, mon + 12)
                } else if mon > 12 {
                    (y + 1, mon - 12)
                } else {
                    (y, mon)
                };
                let key = format!("{yy:04}-{mm:02}");
                months.insert(key.clone(), (0, 0, 0));
                cash.insert(key, (0, 0));
            }
            // Competência de vendas/CMV: data do pedido com status de receita.
            for o in &orders {
                if !domain::is_revenue_status(
                    o.get("status").and_then(|v| v.as_str()).unwrap_or(""),
                ) {
                    continue;
                }
                let Some(d) = o
                    .get("data")
                    .and_then(|v| v.as_str())
                    .and_then(|s| chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").ok())
                else {
                    continue;
                };
                let key = format!("{:04}-{:02}", d.year(), d.month());
                if let Some(e) = months.get_mut(&key) {
                    let tot = domain::order_totals_for(conn, o)?;
                    e.0 += tot.receita_liquida;
                    e.1 += tot.custo_total;
                }
            }
            // Competência de despesas: data_emissao do título a pagar (não o vencimento).
            let mut title_type: BTreeMap<String, String> = BTreeMap::new();
            for t in &titles {
                let id = t.get("id").and_then(|v| v.as_str()).unwrap_or("");
                let tipo = t.get("tipo").and_then(|v| v.as_str()).unwrap_or("");
                title_type.insert(id.to_string(), tipo.to_string());
                let liq = settled.get(id).copied().unwrap_or(0);
                let ct = domain::calc_title(t, liq, ref_date, jm, mu);
                if ct.cancelado || ct.tipo != "Pagar" {
                    continue;
                }
                let comp_date = t
                    .get("data_emissao")
                    .and_then(|v| v.as_str())
                    .and_then(|s| chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").ok())
                    .unwrap_or(ct.vencimento);
                let key = format!("{:04}-{:02}", comp_date.year(), comp_date.month());
                if let Some(e) = months.get_mut(&key) {
                    e.2 += ct.valor_atual;
                }
            }
            // Regime de caixa: liquidações/pagamentos pela data efetiva.
            let settlements = entities::query_maps(conn, "SELECT * FROM settlements", &[])?;
            for s in &settlements {
                let Some(d) = s
                    .get("data")
                    .and_then(|v| v.as_str())
                    .and_then(|s| chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").ok())
                else {
                    continue;
                };
                let key = format!("{:04}-{:02}", d.year(), d.month());
                let valor = s.get("valor").and_then(|v| v.as_i64()).unwrap_or(0);
                let tipo = s
                    .get("id_titulo")
                    .and_then(|v| v.as_str())
                    .and_then(|id| title_type.get(id))
                    .map(|s| s.as_str())
                    .unwrap_or("");
                if let Some(c) = cash.get_mut(&key) {
                    if tipo == "Receber" {
                        c.0 += valor;
                    } else if tipo == "Pagar" {
                        c.1 += valor;
                    }
                }
            }
            let rows: Vec<Value> = months.iter().map(|(mes, (rec, custo, desp))| {
                let lucro = rec - custo;
                let resultado = lucro - desp;
                let (rec_caixa, desp_caixa) = cash.get(mes).copied().unwrap_or((0, 0));
                let resultado_caixa = rec_caixa - desp_caixa;
                json!({
                    "mes": mes,
                    "receita_liquida": domain::reais(*rec),
                    "custos": domain::reais(*custo),
                    "lucro_bruto": domain::reais(lucro),
                    "despesas": domain::reais(*desp),
                    "resultado": domain::reais(resultado),
                    "margem_bruta": if *rec > 0 { lucro as f64 / *rec as f64 } else { 0.0 },
                    "margem_liquida": if *rec > 0 { resultado as f64 / *rec as f64 } else { 0.0 },
                    "receita_caixa": domain::reais(rec_caixa),
                    "despesas_caixa": domain::reais(desp_caixa),
                    "resultado_caixa": domain::reais(resultado_caixa),
                    "margem_caixa": if rec_caixa > 0 { resultado_caixa as f64 / rec_caixa as f64 } else { 0.0 },
                })
            }).collect();
            (
                "DRE gerencial mensal",
                vec![
                    col("mes", "Mês", "text"),
                    col("receita_liquida", "Receita líquida (competência)", "money"),
                    col("custos", "Custos/CMV (competência)", "money"),
                    col("lucro_bruto", "Lucro bruto (competência)", "money"),
                    col("despesas", "Despesas operacionais (competência)", "money"),
                    col("resultado", "Resultado gerencial (competência)", "money"),
                    col("margem_bruta", "Margem bruta (competência)", "percent"),
                    col("margem_liquida", "Margem líquida (competência)", "percent"),
                    col("receita_caixa", "Receita de Caixa (liquidações)", "money"),
                    col("despesas_caixa", "Despesas de Caixa (pagamentos)", "money"),
                    col("resultado_caixa", "Resultado de Caixa", "money"),
                    col("margem_caixa", "Margem de Caixa", "percent"),
                ],
                rows,
            )
        }
        _ => {
            return Err(AppError::not_found(format!(
                "Relatório '{code}' não encontrado."
            )))
        }
    };
    Ok(json!({
        "code": code_l,
        "product_id": PRODUCT_ID,
        "title": title,
        "generated_at": now_rfc3339(),
        "reference_date": ref_date.format("%Y-%m-%d").to_string(),
        "columns": columns,
        "rows": rows,
        "total": rows.len(),
        "notice": "Relatório gerencial do Korvetlia Suite — não substitui contabilidade, sistema fiscal oficial ou folha de pagamento.",
    }))
}

fn fmt_date(v: Option<&Value>) -> String {
    v.and_then(|v| v.as_str())
        .map(|s| s.get(..10).unwrap_or(s).to_string())
        .unwrap_or_default()
}

fn cell_export(v: &Value, typ: &str) -> String {
    match typ {
        "money" => v.as_f64().map(fmt_money).unwrap_or_else(|| cell_text(v)),
        "percent" => v.as_f64().map(fmt_pct).unwrap_or_else(|| cell_text(v)),
        _ => cell_text(v),
    }
}

pub fn report_csv(report: &Value) -> String {
    let mut out = String::from("\u{FEFF}");
    let cols = report["columns"].as_array().cloned().unwrap_or_default();
    let labels: Vec<String> = cols
        .iter()
        .map(|c| csv_escape(c["label"].as_str().unwrap_or("")))
        .collect();
    out.push_str(&labels.join(";"));
    out.push_str("\r\n");
    if let Some(rows) = report["rows"].as_array() {
        for row in rows {
            let vals: Vec<String> = cols
                .iter()
                .map(|c| {
                    let key = c["key"].as_str().unwrap_or("");
                    let typ = c["type"].as_str().unwrap_or("text");
                    let v = row.get(key).unwrap_or(&Value::Null);
                    csv_escape(&cell_export(v, typ))
                })
                .collect();
            out.push_str(&vals.join(";"));
            out.push_str("\r\n");
        }
    }
    out
}

fn csv_escape(s: &str) -> String {
    if s.contains(';') || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

// ------------------------------------------------------------------ PDF nativo

fn pdf_escape_latin1(s: &str) -> String {
    let mut out = String::new();
    for ch in s.chars() {
        let code = ch as u32;
        match ch {
            '\\' => out.push_str("\\\\"),
            '(' => out.push_str("\\("),
            ')' => out.push_str("\\)"),
            '\r' | '\n' => out.push(' '),
            _ if code < 128 => out.push(ch),
            _ if code <= 255 => out.push_str(&format!("\\{:03o}", code)),
            _ => match ch {
                '—' | '–' => out.push('-'),
                '…' => out.push_str("..."),
                '“' | '”' => out.push('"'),
                '‘' | '’' => out.push('\''),
                '•' => out.push_str("\\225"),
                _ => out.push('?'),
            },
        }
    }
    out
}

/// Gera um PDF 1.4 simples e válido com o relatório em texto (A4 retrato).
pub fn report_pdf(report: &Value) -> AppResult<Vec<u8>> {
    let title = report["title"]
        .as_str()
        .unwrap_or("Relatório Korvetlia Suite");
    let generated = report["generated_at"].as_str().unwrap_or("");
    let cols = report["columns"].as_array().cloned().unwrap_or_default();
    let rows = report["rows"].as_array().cloned().unwrap_or_default();

    let header_cells: Vec<String> = cols
        .iter()
        .map(|c| c["label"].as_str().unwrap_or("").to_string())
        .collect();
    let header_line = header_cells.join(" | ");

    let mut lines: Vec<String> = Vec::new();
    lines.push(title.to_string());
    lines.push(format!(
        "KORVETLIA SUITE · product_id korvetlia-suite · gerado em {generated}"
    ));
    lines.push(format!(
        "Data de referência: {} · {} registro(s) · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.",
        report["reference_date"].as_str().unwrap_or(""),
        rows.len()
    ));
    lines.push(String::new());
    lines.push(header_line.clone());
    lines.push("-".repeat(header_line.chars().count().min(105)));
    for row in &rows {
        let vals: Vec<String> = cols
            .iter()
            .map(|c| {
                let key = c["key"].as_str().unwrap_or("");
                let typ = c["type"].as_str().unwrap_or("text");
                cell_export(row.get(key).unwrap_or(&Value::Null), typ)
            })
            .collect();
        let mut line = vals.join(" | ");
        if line.chars().count() > 118 {
            line = line.chars().take(115).collect::<String>() + "...";
        }
        lines.push(line);
    }
    if rows.is_empty() {
        lines.push("(sem registros)".to_string());
    }
    lines.push(String::new());
    lines.push(
        "Documento gerencial — não substitui contabilidade ou sistema fiscal oficial.".to_string(),
    );

    Ok(render_text_pdf(&lines))
}

/// Gera um PDF 1.4 paginado (A4 retrato, Helvetica 8.5) a partir de linhas de texto.
/// Usado pelos relatórios e pelo PDF nativo do workbook completo (sem LibreOffice).
pub fn render_text_pdf(lines: &[String]) -> Vec<u8> {
    // Paginação: A4 595x842; margem 40; fonte 8.5; ~58 linhas/página.
    let lines_per_page = 58usize;
    let pages: Vec<&[String]> = lines.chunks(lines_per_page).collect();
    let page_count = pages.len().max(1);

    // Objetos: 1 Catalog, 2 Pages, 3 Font, depois pares (Page, Contents).
    let mut objects: Vec<Vec<u8>> = Vec::new();
    let mut page_ids: Vec<usize> = Vec::new();
    let mut next_id = 4usize;
    // Pré-aloca os ids das páginas: 4,6,8...
    for _ in 0..page_count {
        page_ids.push(next_id);
        next_id += 2;
    }
    let kids = page_ids
        .iter()
        .map(|id| format!("{id} 0 R"))
        .collect::<Vec<_>>()
        .join(" ");
    objects.push(b"<< /Type /Catalog /Pages 2 0 R >>".to_vec());
    objects.push(format!("<< /Type /Pages /Count {page_count} /Kids [ {kids} ] >>").into_bytes());
    objects.push(
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
            .to_vec(),
    );
    for (pi, page_lines) in pages.iter().enumerate() {
        let page_id = page_ids[pi];
        let content_id = page_id + 1;
        objects.push(
            format!(
                "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>"
            )
            .into_bytes(),
        );
        let mut content = String::new();
        content.push_str("BT\n/F1 8.5 Tf\n");
        let mut y = 800i32;
        for line in page_lines.iter() {
            content.push_str(&format!(
                "1 0 0 1 40 {y} Tm ({}) Tj\n",
                pdf_escape_latin1(line)
            ));
            y -= 13;
        }
        content.push_str(&format!(
            "1 0 0 1 40 24 Tm (Pagina {} de {} - Korvetlia Suite) Tj\n",
            pi + 1,
            page_count
        ));
        content.push_str("ET\n");
        let content_bytes = content.into_bytes();
        let mut obj = format!("<< /Length {} >>\nstream\n", content_bytes.len()).into_bytes();
        obj.extend_from_slice(&content_bytes);
        obj.extend_from_slice(b"endstream");
        objects.push(obj);
    }

    let mut out: Vec<u8> = Vec::new();
    out.extend_from_slice(b"%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
    let mut offsets: Vec<usize> = Vec::new();
    for (i, obj) in objects.iter().enumerate() {
        offsets.push(out.len());
        out.extend_from_slice(format!("{} 0 obj\n", i + 1).as_bytes());
        out.extend_from_slice(obj);
        out.extend_from_slice(b"\nendobj\n");
    }
    let xref_pos = out.len();
    out.extend_from_slice(format!("xref\n0 {}\n", objects.len() + 1).as_bytes());
    out.extend_from_slice(b"0000000000 65535 f \n");
    for off in &offsets {
        out.extend_from_slice(format!("{off:010} 00000 n \n").as_bytes());
    }
    out.extend_from_slice(
        format!(
            "trailer\n<< /Size {} /Root 1 0 R >>\nstartxref\n{}\n%%EOF\n",
            objects.len() + 1,
            xref_pos
        )
        .as_bytes(),
    );
    out
}

// ------------------------------------------------------------------ modelos CSV

pub fn csv_models(meta: &Meta) -> Value {
    let mut items = Vec::new();
    let mut names: Vec<&String> = meta.defs.keys().collect();
    names.sort();
    for name in names {
        let def = &meta.defs[name];
        if def.is_virtual || def.table().is_none() {
            continue;
        }
        let headers: Vec<String> = def
            .writable_fields()
            .into_iter()
            .filter(|f| f.typ != "id" || def.id_editable)
            .map(|f| f.key.clone())
            .collect();
        items.push(json!({
            "entity": name,
            "label": def.label,
            "headers": headers,
            "url": format!("/api/models/csv/{name}"),
        }));
    }
    json!({
        "product_id": PRODUCT_ID,
        "format": "csv",
        "encoding": "UTF-8 com BOM",
        "delimiter": ";",
        "total": items.len(),
        "items": items,
        "note": "Cabeçalhos usam as chaves técnicas dos campos; o importador aceita upsert por ID estável.",
    })
}

pub fn csv_model(meta: &Meta, entity: &str) -> AppResult<(String, String)> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual || def.table().is_none() {
        return Err(AppError::bad_request(format!(
            "Entidade '{entity}' é somente leitura/derivada e não possui modelo CSV de importação."
        )));
    }
    let headers: Vec<String> = def
        .writable_fields()
        .into_iter()
        .filter(|f| f.typ != "id" || def.id_editable)
        .map(|f| f.key.clone())
        .collect();
    let mut csv = String::from("\u{FEFF}");
    csv.push_str(&headers.join(";"));
    csv.push_str("\r\n");
    Ok((format!("modelo-{entity}.csv"), csv))
}
