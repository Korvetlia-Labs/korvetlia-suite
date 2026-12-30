//! Exportação e importação da planilha completa Korvetlia Suite (XLSX/ODS).
//!
//! - O template completo (`shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx`) é derivado
//!   do workbook oficial (121 abas) + módulos de Biblioteca/Operações do Dashboard.
//! - A exportação XLSX injeta os dados do SQLite apenas nas células de entrada mapeadas,
//!   preservando fórmulas, gráficos, validações, estilos e formatação condicional.
//! - A exportação ODS injeta os dados no template ODS embutido (OpenDocument nativo),
//!   sem depender de LibreOffice — funciona offline em desktop e mobile.
//! - A exportação PDF do workbook completo é nativa (gerador PDF embutido), também sem
//!   depender de LibreOffice; preserva 139 abas com rótulos/dados preenchidos.
//! - A importação lê XLSX/ODS com `calamine`, valida em transação com rollback (pré-visualização),
//!   exige confirmação, cria backup automático e aplica em transação (relatório por entidade).

use crate::backup;
use crate::db::{now_rfc3339, PRODUCT_ID};
use crate::entities;
use crate::error::{AppError, AppResult};
use crate::meta::{EntityDef, Meta};
use crate::reports;
use calamine::{Data, Reader};
use chrono::{Duration, NaiveDate};
use rusqlite::Connection;
use serde::Deserialize;
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::{Cursor, Read, Write};
use std::path::Path;
use zip::write::SimpleFileOptions;
use zip::{CompressionMethod, ZipArchive, ZipWriter};

pub const TEMPLATE_XLSX: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx"
));
pub const TEMPLATE_ODS: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.ods"
));
pub const MAPPING_JSON: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/workbook_mapping.json"
));
pub const EXPORT_PRODUCT_ID: &str = PRODUCT_ID;
pub const TEMPLATE_SHEETS: usize = 139;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DataMode {
    WithData,
    Empty,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExportFormat {
    Xlsx,
    Ods,
    Pdf,
}

impl DataMode {
    pub fn parse(s: &str) -> AppResult<Self> {
        match s {
            "with_data" | "com_dados" => Ok(DataMode::WithData),
            "empty" | "vazia" => Ok(DataMode::Empty),
            _ => Err(AppError::bad_request(
                "data_mode inválido (use 'with_data' ou 'empty').",
            )),
        }
    }
}
impl ExportFormat {
    pub fn parse(s: &str) -> AppResult<Self> {
        match s.to_ascii_lowercase().as_str() {
            "xlsx" => Ok(ExportFormat::Xlsx),
            "ods" => Ok(ExportFormat::Ods),
            "pdf" => Ok(ExportFormat::Pdf),
            _ => Err(AppError::bad_request(
                "format inválido (use 'xlsx', 'ods' ou 'pdf').",
            )),
        }
    }
    pub fn extension(&self) -> &'static str {
        match self {
            ExportFormat::Xlsx => "xlsx",
            ExportFormat::Ods => "ods",
            ExportFormat::Pdf => "pdf",
        }
    }
}

#[derive(Debug, Deserialize)]
struct Mapping {
    sheets: BTreeMap<String, SheetMap>,
    entities: BTreeMap<String, EntityMap>,
    #[serde(default)]
    library_sheets: Vec<String>,
}
#[derive(Debug, Deserialize)]
struct SheetMap {
    capacity: usize,
}
#[derive(Debug, Deserialize)]
struct EntityMap {
    targets: Vec<TargetMap>,
}
#[derive(Debug, Deserialize, Clone)]
struct TargetMap {
    sheet: String,
    columns: BTreeMap<String, String>,
    #[serde(default)]
    filter: Option<FilterMap>,
    #[serde(default = "default_first_row")]
    first_row: usize,
    #[serde(default)]
    bool_fields: Vec<String>,
}
#[derive(Debug, Deserialize, Clone)]
struct FilterMap {
    field: String,
    contains: String,
}
fn default_first_row() -> usize {
    5
}

fn load_mapping() -> AppResult<Mapping> {
    serde_json::from_str(MAPPING_JSON)
        .map_err(|e| AppError::internal(format!("mapeamento da planilha inválido: {e}")))
}

// ------------------------------------------------------------------ helpers

fn col_to_index(col: &str) -> usize {
    let mut n = 0usize;
    for ch in col.chars() {
        n = n * 26 + (ch as u8 - b'A' + 1) as usize;
    }
    n
}

fn xml_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 8);
    for c in s.chars() {
        match c {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&apos;"),
            c if (c as u32) < 0x20 && c != '\n' && c != '\r' && c != '\t' => out.push(' '),
            c => out.push(c),
        }
    }
    out
}

#[derive(Debug, Clone)]
enum CellVal {
    Text(String),
    Number(f64),
}

fn excel_serial(date: &str) -> Option<f64> {
    let d = NaiveDate::parse_from_str(date.trim().get(..10).unwrap_or(""), "%Y-%m-%d").ok()?;
    let epoch = NaiveDate::from_ymd_opt(1899, 12, 30)?;
    Some((d - epoch).num_days() as f64)
}

fn date_from_excel_serial(serial: f64) -> Option<String> {
    if !(1.0..=2958465.0).contains(&serial) {
        return None;
    }
    let epoch = NaiveDate::from_ymd_opt(1899, 12, 30)?;
    let days = serial.trunc() as i64;
    (epoch + Duration::days(days))
        .format("%Y-%m-%d")
        .to_string()
        .into()
}

fn api_value_for_field(field: &crate::meta::FieldDef, raw: Option<&Value>) -> Value {
    match raw {
        Some(v) if !v.is_null() => entities::db_to_api(field, v.clone()),
        _ => Value::Null,
    }
}

/// Carrega registros de uma entidade já convertidos para valores de API (reais em vez de centavos etc.).
fn load_entity_records(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
) -> AppResult<Vec<Map<String, Value>>> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if entity == "stock_balances" {
        return Ok(crate::domain::all_stock_balances(conn)?
            .into_iter()
            .filter_map(|v| v.as_object().cloned())
            .collect());
    }
    if def.is_virtual || def.readonly {
        return Ok(Vec::new());
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal(format!("Entidade '{entity}' sem tabela")))?;
    let raw = entities::query_maps(conn, &format!("SELECT * FROM \"{table}\" ORDER BY id"), &[])?;
    let ref_date = crate::entities::ref_date_from_param(None)?;
    let mut out = Vec::new();
    for mut rec in raw {
        let mut api = Map::new();
        api.insert("id".to_string(), rec.remove("id").unwrap_or(Value::Null));
        for f in &def.fields {
            if f.key == "id" {
                continue;
            }
            let raw_v = rec.get(&f.key).cloned();
            let mut v = api_value_for_field(f, raw_v.as_ref());
            if let Some(s) = v.as_str() {
                if s.is_empty()
                    && matches!(f.typ.as_str(), "number" | "integer" | "percent" | "money")
                {
                    v = Value::Null;
                }
            }
            api.insert(f.key.clone(), v);
        }
        crate::domain::enrich_record(conn, entity, def, &mut api, ref_date)?;
        out.push(api);
    }
    Ok(out)
}

