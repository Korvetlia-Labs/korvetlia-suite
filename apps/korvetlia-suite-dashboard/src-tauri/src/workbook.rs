//! Exportação e importação da planilha completa Korvetlia Suite (XLSX/ODS).
//!
//! - O template completo (`shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx`) é derivado
//!   do workbook oficial (121 abas) + módulos de Biblioteca/Operações do Dashboard.
//! - A exportação XLSX injeta os dados do SQLite apenas nas células de entrada mapeadas,
//!   preservando fórmulas, gráficos, validações, estilos e formatação condicional.
//! - A exportação ODS usa conversão nativa pelo LibreOffice (`soffice --convert-to ods`) a partir
//!   do XLSX preenchido; não é renomeação de extensão. Requer LibreOffice instalado para ODS.
//! - A importação lê XLSX/ODS com `calamine`, valida em transação com rollback (pré-visualização),
//!   exige confirmação, cria backup automático e aplica em transação (relatório por entidade).

use crate::backup;
use crate::db::{now_rfc3339, PRODUCT_ID};
use crate::entities;
use crate::error::{AppError, AppResult};
use crate::meta::{EntityDef, Meta};
use calamine::{Data, Reader};
use chrono::{Duration, NaiveDate};
use rusqlite::Connection;
use serde::Deserialize;
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::{Cursor, Read, Write};
use std::path::{Path, PathBuf};
use zip::write::SimpleFileOptions;
use zip::{CompressionMethod, ZipArchive, ZipWriter};

pub const TEMPLATE_XLSX: &[u8] = include_bytes!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx"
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
            let name = f.name().to_string();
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

fn find_soffice() -> Option<PathBuf> {
    if let Ok(p) = std::env::var("KORVETLIA_SOFFICE") {
        let pb = PathBuf::from(p.trim());
        if pb.is_file() {
            return Some(pb);
        }
    }
    for name in ["soffice", "libreoffice"] {
        if let Ok(path_var) = std::env::var("PATH") {
            for dir in std::env::split_paths(&path_var) {
                let cand = dir.join(name);
                if cand.is_file() {
                    return Some(cand);
                }
            }
        }
    }
    None
}

/// Exporta em ODS nativo usando o LibreOffice headless para converter o XLSX preenchido.
pub fn export_ods(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    let xlsx = export_xlsx(conn, meta, mode)?;
    let soffice = find_soffice().ok_or_else(|| {
        AppError::new(
            503,
            "LibreOffice (soffice) não encontrado nesta máquina. A exportação ODS usa conversão nativa pelo LibreOffice; instale-o ou habilite KORVETLIA_SOFFICE, ou exporte em XLSX.",
        )
    })?;
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp_dir =
        std::env::temp_dir().join(format!("kv-export-ods-{}-{nanos}", std::process::id()));
    std::fs::create_dir_all(&tmp_dir)
        .map_err(|e| AppError::internal(format!("falha ao criar pasta temporária: {e}")))?;
    let xlsx_path = tmp_dir.join("KORVETLIA-SUITE.xlsx");
    std::fs::write(&xlsx_path, &xlsx)
        .map_err(|e| AppError::internal(format!("falha ao gravar XLSX temporário: {e}")))?;
    let output = std::process::Command::new(&soffice)
        .args(["--headless", "--convert-to", "ods", "--outdir"])
        .arg(&tmp_dir)
        .arg(&xlsx_path)
        .output();
    let result = (|| -> AppResult<Vec<u8>> {
        let output = output
            .map_err(|e| AppError::internal(format!("falha ao executar LibreOffice: {e}")))?;
        let ods_path = tmp_dir.join("KORVETLIA-SUITE.ods");
        if !ods_path.is_file() {
            return Err(AppError::internal(format!(
                "LibreOffice não gerou o ODS (código {:?}): {}",
                output.status.code(),
                String::from_utf8_lossy(&output.stderr)
                    .chars()
                    .take(300)
                    .collect::<String>()
            )));
        }
        let bytes = std::fs::read(&ods_path)
            .map_err(|e| AppError::internal(format!("falha ao ler ODS gerado: {e}")))?;
        // Valida assinatura ZIP e mimetype ODF (arquivo ODS nativo, não renomeado).
        let mut zip = ZipArchive::new(Cursor::new(&bytes))
            .map_err(|_| AppError::internal("ODS gerado não é um ZIP/ODF válido"))?;
        let mut mime = String::new();
        zip.by_name("mimetype")
            .map_err(|_| AppError::internal("ODS gerado sem entrada mimetype"))?
            .read_to_string(&mut mime)
            .map_err(|e| AppError::internal(e.to_string()))?;
        if mime.trim() != "application/vnd.oasis.opendocument.spreadsheet" {
            return Err(AppError::internal("mimetype do ODS gerado é inválido"));
        }
        Ok(bytes)
    })();
    let _ = std::fs::remove_dir_all(&tmp_dir);
    result
}

/// Exporta a planilha completa como PDF via conversão nativa do LibreOffice.
pub fn export_pdf(conn: &Connection, meta: &Meta, mode: DataMode) -> AppResult<Vec<u8>> {
    let xlsx = export_xlsx(conn, meta, mode)?;
    let soffice = find_soffice().ok_or_else(|| AppError::new(503, "LibreOffice (soffice) não encontrado nesta máquina. A exportação PDF do workbook completo usa conversão nativa pelo LibreOffice; instale-o ou habilite KORVETLIA_SOFFICE, ou exporte em XLSX."))?;
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp_dir =
        std::env::temp_dir().join(format!("kv-export-pdf-{}-{nanos}", std::process::id()));
    std::fs::create_dir_all(&tmp_dir)
        .map_err(|e| AppError::internal(format!("falha ao criar pasta temporária: {e}")))?;
    let xlsx_path = tmp_dir.join("KORVETLIA-SUITE.xlsx");
    std::fs::write(&xlsx_path, &xlsx)
        .map_err(|e| AppError::internal(format!("falha ao gravar XLSX temporário: {e}")))?;
    let output = std::process::Command::new(&soffice)
        .args(["--headless", "--convert-to", "pdf", "--outdir"])
        .arg(&tmp_dir)
        .arg(&xlsx_path)
        .output();
    let result = (|| -> AppResult<Vec<u8>> {
        let output = output
            .map_err(|e| AppError::internal(format!("falha ao executar LibreOffice: {e}")))?;
        let pdf_path = tmp_dir.join("KORVETLIA-SUITE.pdf");
        if !pdf_path.is_file() {
            return Err(AppError::internal(format!(
                "LibreOffice não gerou o PDF (código {:?}): {}",
                output.status.code(),
                String::from_utf8_lossy(&output.stderr)
                    .chars()
                    .take(300)
                    .collect::<String>()
            )));
        }
        let bytes = std::fs::read(&pdf_path)
            .map_err(|e| AppError::internal(format!("falha ao ler PDF gerado: {e}")))?;
        if !bytes.starts_with(b"%PDF-") {
            return Err(AppError::internal("arquivo PDF gerado é inválido"));
        }
        Ok(bytes)
    })();
    let _ = std::fs::remove_dir_all(&tmp_dir);
    result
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
        "ods_requires": "LibreOffice (soffice) instalado localmente para conversão nativa ODS",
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