fn field_type<'a>(def: &'a EntityDef, key: &str) -> Option<&'a str> {
    def.fields
        .iter()
        .find(|f| f.key == key)
        .map(|f| f.typ.as_str())
}

fn cell_value_for(
    def: &EntityDef,
    source_key: &str,
    value: &Value,
    bool_field: bool,
) -> Option<CellVal> {
    if value.is_null() {
        return None;
    }
    if bool_field {
        let b = match value {
            Value::Bool(b) => *b,
            Value::Number(n) => n.as_f64().unwrap_or(0.0) != 0.0,
            Value::String(s) => matches!(
                s.trim().to_lowercase().as_str(),
                "sim" | "true" | "1" | "não" | "nao" | "false" | "0"
            ),
            _ => false,
        };
        let b = match value {
            Value::String(s) => matches!(s.trim().to_lowercase().as_str(), "sim" | "true" | "1"),
            _ => b,
        };
        return Some(CellVal::Text(if b {
            "Sim".to_string()
        } else {
            "Não".to_string()
        }));
    }
    let typ = field_type(def, source_key);
    match (typ, value) {
        (Some("money" | "number" | "integer" | "percent"), v) => match v {
            Value::Number(n) => Some(CellVal::Number(n.as_f64().unwrap_or(0.0))),
            Value::String(s) => s.trim().parse::<f64>().ok().map(CellVal::Number),
            Value::Bool(b) => Some(CellVal::Number(if *b { 1.0 } else { 0.0 })),
            _ => None,
        },
        (Some("date"), v) => match v {
            Value::String(s) if !s.trim().is_empty() => excel_serial(s)
                .map(CellVal::Number)
                .or_else(|| Some(CellVal::Text(s.clone()))),
            _ => value_as_text(v).map(CellVal::Text),
        },
        (Some("json"), v) => match v {
            Value::String(s) => Some(CellVal::Text(s.clone())),
            other => serde_json::to_string(other).ok().map(CellVal::Text),
        },
        _ => value_as_text(value).map(CellVal::Text),
    }
}

fn value_as_text(v: &Value) -> Option<String> {
    match v {
        Value::Null => None,
        Value::String(s) => {
            if s.is_empty() {
                None
            } else {
                Some(s.clone())
            }
        }
        Value::Number(n) => Some(n.to_string()),
        Value::Bool(b) => Some(if *b {
            "Sim".to_string()
        } else {
            "Não".to_string()
        }),
        Value::Array(_) | Value::Object(_) => serde_json::to_string(v).ok(),
    }
}

/// Coleta todas as escritas de células (aba -> [(ref, valor)]) para o modo escolhido.
fn collect_cells(
    conn: &Connection,
    meta: &Meta,
    mapping: &Mapping,
) -> AppResult<BTreeMap<String, Vec<(String, CellVal)>>> {
    let mut per_sheet: BTreeMap<String, Vec<(String, CellVal)>> = BTreeMap::new();
    for (entity, emap) in &mapping.entities {
        let Some(def) = meta.def(entity) else {
            continue;
        };
        let records = load_entity_records(conn, meta, entity)?;
        for target in &emap.targets {
            let sheet_info = mapping.sheets.get(&target.sheet).ok_or_else(|| {
                AppError::internal(format!("aba '{0}' ausente no mapeamento", target.sheet))
            })?;
            let mut row_no = target.first_row;
            for rec in &records {
                if let Some(f) = &target.filter {
                    let fv = rec
                        .get(&f.field)
                        .and_then(|v| v.as_str())
                        .unwrap_or("")
                        .to_lowercase();
                    if !fv.contains(&f.contains.to_lowercase()) {
                        continue;
                    }
                }
                if row_no >= target.first_row + sheet_info.capacity {
                    return Err(AppError::validation(format!(
                        "Capacidade da aba '{}' excedida ao exportar '{}': limite de {} registros. Reduza os dados ou amplie a planilha.",
                        target.sheet, entity, sheet_info.capacity
                    )));
                }
                // campos especiais derivados
                let mut rec2 = rec.clone();
                if entity == "order_items" {
                    let cod = rec2
                        .get("id_produto")
                        .and_then(Value::as_str)
                        .filter(|s| !s.is_empty())
                        .or_else(|| {
                            rec2.get("id_servico")
                                .and_then(Value::as_str)
                                .filter(|s| !s.is_empty())
                        })
                        .unwrap_or("")
                        .to_string();
                    rec2.insert("__codigo_item".into(), json!(cod));
                    let dv = rec2
                        .get("desconto_valor")
                        .and_then(Value::as_f64)
                        .unwrap_or(0.0);
                    let computed = if dv > 0.0 {
                        dv
                    } else {
                        let qtd = rec2
                            .get("quantidade")
                            .and_then(Value::as_f64)
                            .unwrap_or(0.0);
                        let preco = rec2
                            .get("preco_unitario")
                            .and_then(Value::as_f64)
                            .unwrap_or(0.0);
                        let pct = rec2
                            .get("desconto_pct")
                            .and_then(Value::as_f64)
                            .unwrap_or(0.0);
                        (qtd * preco * pct * 100.0).round() / 100.0
                    };
                    rec2.insert("__desconto_valor".into(), json!(computed));
                }
                for (source_key, wb_col) in &target.columns {
                    let Some(cell_val) = rec2.get(source_key).filter(|v| !v.is_null()) else {
                        continue;
                    };
                    let bool_field = target.bool_fields.contains(source_key);
                    let base_key = source_key.trim_start_matches('_');
                    let cv = cell_value_for(def, base_key, cell_val, bool_field);
                    if let Some(cv) = cv {
                        per_sheet
                            .entry(target.sheet.clone())
                            .or_default()
                            .push((format!("{wb_col}{row_no}"), cv));
                    }
                }
                row_no += 1;
            }
        }
    }
    Ok(per_sheet)
}

fn attr_value(tag: &str, name: &str) -> Option<String> {
    let pat = format!("{name}=\"");
    let i = tag.find(&pat)? + pat.len();
    let rest = &tag[i..];
    let end = rest.find('"')?;
    Some(rest[..end].to_string())
}

/// Mapeia nome da aba -> caminho dentro do ZIP (xl/worksheets/sheetN.xml).
fn sheet_paths(files: &BTreeMap<String, Vec<u8>>) -> AppResult<HashMap<String, String>> {
    let wb = String::from_utf8_lossy(
        files
            .get("xl/workbook.xml")
            .ok_or_else(|| AppError::internal("template sem xl/workbook.xml"))?,
    );
    let rels = String::from_utf8_lossy(
        files
            .get("xl/_rels/workbook.xml.rels")
            .ok_or_else(|| AppError::internal("template sem rels"))?,
    );
    let mut rid_to_target: HashMap<String, String> = HashMap::new();
    for tag in rels.split('<').filter(|t| t.starts_with("Relationship")) {
        let full = format!("<{tag}");
        let end = full.find('>').map(|i| i + 1).unwrap_or(full.len());
        let tag = &full[..end];
        if let (Some(id), Some(target)) = (attr_value(tag, "Id"), attr_value(tag, "Target")) {
            let clean = target.trim_start_matches('/').to_string();
            let clean = if clean.starts_with("xl/") {
                clean
            } else {
                format!("xl/{clean}")
            };
            rid_to_target.insert(id, clean);
        }
    }
    let mut out = HashMap::new();
    for tag in wb.split('<').filter(|t| t.starts_with("sheet ")) {
        let full = format!("<{tag}");
        let end = full.find('>').map(|i| i + 1).unwrap_or(full.len());
        let tag = &full[..end];
        let name = attr_value(tag, "name").map(|s| s.replace("&amp;", "&").replace("&apos;", "'"));
        let rid = attr_value(tag, "r:id");
        if let (Some(n), Some(r)) = (name, rid) {
            if let Some(p) = rid_to_target.get(&r) {
                out.insert(n, p.clone());
            }
        }
    }
    Ok(out)
}

fn find_cell_span(row_xml: &str, cell_ref: &str) -> Option<(usize, usize)> {
    let pat = format!("<c r=\"{cell_ref}\"");
    let start = row_xml.find(&pat)?;
    let after = &row_xml[start + pat.len()..];
    let tag_end_rel = after.find('>')?;
    let gt = start + pat.len() + tag_end_rel;
    if row_xml.as_bytes().get(gt.wrapping_sub(1)) == Some(&b'/') {
        return Some((start, gt + 1));
    }
    let close = row_xml[gt + 1..].find("</c>")? + gt + 1 + 4;
    Some((start, close))
}

fn build_cell_xml(cell_ref: &str, style_attr: &str, val: &CellVal) -> String {
    match val {
        CellVal::Text(s) => format!(
            "<c r=\"{cell_ref}\"{style_attr} t=\"inlineStr\"><is><t xml:space=\"preserve\">{}</t></is></c>",
            xml_escape(s)
        ),
        CellVal::Number(n) => {
            let num = if n.fract() == 0.0 { format!("{}", *n as i64) } else { format!("{}", n) };
            format!("<c r=\"{cell_ref}\"{style_attr}><v>{num}</v></c>")
        }
    }
}

fn set_cell_in_xml(xml: &str, cell_ref: &str, val: &CellVal) -> Result<String, String> {
    let row_num: usize = cell_ref
        .chars()
        .filter(|c| c.is_ascii_digit())
        .collect::<String>()
        .parse()
        .map_err(|_| format!("ref inválida {cell_ref}"))?;
    let pat = format!("<row r=\"{row_num}\"");
    let row_start = xml
        .find(&pat)
        .ok_or_else(|| format!("linha {row_num} não encontrada na aba"))?;
    let row_open_end = row_start + xml[row_start..].find('>').ok_or("tag row inválida")? + 1;
    if xml[row_start..row_open_end].ends_with("/>") {
        return Err(format!(
            "linha {row_num} está auto-fechada; template inesperado"
        ));
    }
    let row_end = xml[row_open_end..]
        .find("</row>")
        .ok_or("fim de row não encontrado")?
        + row_open_end;
    let row_xml = &xml[row_start..row_end];
    let (cell_start, cell_end) = find_cell_span(row_xml, cell_ref)
        .ok_or_else(|| format!("célula {cell_ref} não existe no template"))?;
    let original_cell = &row_xml[cell_start..cell_end];
    let open_tag_end = original_cell
        .find('>')
        .map(|i| i + 1)
        .unwrap_or(original_cell.len());
    let style_attr = {
        let open = &original_cell[..open_tag_end];
        match attr_value(open, "s") {
            Some(s) => format!(" s=\"{s}\""),
            None => String::new(),
        }
    };
    let new_cell = build_cell_xml(cell_ref, &style_attr, val);
    let abs_start = row_start + cell_start;
    let abs_end = row_start + cell_end;
    let _ = col_to_index("");
    let mut out = String::with_capacity(xml.len() + new_cell.len());
    out.push_str(&xml[..abs_start]);
    out.push_str(&new_cell);
    out.push_str(&xml[abs_end..]);
    Ok(out)
}

/// Exporta a planilha completa em XLSX (template completo + dados opcionais).
pub fn export_xlsx(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    let mapping = load_mapping()?;
    // Lê o template para um mapa de arquivos (permite editar múltiplas abas e reempacotar).
    let mut template_files: BTreeMap<String, Vec<u8>> = BTreeMap::new();
    {
        let mut zip = ZipArchive::new(Cursor::new(TEMPLATE_XLSX))
            .map_err(|e| AppError::internal(format!("template XLSX inválido: {e}")))?;
        for i in 0..zip.len() {
            let mut f = zip
                .by_index(i)
                .map_err(|e| AppError::internal(format!("falha ao ler template: {e}")))?;
            let name = f
                .name()
                .map_err(|e| AppError::internal(format!("nome de entrada ZIP inválido: {e}")))?
                .to_string();
            let mut buf = Vec::new();
            f.read_to_end(&mut buf)
                .map_err(|e| AppError::internal(format!("falha ao ler '{name}': {e}")))?;
            template_files.insert(name, buf);
        }
    }
    let paths = sheet_paths(&template_files)?;
    if mode == DataMode::WithData {
        // Carrega, para cada entidade mapeada, os registros do banco e valida que a aba/célula existe.
        let cells = collect_cells(conn, meta, &mapping)?;
        for (sheet, updates) in cells {
            let path = paths
                .get(&sheet)
                .ok_or_else(|| AppError::internal(format!("aba '{sheet}' ausente no template")))?;
            let entry = template_files.get_mut(path).ok_or_else(|| {
                AppError::internal(format!("arquivo '{path}' ausente no template"))
            })?;
            let mut xml = String::from_utf8(std::mem::take(entry))
                .map_err(|_| AppError::internal(format!("XML inválido em '{path}'")))?;
            for (cell_ref, val) in updates {
                xml = set_cell_in_xml(&xml, &cell_ref, &val).map_err(|e| {
                    AppError::internal(format!("Falha ao preencher {sheet}!{cell_ref}: {e}"))
                })?;
            }
            *entry = xml.into_bytes();
        }
    }
    // Metadados do arquivo (título/assunto) para identificar produto/versão/data.
    let mut out = Cursor::new(Vec::<u8>::new());
    {
        let mut zipw = ZipWriter::new(&mut out);
        let opts = SimpleFileOptions::default().compression_method(CompressionMethod::Deflated);
        for (name, bytes) in &template_files {
            zipw.start_file(name.as_str(), opts)
                .map_err(|e| AppError::internal(format!("falha ao gerar XLSX: {e}")))?;
            zipw.write_all(bytes)
                .map_err(|e| AppError::internal(format!("falha ao gravar '{name}': {e}")))?;
        }
        zipw.finish()
            .map_err(|e| AppError::internal(format!("falha ao finalizar XLSX: {e}")))?;
    }
    Ok(out.into_inner())
}

// ------------------------------------------------------------------ ODS nativo (template + injeção)

fn ods_remove_attr(tag: &str, name: &str) -> String {
    let pat = format!(" {name}=\"");
    if let Some(i) = tag.find(&pat) {
        let value_start = i + pat.len();
        if let Some(rel_end) = tag[value_start..].find('"') {
            let end = value_start + rel_end + 1;
            let mut out = String::with_capacity(tag.len());
            out.push_str(&tag[..i]);
            out.push_str(&tag[end..]);
            return out;
        }
    }
    tag.to_string()
}

fn ods_with_repeat(tag: &str, attr: &str, count: usize) -> String {
    let mut base = ods_remove_attr(tag, attr);
    if count <= 1 {
        return base;
    }
    let insert_at = if base.ends_with("/>") {
        base.len() - 2
    } else {
        base.len() - 1
    };
    base.insert_str(insert_at, &format!(" {attr}=\"{count}\""));
    base
}

fn ods_cell_ref(cell_ref: &str) -> AppResult<(usize, usize)> {
    let split = cell_ref
        .find(|c: char| c.is_ascii_digit())
        .ok_or_else(|| AppError::internal(format!("referência de célula inválida: {cell_ref}")))?;
    let col = col_to_index(&cell_ref[..split]);
    let row: usize = cell_ref[split..]
        .parse()
        .map_err(|_| AppError::internal(format!("referência de célula inválida: {cell_ref}")))?;
    Ok((row, col))
}

/// Constrói uma célula ODS preenchida reaproveitando estilo/validação da célula original.
fn ods_cell_with_value(cell_xml: &str, val: &CellVal) -> String {
    let open_end = cell_xml.find('>').map(|i| i + 1).unwrap_or(cell_xml.len());
    let open = &cell_xml[..open_end];
    let mut cleaned = open.to_string();
    for attr in [
        "table:number-columns-repeated",
        "table:formula",
        "office:value-type",
        "office:value",
        "office:date-value",
        "office:boolean-value",
        "office:string-value",
        "calcext:value-type",
    ] {
        cleaned = ods_remove_attr(&cleaned, attr);
    }
    if cleaned.ends_with("/>") {
        let len = cleaned.len();
        cleaned.replace_range(len - 2..len, ">");
    }
    let base = cleaned.strip_suffix('>').unwrap_or(&cleaned);
    match val {
        CellVal::Text(s) => {
            let text = s.replace(['\r', '\n'], " ");
            format!(
                "{base} office:value-type=\"string\" calcext:value-type=\"string\"><text:p>{}</text:p></table:table-cell>",
                xml_escape(&text)
            )
        }
        CellVal::Number(n) => {
            let num = if n.fract() == 0.0 {
                format!("{}", *n as i64)
            } else {
                format!("{n}")
            };
            format!(
                "{base} office:value-type=\"float\" office:value=\"{num}\" calcext:value-type=\"float\"><text:p>{num}</text:p></table:table-cell>"
            )
        }
    }
}

fn ods_repeat_cell(cell_xml: &str, count: usize) -> String {
    let open_end = cell_xml.find('>').map(|i| i + 1).unwrap_or(cell_xml.len());
    let open = ods_with_repeat(
        &cell_xml[..open_end],
        "table:number-columns-repeated",
        count,
    );
    format!("{open}{}", &cell_xml[open_end..])
}

fn ods_process_row_cells(content: &str, updates: &BTreeMap<usize, CellVal>) -> AppResult<String> {
    let mut out = String::with_capacity(content.len() + updates.len() * 120);
    let mut pos = 0usize;
    let mut col = 1usize;
    let mut remaining: HashSet<usize> = updates.keys().copied().collect();
    while pos < content.len() {
        let a = content[pos..].find("<table:table-cell").map(|i| i + pos);
        let b = content[pos..]
            .find("<table:covered-table-cell")
            .map(|i| i + pos);
        let next = match (a, b) {
            (Some(x), Some(y)) => Some(x.min(y)),
            (Some(x), None) | (None, Some(x)) => Some(x),
            (None, None) => None,
        };
        let Some(next) = next else {
            out.push_str(&content[pos..]);
            break;
        };
        out.push_str(&content[pos..next]);
        let is_covered = content[next..].starts_with("<table:covered-table-cell");
        let tag_name = if is_covered {
            "table:covered-table-cell"
        } else {
            "table:table-cell"
        };
        let open_end = next
            + content[next..]
                .find('>')
                .ok_or_else(|| AppError::internal("ODS: tag de célula sem fechamento"))?
            + 1;
        let open_tag = &content[next..open_end];
        let self_closing = open_tag.ends_with("/>");
        let close_pat = format!("</{tag_name}>");
        let cell_end = if self_closing {
            open_end
        } else {
            open_end
                + content[open_end..]
                    .find(&close_pat)
                    .ok_or_else(|| AppError::internal("ODS: célula sem fechamento"))?
                + close_pat.len()
        };
        let cell_xml = &content[next..cell_end];
        let rep: usize = attr_value(open_tag, "table:number-columns-repeated")
            .and_then(|v| v.parse().ok())
            .unwrap_or(1)
            .max(1);
        let start_col = col;
        let end_col = col + rep - 1;
        let inside: Vec<(usize, CellVal)> = updates
            .range(start_col..=end_col)
            .map(|(k, v)| (*k, v.clone()))
            .collect();
        if inside.is_empty() {
            out.push_str(cell_xml);
        } else {
            if is_covered {
                return Err(AppError::internal(
                    "ODS: coluna de dados mapeada caiu em célula coberta por mesclagem",
                ));
            }
            let mut cursor = start_col;
            for (target_col, val) in inside {
                if target_col > cursor {
                    out.push_str(&ods_repeat_cell(cell_xml, target_col - cursor));
                }
                out.push_str(&ods_cell_with_value(cell_xml, &val));
                remaining.remove(&target_col);
                cursor = target_col + 1;
            }
            if cursor <= end_col {
                out.push_str(&ods_repeat_cell(cell_xml, end_col - cursor + 1));
            }
        }
        col = end_col + 1;
        pos = cell_end;
    }
    if !remaining.is_empty() {
        return Err(AppError::internal(format!(
            "ODS: coluna(s) mapeada(s) não encontrada(s) na linha: {:?}",
            remaining
        )));
    }
    Ok(out)
}

fn ods_process_row(row_xml: &str, updates: &BTreeMap<usize, CellVal>) -> AppResult<String> {
    let open_end = row_xml
        .find('>')
        .ok_or_else(|| AppError::internal("ODS: linha sem fechamento"))?
        + 1;
    let open_tag = &row_xml[..open_end];
    let self_closing = open_tag.ends_with("/>");
    let new_open = ods_with_repeat(open_tag, "table:number-rows-repeated", 1);
    let new_open = if new_open.ends_with("/>") {
        let len = new_open.len();
        let mut s = new_open;
        s.replace_range(len - 2..len, ">");
        s
    } else {
        new_open
    };
    let processed_cells = if self_closing {
        String::new()
    } else {
        let close = "</table:table-row>";
        let content = row_xml
            .strip_suffix(close)
            .map(|s| &s[open_end..])
            .ok_or_else(|| AppError::internal("ODS: fim de linha inválido"))?;
        ods_process_row_cells(content, updates)?
    };
    Ok(format!("{new_open}{processed_cells}</table:table-row>"))
}

fn ods_repeat_row(row_xml: &str, count: usize) -> String {
    if count <= 1 {
        return ods_with_repeat(row_xml, "table:number-rows-repeated", 1);
    }
    let open_end = row_xml.find('>').map(|i| i + 1).unwrap_or(row_xml.len());
    let open = ods_with_repeat(&row_xml[..open_end], "table:number-rows-repeated", count);
    format!("{open}{}", &row_xml[open_end..])
}

fn ods_inject_sheet(
    sheet_xml: &str,
    row_updates: &BTreeMap<usize, BTreeMap<usize, CellVal>>,
) -> AppResult<String> {
    let mut out = String::with_capacity(sheet_xml.len() + row_updates.len() * 200);
    let mut pos = 0usize;
    let mut row_no = 1usize;
    while let Some(rel) = sheet_xml[pos..].find("<table:table-row") {
        let start = pos + rel;
        out.push_str(&sheet_xml[pos..start]);
        let open_end = start
            + sheet_xml[start..]
                .find('>')
                .ok_or_else(|| AppError::internal("ODS: linha sem tag de abertura"))?
            + 1;
        let open_tag = &sheet_xml[start..open_end];
        let self_closing = open_tag.ends_with("/>");
        let close_pat = "</table:table-row>";
        let row_end = if self_closing {
            open_end
        } else {
            open_end
                + sheet_xml[open_end..]
                    .find(close_pat)
                    .ok_or_else(|| AppError::internal("ODS: linha sem fechamento"))?
                + close_pat.len()
        };
        let row_xml = &sheet_xml[start..row_end];
        let rep: usize = attr_value(open_tag, "table:number-rows-repeated")
            .and_then(|v| v.parse().ok())
            .unwrap_or(1)
            .max(1);
        let first_row = row_no;
        let last_row = row_no + rep - 1;
        let targets: Vec<(usize, &BTreeMap<usize, CellVal>)> = row_updates
            .range(first_row..=last_row)
            .map(|(r, u)| (*r, u))
            .collect();
        if targets.is_empty() {
            out.push_str(row_xml);
        } else {
            let mut cursor = first_row;
            for (target_row, updates) in targets {
                if target_row > cursor {
                    out.push_str(&ods_repeat_row(row_xml, target_row - cursor));
                }
                out.push_str(&ods_process_row(row_xml, updates)?);
                cursor = target_row + 1;
            }
            if cursor <= last_row {
                out.push_str(&ods_repeat_row(row_xml, last_row - cursor + 1));
            }
        }
        row_no = last_row + 1;
        pos = row_end;
    }
    out.push_str(&sheet_xml[pos..]);
    Ok(out)
}

fn ods_inject_content(
    content: &str,
    cells: &BTreeMap<String, Vec<(String, CellVal)>>,
) -> AppResult<String> {
    let mut by_sheet: BTreeMap<String, BTreeMap<usize, BTreeMap<usize, CellVal>>> = BTreeMap::new();
    for (sheet, list) in cells {
        let rows = by_sheet.entry(sheet.clone()).or_default();
        for (cell_ref, val) in list {
            let (row, col) = ods_cell_ref(cell_ref)?;
            rows.entry(row).or_default().insert(col, val.clone());
        }
    }
    let mut out = String::with_capacity(content.len() + 4096);
    let mut pos = 0usize;
    let marker = "<table:table table:name=\"";
    while let Some(rel) = content[pos..].find(marker) {
        let start = pos + rel;
        out.push_str(&content[pos..start]);
        let name_start = start + marker.len();
        let name_end = content[name_start..]
            .find('"')
            .map(|i| name_start + i)
            .ok_or_else(|| AppError::internal("ODS: nome de aba sem fechamento"))?;
        let name_raw = content[name_start..name_end]
            .replace("&amp;", "&")
            .replace("&apos;", "'")
            .replace("&quot;", "\"");
        let open_end = start
            + content[start..]
                .find('>')
                .ok_or_else(|| AppError::internal("ODS: aba sem fechamento de tag"))?
            + 1;
        let sheet_end = open_end
            + content[open_end..]
                .find("</table:table>")
                .ok_or_else(|| AppError::internal("ODS: aba sem fechamento"))?
            + "</table:table>".len();
        let sheet_xml = &content[start..sheet_end];
        match by_sheet.get(name_raw.as_str()) {
            Some(rows) => out.push_str(&ods_inject_sheet(sheet_xml, rows)?),
            None => out.push_str(sheet_xml),
        }
        pos = sheet_end;
    }
    out.push_str(&content[pos..]);
    Ok(out)
}

/// Exporta em ODS nativo a partir do template ODS embutido, sem LibreOffice.
/// Preserva fórmulas, estilos, validações, gráficos e as 139 abas do template.
pub fn export_ods_native(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    let mapping = load_mapping()?;
    let entries: Vec<(String, Vec<u8>)> = {
        let mut zip = ZipArchive::new(Cursor::new(TEMPLATE_ODS))
            .map_err(|e| AppError::internal(format!("template ODS inválido: {e}")))?;
        let mut entries = Vec::with_capacity(zip.len());
        for i in 0..zip.len() {
            let mut f = zip
                .by_index(i)
                .map_err(|e| AppError::internal(format!("falha ao ler template ODS: {e}")))?;
            let name = f
                .name()
                .map_err(|e| AppError::internal(format!("nome de entrada ZIP inválido: {e}")))?
                .to_string();
            let mut buf = Vec::new();
            f.read_to_end(&mut buf)
                .map_err(|e| AppError::internal(format!("falha ao ler '{name}': {e}")))?;
            entries.push((name, buf));
        }
        entries
    };
    let mut updated_entries = Vec::with_capacity(entries.len());
    for (name, bytes) in entries {
        if name == "content.xml" {
            let mut xml = String::from_utf8(bytes)
                .map_err(|_| AppError::internal("content.xml do ODS não é UTF-8"))?;
            if mode == DataMode::WithData {
                let cells = collect_cells(conn, meta, &mapping)?;
                xml = ods_inject_content(&xml, &cells)?;
            }
            updated_entries.push((name, xml.into_bytes()));
        } else {
            updated_entries.push((name, bytes));
        }
    }
    let mut cursor = Cursor::new(Vec::<u8>::new());
    {
        let mut zipw = ZipWriter::new(&mut cursor);
        for (idx, (name, bytes)) in updated_entries.iter().enumerate() {
            // ODF exige que "mimetype" seja o primeiro arquivo e armazenado sem compressão.
            let opts = if name == "mimetype" && idx == 0 {
                SimpleFileOptions::default().compression_method(CompressionMethod::Stored)
            } else {
                SimpleFileOptions::default().compression_method(CompressionMethod::Deflated)
            };
            zipw.start_file(name.as_str(), opts)
                .map_err(|e| AppError::internal(format!("falha ao gerar ODS: {e}")))?;
            zipw.write_all(bytes)
                .map_err(|e| AppError::internal(format!("falha ao gravar '{name}' no ODS: {e}")))?;
        }
        zipw.finish()
            .map_err(|e| AppError::internal(format!("falha ao finalizar ODS: {e}")))?;
    }
    Ok(cursor.into_inner())
}

/// Exporta em ODS nativo (compatibilidade da API; não depende de LibreOffice).
pub fn export_ods(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    export_ods_native(conn, meta, mode)
}

/// Exporta a planilha completa como PDF nativo, sem LibreOffice (desktop e mobile).
/// Inclui as 139 abas com rótulos e dados preenchidos; fórmulas são recalculadas ao
/// abrir o XLSX/ODS no aplicativo de planilha (o PDF é uma visualização gerencial).
pub fn export_pdf_native(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    let xlsx = export_xlsx(conn, meta, mode)?;
    let mut wb = calamine::open_workbook_auto_from_rs(Cursor::new(xlsx))
        .map_err(|e| AppError::internal(format!("falha ao ler workbook para PDF: {e}")))?;
    let mode_label = match mode {
        DataMode::WithData => "com dados",
        DataMode::Empty => "vazia",
    };
    let mut lines: Vec<String> = vec![
        "KORVETLIA SUITE — Workbook completo (139 abas)".to_string(),
        format!(
            "KORVETLIA SUITE · product_id korvetlia-suite · PDF nativo offline · versão {mode_label} · gerado em {}",
            now_rfc3339()
        ),
        "Rótulos e dados preenchidos por aba. Fórmulas, gráficos e recálculo ficam no XLSX/ODS; use os relatórios PDF para DRE/indicadores calculados.".to_string(),
        "PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.".to_string(),
        String::new(),
    ];
    let sheet_names = wb.sheet_names().to_vec();
    for name in sheet_names {
        lines.push(format!("=== ABA: {name} ==="));
        let range = wb
            .worksheet_range(&name)
            .map_err(|e| AppError::internal(format!("falha ao ler aba '{name}': {e}")))?;
        for (ri, row) in range.rows().enumerate() {
            let cells: Vec<String> = row
                .iter()
                .filter_map(|c| {
                    let s = format!("{c}").trim().replace(['\r', '\n'], " ");
                    if s.is_empty() {
                        None
                    } else {
                        Some(s)
                    }
                })
                .collect();
            if cells.is_empty() {
                continue;
            }
            let mut line = format!("R{:04}: {}", ri + 1, cells.join(" | "));
            if line.chars().count() > 118 {
                line = line.chars().take(115).collect::<String>() + "...";
            }
            lines.push(line);
        }
        lines.push(String::new());
    }
    Ok(reports::render_text_pdf(&lines))
}

/// Exporta a planilha completa como PDF nativo (compatibilidade da API; sem LibreOffice).
pub fn export_pdf(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    export_pdf_native(conn, meta, mode)
}

// ------------------------------------------------------------------ importação

fn cell_text(data: &Data) -> String {
    match data {
        Data::String(s) => s.clone(),
        Data::Float(f) => {
            if f.fract() == 0.0 {
                format!("{}", *f as i64)
            } else {
                format!("{f}")
            }
        }
        Data::Int(i) => i.to_string(),
        Data::Bool(b) => {
            if *b {
                "true".into()
            } else {
                "false".into()
            }
        }
        Data::DateTime(dt) => dt
            .as_datetime()
            .map(|d| d.format("%Y-%m-%d").to_string())
            .unwrap_or_else(|| dt.to_string()),
        Data::DateTimeIso(s) => s.chars().take(10).collect(),
        Data::DurationIso(s) => s.clone(),
        _ => String::new(),
    }
}

fn cell_to_json(typ: &str, data: &Data, field: &crate::meta::FieldDef) -> Result<Value, String> {
    if matches!(data, Data::Empty) {
        return Ok(Value::Null);
    }
    let raw = cell_text(data);
    let trimmed = raw.trim();
    if trimmed.is_empty() {
        return Ok(Value::Null);
    }
    match typ {
        "money" | "number" | "percent" => {
            let n = match data {
                Data::Float(f) => *f,
                Data::Int(i) => *i as f64,
                _ => entities::parse_pt_number_str(trimmed)
                    .ok_or_else(|| format!("valor numérico inválido: '{trimmed}'"))?,
            };
            Ok(json!(n))
        }
        "integer" => {
            let n = match data {
                Data::Float(f) => *f,
                Data::Int(i) => *i as f64,
                _ => entities::parse_pt_number_str(trimmed)
                    .ok_or_else(|| format!("inteiro inválido: '{trimmed}'"))?,
            };
            if n.fract().abs() > 1e-9 {
                return Err(format!("número inteiro esperado, recebido '{trimmed}'"));
            }
            Ok(json!(n.round() as i64))
        }
        "boolean" => {
            let low = trimmed.to_lowercase();
            let b = match low.as_str() {
                "sim" | "true" | "1" | "s" | "yes" => true,
                "não" | "nao" | "false" | "0" | "n" | "no" => false,
                _ => return Err(format!("booleano inválido: '{trimmed}' (use Sim/Não)")),
            };
            Ok(json!(b))
        }
        "date" => {
            if let Data::DateTime(dt) = data {
                if let Some(d) = dt.as_datetime() {
                    return Ok(json!(d.format("%Y-%m-%d").to_string()));
                }
            }
            if let Data::Float(f) = data {
                if let Some(d) = date_from_excel_serial(*f) {
                    return Ok(json!(d));
                }
            }
            if NaiveDate::parse_from_str(&trimmed[..trimmed.len().min(10)], "%Y-%m-%d").is_ok() {
                Ok(json!(trimmed[..trimmed.len().min(10)].to_string()))
            } else {
                Err(format!("data inválida: '{trimmed}' (use AAAA-MM-DD)"))
            }
        }
        "json" => match data {
            Data::String(s) => serde_json::from_str::<Value>(s).map_err(|_| {
                format!(
                    "JSON inválido em '{}': {}",
                    field.key,
                    s.chars().take(60).collect::<String>()
                )
            }),
            _ => Ok(json!(raw)),
        },
        "text" | "textarea" | "select" | "id" | "ref" => {
            // Para IDs/refs, células numéricas viram string canônica.
            Ok(json!(raw))
        }
        _ => Ok(json!(raw)),
    }
}

#[derive(Debug, Clone)]
struct ParsedRow {
    entity: String,
    sheet: String,
    row_number: usize,
    id: String,
    payload: Map<String, Value>,
}

/// Lê o arquivo (XLSX ou ODS) e retorna linhas interpretadas por entidade, mais erros de leitura/duplicidade.
fn parse_workbook(
    bytes: &[u8],
    meta: &Meta,
) -> AppResult<(Vec<ParsedRow>, Vec<Value>, Vec<String>)> {
    let mapping = load_mapping()?;
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let ext = if bytes.starts_with(b"PK") {
        "xlsx"
    } else {
        "bin"
    };
    let tmp = std::env::temp_dir().join(format!("kv-import-{}-{nanos}.{ext}", std::process::id()));
    std::fs::write(&tmp, bytes)
        .map_err(|e| AppError::internal(format!("falha ao preparar planilha para leitura: {e}")))?;
    let result = (|| -> AppResult<(Vec<ParsedRow>, Vec<Value>, Vec<String>)> {
        let mut wb = calamine::open_workbook_auto(&tmp).map_err(|e| {
            AppError::validation(format!(
                "Não foi possível abrir a planilha (use XLSX ou ODS exportado pelo Dashboard): {e}"
            ))
        })?;
        let mut rows_out: Vec<ParsedRow> = Vec::new();
        let mut errors: Vec<Value> = Vec::new();
        let mut warnings: Vec<String> = Vec::new();
        let mut seen: HashSet<(String, String)> = HashSet::new();
        for (entity, emap) in &mapping.entities {
            let Some(def) = meta.def(entity) else {
                continue;
            };
            if def.is_virtual || def.readonly {
                continue;
            }
            for target in &emap.targets {
                let Some(id_col) = target.columns.get("id") else {
                    continue;
                };
                let range = match wb.worksheet_range(&target.sheet) {
                    Ok(r) => r,
                    Err(_) => {
                        warnings.push(format!(
                            "Aba '{}' não encontrada na planilha (entidade {}).",
                            target.sheet, entity
                        ));
                        continue;
                    }
                };
                let capacity = mapping
                    .sheets
                    .get(&target.sheet)
                    .map(|s| s.capacity)
                    .unwrap_or(0);
                let col_idx: HashMap<String, usize> = target
                    .columns
                    .iter()
                    .map(|(key, letter)| (key.clone(), col_to_index(letter) - 1))
                    .collect();
                let id_idx = col_to_index(id_col) - 1;
                let max_row = range.height().min(target.first_row - 1 + capacity);
                for r in (target.first_row - 1)..max_row {
                    let Some(row) = range.rows().nth(r) else {
                        break;
                    };
                    let get = |idx: usize| -> &Data { row.get(idx).unwrap_or(&Data::Empty) };
                    let id_text = cell_text(get(id_idx)).trim().to_string();
                    if id_text.is_empty() {
                        continue;
                    }
                    let mut payload = Map::new();
                    let mut row_errors: Vec<String> = Vec::new();
                    for (key, idx) in &col_idx {
                        if key == "id" || key.starts_with("__") {
                            continue;
                        }
                        let Some(field) = def.fields.iter().find(|f| &f.key == key) else {
                            continue;
                        };
                        let data = get(*idx);
                        let bool_field = target.bool_fields.contains(key);
                        let value = if bool_field {
                            cell_to_json("boolean", data, field).map(|v| {
                                if v.is_null() {
                                    Value::Null
                                } else {
                                    v
                                }
                            })
                        } else {
                            cell_to_json(&field.typ, data, field)
                        };
                        match value {
                            Ok(v) => {
                                payload.insert(key.clone(), v);
                            }
                            Err(e) => row_errors.push(format!("{}: {}", field.label, e)),
                        }
                    }
                    if !row_errors.is_empty() {
                        errors.push(json!({"entity": entity, "sheet": target.sheet, "row": r + 1, "id": id_text, "message": row_errors.join("; ")}));
                        continue;
                    }
                    if let Some(f) = &target.filter {
                        let fv = payload
                            .get(&f.field)
                            .and_then(Value::as_str)
                            .unwrap_or("")
                            .to_lowercase();
                        let rec_kind = fv.contains(&f.contains.to_lowercase());
                        // Se o filtro não casa com nenhuma das abas irmãs, o registro é ignorado (ex.: tipo desconhecido).
                        if !rec_kind {
                            continue;
                        }
                    }
                    if !seen.insert((entity.clone(), id_text.clone())) {
                        errors.push(json!({"entity": entity, "sheet": target.sheet, "row": r + 1, "id": id_text, "message": "ID duplicado na planilha para esta entidade"}));
                        continue;
                    }
                    rows_out.push(ParsedRow {
                        entity: entity.clone(),
                        sheet: target.sheet.clone(),
                        row_number: r + 1,
                        id: id_text,
                        payload,
                    });
                }
            }
        }
        // Detecta IDs presentes em abas de filtro irmãs que não casam com o filtro (finance_titles sem tipo Receber/Pagar).
        for (entity, emap) in &mapping.entities {
            if emap.targets.len() < 2 || !emap.targets.iter().all(|t| t.filter.is_some()) {
                continue;
            }
            warnings.push(format!("Entidade '{}' usa filtro por tipo; linhas fora dos valores esperados não são importadas.", entity));
        }
        Ok((rows_out, errors, warnings))
    })();
    let _ = std::fs::remove_file(&tmp);
    result
}

/// Pré-visualização: valida em transação com rollback (não altera o banco).
pub fn preview_import(conn: &mut Connection, meta: &Meta, bytes: &[u8]) -> AppResult<Value> {
    let (rows, parse_errors, warnings) = parse_workbook(bytes, meta)?;
    let today = entities::ref_date_from_param(None)?;
    let tx = conn.transaction().map_err(AppError::from)?;
    let mut entity_reports: Vec<Value> = Vec::new();
    let mut errors: Vec<Value> = parse_errors.clone();
    let mut by_entity: BTreeMap<String, Vec<&ParsedRow>> = BTreeMap::new();
    for r in &rows {
        by_entity.entry(r.entity.clone()).or_default().push(r);
    }
    let (mut total_create, mut total_update, mut total_unchanged) = (0usize, 0usize, 0usize);
    for (entity, list) in &by_entity {
        let Some(def) = meta.def(entity) else {
            continue;
        };
        let table = def
            .table()
            .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
        let mut creates = 0usize;
        let mut updates = 0usize;
        let mut unchanged = 0usize;
        let mut changes: Vec<Value> = Vec::new();
        let mut ent_errors: Vec<Value> = Vec::new();
        for pr in list {
            let existing_raw = entities::fetch_raw(&tx, table, &pr.id)?;
            let mut obj = pr.payload.clone();
            obj.insert("id".into(), json!(pr.id));
            if existing_raw.is_none() {
                match entities::create_entity(
                    &tx,
                    meta,
                    entity,
                    &Value::Object(obj),
                    "import-preview",
                ) {
                    Ok(_) => {
                        creates += 1;
                        if changes.len() < 200 {
                            changes.push(json!({"id": pr.id, "action": "create"}));
                        }
                    }
                    Err(e) => {
                        let err = json!({"entity": entity, "sheet": pr.sheet, "row": pr.row_number, "id": pr.id, "message": e.message, "details": e.details});
                        ent_errors.push(err.clone());
                        errors.push(err);
                    }
                }
            } else if let Some(raw) = existing_raw {
                // diff apenas nos campos mapeados (payload)
                let mut changed_fields: Vec<String> = Vec::new();
                for (k, incoming) in &pr.payload {
                    let Some(f) = def.fields.iter().find(|f| &f.key == k) else {
                        continue;
                    };
                    let cur_api = api_value_for_field(f, raw.get(k));
                    let incoming_norm = match entities::coerce_value(f, incoming) {
                        Ok(coerced) => entities::db_to_api(f, coerced),
                        Err(msg) => {
                            let err = json!({"entity": entity, "sheet": pr.sheet, "row": pr.row_number, "id": pr.id, "message": format!("{}: {msg}", f.label)});
                            ent_errors.push(err.clone());
                            errors.push(err);
                            continue;
                        }
                    };
                    if incoming_norm != cur_api {
                        changed_fields.push(k.clone());
                    }
                }
                if changed_fields.is_empty() {
                    unchanged += 1;
                    continue;
                }
                match entities::update_entity(
                    &tx,
                    meta,
                    entity,
                    &pr.id,
                    &Value::Object(obj),
                    "import-preview",
                    today,
                ) {
                    Ok(_) => {
                        updates += 1;
                        if changes.len() < 200 {
                            changes.push(
                                json!({"id": pr.id, "action": "update", "fields": changed_fields}),
                            );
                        }
                    }
                    Err(e) => {
                        let err = json!({"entity": entity, "sheet": pr.sheet, "row": pr.row_number, "id": pr.id, "message": e.message, "details": e.details});
                        ent_errors.push(err.clone());
                        errors.push(err);
                    }
                }
            }
        }
        total_create += creates;
        total_update += updates;
        total_unchanged += unchanged;
        entity_reports.push(json!({
            "entity": entity,
            "label": def.label,
            "creates": creates, "updates": updates, "unchanged": unchanged,
            "errors": ent_errors, "changes": changes,
        }));
    }
    // rollback sempre (preview não altera o banco)
    let _ = tx.rollback();
    Ok(json!({
        "ok": errors.is_empty(),
        "generated_at": now_rfc3339(),
        "product_id": PRODUCT_ID,
        "totals": {"creates": total_create, "updates": total_update, "unchanged": total_unchanged, "errors": errors.len()},
        "entities": entity_reports,
        "errors": errors,
        "warnings": warnings,
        "requires_confirmation": true,
        "note": "Pré-visualização: nada foi gravado. Confirme para criar backup automático e aplicar as alterações.",
    }))
}

/// Aplica a importação após confirmação: cria backup, valida novamente e grava em transação.
pub fn apply_import(
    conn: &mut Connection,
    meta: &Meta,
    data_dir: &Path,
    bytes: &[u8],
    confirm: bool,
) -> AppResult<Value> {
    if !confirm {
        return Err(AppError::validation(
            "Confirmação explícita obrigatória para aplicar a importação (confirm=true).",
        ));
    }
    let preview = preview_import(conn, meta, bytes)?;
    if !preview["ok"].as_bool().unwrap_or(false) {
        return Err(AppError::validation(
            "A planilha contém erros/Conflitos; corrija antes de aplicar. Nada foi alterado.",
        )
        .with_details(preview));
    }
    // Backup automático antes de qualquer alteração.
    let backup_info = backup::create_backup(conn, data_dir, Some("pre-import-planilha"))?;
    let backup_id = backup_info.get("id").cloned().unwrap_or(Value::Null);
    let (rows, parse_errors, warnings) = parse_workbook(bytes, meta)?;
    if !parse_errors.is_empty() {
        return Err(
            AppError::validation("Erros de leitura na planilha; nada foi alterado.")
                .with_details(json!({"errors": parse_errors})),
        );
    }
    let today = entities::ref_date_from_param(None)?;
    let tx = conn.transaction().map_err(AppError::from)?;
    let mut by_entity: BTreeMap<String, Vec<&ParsedRow>> = BTreeMap::new();
    for r in &rows {
        by_entity.entry(r.entity.clone()).or_default().push(r);
    }
    let mut report_entities: Vec<Value> = Vec::new();
    let (mut total_create, mut total_update, mut total_unchanged) = (0usize, 0usize, 0usize);
    for (entity, list) in &by_entity {
        let Some(def) = meta.def(entity) else {
            continue;
        };
        let table = def
            .table()
            .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
        let (mut creates, mut updates, mut unchanged) = (0usize, 0usize, 0usize);
        for pr in list {
            let existing_raw = entities::fetch_raw(&tx, table, &pr.id)?;
            let mut obj = pr.payload.clone();
            obj.insert("id".into(), json!(pr.id));
            if existing_raw.is_none() {
                entities::create_entity(&tx, meta, entity, &Value::Object(obj), "import-planilha")
                    .map_err(|e| {
                        AppError::validation(format!(
                            "Falha ao criar {} '{}': {}",
                            def.label, pr.id, e.message
                        ))
                    })?;
                creates += 1;
            } else if let Some(raw) = existing_raw {
                let mut changed = false;
                for (k, incoming) in &pr.payload {
                    if let Some(f) = def.fields.iter().find(|f| &f.key == k) {
                        let cur = api_value_for_field(f, raw.get(k));
                        if let Ok(c) = entities::coerce_value(f, incoming) {
                            if entities::db_to_api(f, c) != cur {
                                changed = true;
                            }
                        }
                    }
                }
                if changed {
                    entities::update_entity(
                        &tx,
                        meta,
                        entity,
                        &pr.id,
                        &Value::Object(obj),
                        "import-planilha",
                        today,
                    )
                    .map_err(|e| {
                        AppError::validation(format!(
                            "Falha ao atualizar {} '{}': {}",
                            def.label, pr.id, e.message
                        ))
                    })?;
                    updates += 1;
                } else {
                    unchanged += 1;
                }
            }
        }
        total_create += creates;
        total_update += updates;
        total_unchanged += unchanged;
        report_entities.push(json!({"entity": entity, "label": def.label, "creates": creates, "updates": updates, "unchanged": unchanged}));
    }
    tx.commit().map_err(AppError::from)?;
    Ok(json!({
        "ok": true,
        "applied": true,
        "generated_at": now_rfc3339(),
        "product_id": PRODUCT_ID,
        "backup": backup_info,
        "backup_id": backup_id,
        "totals": {"creates": total_create, "updates": total_update, "unchanged": total_unchanged, "errors": 0},
        "entities": report_entities,
        "warnings": warnings,
        "note": "Importação aplicada em transação após backup automático. Altere somente registros das abas suportadas; a planilha é uma cópia no momento da exportação.",
    }))
}

/// Informações resumidas da exportação (para a UI).
pub fn export_capabilities(meta: &Meta) -> Value {
    let mapping = load_mapping().ok();
    let (entities_total, mapped_entities, mapped_sheets) = match (&meta.defs, &mapping) {
        (defs, Some(m)) => (defs.len(), m.entities.len(), m.sheets.len()),
        (_defs, None) => (0, 0, 0),
    };
    let mut sheets: Vec<String> = mapping
        .as_ref()
        .map(|m| m.library_sheets.clone())
        .unwrap_or_default();
    sheets.sort();
    json!({
        "available": true,
        "template_sheets": TEMPLATE_SHEETS,
        "mapped_entities": mapped_entities,
        "entities_in_app": entities_total,
        "mapped_sheets": mapped_sheets,
        "library_sheets": sheets,
        "formats": ["xlsx", "ods", "pdf"],
        "data_modes": ["with_data", "empty"],
        "ods_requires": "Nativo offline (template ODS embutido; sem LibreOffice)",
        "pdf_native": true,
        "ods_native": true,
        "independent": true,
        "requires_second_activation": false,
        "note": "A planilha completa é componente incluído gratuitamente na licença comercial do Korvetlia Suite (pagamento único, licença vitalícia, atualizações gratuitas do mesmo produto).",
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn excel_date_serial_roundtrip() {
        assert_eq!(excel_serial("2026-01-01"), Some(46023.0));
        assert_eq!(
            date_from_excel_serial(46023.0).as_deref(),
            Some("2026-01-01")
        );
    }

    #[test]
    fn xml_cell_update_preserves_style_and_others() {
        let xml = r#"<worksheet><sheetData><row r="5"><c r="A5" s="96" t="n"></c><c r="B5" s="98"><f>1+1</f><v>2</v></c></row></sheetData></worksheet>"#;
        let out = set_cell_in_xml(xml, "A5", &CellVal::Text("Olá <mundo> & cia".into())).unwrap();
        assert!(out.contains(r#"<c r="A5" s="96" t="inlineStr"><is><t xml:space="preserve">Olá &lt;mundo&gt; &amp; cia</t></is></c>"#));
        assert!(out.contains(r#"<c r="B5" s="98"><f>1+1</f><v>2</v></c>"#));
        let out2 = set_cell_in_xml(xml, "A5", &CellVal::Number(12.5)).unwrap();
        assert!(out2.contains(r#"<c r="A5" s="96"><v>12.5</v></c>"#));
    }
}
