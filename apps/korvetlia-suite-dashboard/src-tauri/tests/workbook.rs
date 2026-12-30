//! Testes da exportação completa (XLSX/ODS) e importação controlada da planilha.

use calamine::{open_workbook_auto, DataType, Reader};
use korvetlia_dashboard::db::open_in_memory;
use korvetlia_dashboard::demo;
use korvetlia_dashboard::meta::Meta;
use korvetlia_dashboard::workbook::{
    apply_import, export_ods, export_ods_native, export_pdf_native, export_xlsx, preview_import,
    DataMode, TEMPLATE_SHEETS,
};
use rusqlite::Connection;
use std::collections::BTreeMap;
use std::io::{Cursor, Read, Write};

fn demo_conn() -> Connection {
    let mut conn = open_in_memory().unwrap();
    demo::seed_demo(&mut conn).unwrap();
    conn
}

fn zip_entries(bytes: &[u8]) -> BTreeMap<String, Vec<u8>> {
    let mut zip = zip::ZipArchive::new(Cursor::new(bytes)).unwrap();
    let mut out = BTreeMap::new();
    for i in 0..zip.len() {
        let mut f = zip.by_index(i).unwrap();
        let name = f.name().unwrap().to_string();
        let mut buf = Vec::new();
        f.read_to_end(&mut buf).unwrap();
        out.insert(name, buf);
    }
    out
}

fn write_zip(entries: &BTreeMap<String, Vec<u8>>) -> Vec<u8> {
    let mut cursor = Cursor::new(Vec::<u8>::new());
    {
        let mut w = zip::ZipWriter::new(&mut cursor);
        let opts = zip::write::SimpleFileOptions::default()
            .compression_method(zip::CompressionMethod::Deflated);
        for (name, data) in entries {
            w.start_file(name.as_str(), opts).unwrap();
            w.write_all(data).unwrap();
        }
        w.finish().unwrap();
    }
    cursor.into_inner()
}

#[test]
fn empty_xlsx_has_full_structure_and_no_business_data() {
    let conn = demo_conn();
    let meta = Meta::load();
    let bytes = export_xlsx(&conn, &meta, DataMode::Empty).unwrap();
    assert!(bytes.starts_with(b"PK"));
    let entries = zip_entries(&bytes);
    let wb_xml = String::from_utf8_lossy(&entries["xl/workbook.xml"]).to_string();
    // 121 abas oficiais + 18 abas de biblioteca/operações (139)
    assert_eq!(wb_xml.matches("<sheet ").count(), TEMPLATE_SHEETS);
    for sheet in [
        "BIBLIOTECA",
        "CFG_DASHBOARD",
        "EST_SALDOS_DASHBOARD",
        "COM_COTACOES",
        "PRO_ORDENS",
        "FIS_OBRIGACOES",
        "PES_HORAS",
        "FIN_MOV_CAIXA",
        "FIN_TRANSFERENCIAS",
        "FIN_ORCAMENTO",
        "TPL_MODELOS",
        "TPL_INSTANCIAS",
        "KIT_BIBLIOTECA",
        "KIT_COMPONENTES",
        "KIT_EXECUCOES",
        "OPS_FORMULARIOS",
        "OPS_CHECKLISTS",
        "OPS_POPS",
        "OPS_BRIEFINGS",
        "OPS_ROTEIROS",
        "OPS_JORNADAS",
        "OPS_PLANOS_ACAO",
        "OPS_MANUAIS",
        "CRM_CLIENTES",
        "VEN_PEDIDOS",
        "FIN_RECEBER_AVULSO",
        "DASH_EXECUTIVO",
        "C01_MARKUP",
    ] {
        assert!(
            wb_xml.contains(&format!("name=\"{sheet}\"")),
            "aba ausente: {sheet}"
        );
    }
    // nenhum dado de negócio da demonstração no modo vazio
    for (name, data) in &entries {
        if name.ends_with(".xml") {
            let text = String::from_utf8_lossy(data);
            assert!(
                !text.contains("Papelaria Central Ltda"),
                "dado de cliente vazou no modo vazio em {name}"
            );
        }
    }
    // recursos preservados: gráficos e fórmulas
    assert!(
        entries.keys().any(|k| k.starts_with("xl/charts/chart")),
        "gráficos ausentes no template"
    );
    let sheets_xml: Vec<String> = entries
        .iter()
        .filter(|(k, _)| k.starts_with("xl/worksheets/sheet"))
        .map(|(_, v)| String::from_utf8_lossy(v).to_string())
        .collect();
    assert!(
        sheets_xml.iter().any(|x| x.contains("<f>")),
        "fórmulas ausentes"
    );
    // painel LICENCA atualizado: planilha não pede segunda ativação (o template usa entidades numéricas XML)
    let all_xml_raw: String = entries
        .iter()
        .filter(|(k, _)| k.ends_with(".xml"))
        .map(|(_, v)| String::from_utf8_lossy(v).to_string())
        .collect();
    let all_xml = decode_xml_entities(&all_xml_raw);
    assert!(
        all_xml.contains("Painel informativo de licença do Korvetlia Suite"),
        "painel LICENCA atualizado"
    );
    assert!(all_xml.contains("NÃO exige segunda ativação UOL"));
    assert!(
        all_xml.contains("ATIVAR LICENÇA"),
        "instrução do fluxo de ativação por serial no Dashboard"
    );
    assert!(
        !all_xml.contains("perpétua por padrão"),
        "redação antiga removida do template exportado"
    );
    assert!(
        !all_xml.contains(".uolreq"),
        "fluxo antigo de importação de arquivo não deve orientar o cliente"
    );
    assert!(
        !all_xml.contains(".uollic"),
        "fluxo antigo de importação de arquivo não deve orientar o cliente"
    );
}

/// Decodifica referências numéricas XML (&#231; / &#xE7;) para validar o texto exibido na planilha.
fn decode_xml_entities(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while let Some(i) = rest.find("&#") {
        out.push_str(&rest[..i]);
        let after = &rest[i + 2..];
        let Some(end) = after.find(';') else {
            out.push_str("&#");
            rest = after;
            continue;
        };
        let code = &after[..end];
        let ch = if let Some(hex) = code.strip_prefix('x').or_else(|| code.strip_prefix('X')) {
            u32::from_str_radix(hex, 16).ok().and_then(char::from_u32)
        } else {
            code.parse::<u32>().ok().and_then(char::from_u32)
        };
        match ch {
            Some(c) => out.push(c),
            None => {
                out.push_str("&#");
                out.push_str(code);
                out.push(';');
            }
        }
        rest = &after[end + 1..];
    }
    out.push_str(rest);
    out
}

#[test]
fn with_data_xlsx_injects_records_from_all_supported_modules() {
    let conn = demo_conn();
    let meta = Meta::load();
    let bytes = export_xlsx(&conn, &meta, DataMode::WithData).unwrap();
    let tmp = tempfile::Builder::new().suffix(".xlsx").tempfile().unwrap();
    std::fs::write(tmp.path(), &bytes).unwrap();
    let mut wb = open_workbook_auto(tmp.path()).unwrap();
    let range = wb.worksheet_range("CRM_CLIENTES").unwrap();
    let rows: Vec<Vec<String>> = range
        .rows()
        .skip(4)
        .map(|r| r.iter().map(|c| format!("{c}")).collect())
        .collect();
    let cli: Vec<&Vec<String>> = rows
        .iter()
        .filter(|r| r.first().map(|s| s.starts_with("CLI-")).unwrap_or(false))
        .collect();
    assert_eq!(cli.len(), 4, "4 clientes da demonstração");
    assert!(cli
        .iter()
        .any(|r| r[0] == "CLI-001" && r[2] == "Papelaria Central Ltda"));
    // pedidos e itens com relacionamento por ID estável
    let ped = wb.worksheet_range("VEN_PEDIDOS").unwrap();
    let ped_ids: Vec<String> = ped
        .rows()
        .skip(4)
        .filter_map(|r| r.first().map(|c| format!("{c}")))
        .filter(|s| s.starts_with("PED-"))
        .collect();
    assert_eq!(ped_ids.len(), 5);
    let itens = wb.worksheet_range("VEN_ITENS").unwrap();
    let item_rows: Vec<Vec<String>> = itens
        .rows()
        .skip(4)
        .filter(|r| format!("{}", r[0]).starts_with("IT-"))
        .map(|r| r.iter().map(|c| format!("{c}")).collect())
        .collect();
    assert_eq!(item_rows.len(), 8);
    assert!(
        item_rows
            .iter()
            .any(|r| r[1] == "PED-0001" && r[3] == "PRD-001"),
        "itens: {item_rows:?}"
    );
    // biblioteca/operações exportadas
    let tpl = wb.worksheet_range("TPL_MODELOS").unwrap();
    let models = tpl
        .rows()
        .skip(4)
        .filter(|r| format!("{}", r[0]).starts_with("TPL-"))
        .count();
    assert!(models >= 16, "templates integrados exportados: {models}");
    let kits = wb.worksheet_range("KIT_BIBLIOTECA").unwrap();
    let kit_rows = kits
        .rows()
        .skip(4)
        .filter(|r| format!("{}", r[0]).starts_with("KIT-"))
        .count();
    assert!(kit_rows >= 11, "kits integrados exportados: {kit_rows}");
    let pops = wb.worksheet_range("OPS_POPS").unwrap();
    assert!(
        pops.rows()
            .skip(4)
            .filter(|r| format!("{}", r[0]).starts_with("POP-"))
            .count()
            >= 10
    );
    // formato/data e moeda: pedido PED-0001 tem data real (célula com formato DD/MM/AAAA) e valor numérico
    let ped_row = ped
        .rows()
        .skip(4)
        .find(|r| format!("{}", r[0]) == "PED-0001")
        .unwrap();
    let dt = ped_row[1]
        .as_datetime()
        .expect("data do pedido convertida para data calendário");
    assert!(
        dt.format("%Y-%m-%d").to_string().starts_with("2026-"),
        "data do pedido: {dt}"
    );
    assert!(
        ped_row[1].is_datetime(),
        "célula de data mantém tipo data/estilo DD/MM/AAAA"
    );
}

#[test]
fn ods_export_is_native_odf_when_libreoffice_available() {
    let conn = demo_conn();
    let meta = Meta::load();
    match export_ods(&conn, &meta, DataMode::WithData) {
        Ok(bytes) => {
            assert!(bytes.starts_with(b"PK"));
            let entries = zip_entries(&bytes);
            let mime = String::from_utf8_lossy(&entries["mimetype"]).to_string();
            assert_eq!(
                mime.trim(),
                "application/vnd.oasis.opendocument.spreadsheet"
            );
            assert!(entries["content.xml"].len() > 100_000);
            let content = String::from_utf8_lossy(&entries["content.xml"]);
            assert!(
                content.contains("Papelaria Central Ltda"),
                "dados devem estar no ODS"
            );
            assert!(
                content.contains("BIBLIOTECA"),
                "aba BIBLIOTECA deve estar no ODS"
            );
            // ODS nativo já é lido diretamente por calamine, sem LibreOffice.
            let mut wb_native =
                calamine::open_workbook_auto_from_rs(Cursor::new(bytes.clone())).unwrap();
            let r_native = wb_native.worksheet_range("CRM_CLIENTES").unwrap();
            assert!(r_native
                .rows()
                .skip(4)
                .any(|r| format!("{}", r[2]) == "Papelaria Central Ltda"));
            // Quando LibreOffice está instalado, valida também reabertura/conversão de volta.
            let dir = tempfile::tempdir().unwrap();
            let ods_path = dir.path().join("KORVETLIA-SUITE.ods");
            std::fs::write(&ods_path, &bytes).unwrap();
            match std::process::Command::new("soffice")
                .args(["--headless", "--convert-to", "xlsx", "--outdir"])
                .arg(dir.path())
                .arg(&ods_path)
                .output()
            {
                Ok(out) => {
                    assert!(
                        out.status.success(),
                        "LibreOffice deveria reabrir o ODS: {}",
                        String::from_utf8_lossy(&out.stderr)
                    );
                    let re = dir.path().join("KORVETLIA-SUITE.xlsx");
                    assert!(re.is_file());
                    let mut wb2 = open_workbook_auto(&re).unwrap();
                    let r2 = wb2.worksheet_range("CRM_CLIENTES").unwrap();
                    assert!(r2
                        .rows()
                        .skip(4)
                        .any(|r| format!("{}", r[2]) == "Papelaria Central Ltda"));
                }
                Err(e) => {
                    eprintln!(
                        "AVISO: LibreOffice ausente ({e}); validação de reabertura pelo Calc ignorada (ODS nativo já validado por calamine)."
                    );
                }
            }
        }
        Err(e) if e.status == 503 => {
            eprintln!("AVISO: LibreOffice ausente; teste de exportação ODS nativa não executado neste ambiente.");
        }
        Err(e) => panic!("exportação ODS falhou: {} {:?}", e.message, e.details),
    }
}

#[test]
fn native_ods_and_pdf_export_are_self_contained_for_mobile() {
    let conn = demo_conn();
    let meta = Meta::load();
    // ODS nativo: sem chamar soffice, preserva as 139 abas, fórmulas/gráficos e injeta dados.
    let ods = export_ods_native(&conn, &meta, DataMode::WithData).unwrap();
    assert!(ods.starts_with(b"PK"));
    let entries = zip_entries(&ods);
    assert_eq!(
        String::from_utf8_lossy(&entries["mimetype"]).trim(),
        "application/vnd.oasis.opendocument.spreadsheet"
    );
    assert!(
        entries
            .keys()
            .any(|k| k.starts_with("Object ") && k.ends_with("content.xml")),
        "gráficos/objetos preservados no ODS"
    );
    let content = String::from_utf8_lossy(&entries["content.xml"]);
    assert_eq!(
        content.matches("<table:table table:name=").count(),
        TEMPLATE_SHEETS
    );
    assert!(content.contains("CRM_CLIENTES"));
    assert!(content.contains("Papelaria Central Ltda"));
    assert!(content.contains("BIBLIOTECA"));
    assert!(content.contains("table:formula="));
    assert!(
        content.contains("<draw:frame") || content.contains("<draw:object"),
        "gráficos/objetos no content.xml"
    );
    // O próprio calamine lê o ODS nativo sem LibreOffice.
    let mut wb = calamine::open_workbook_auto_from_rs(Cursor::new(ods.clone())).unwrap();
    let range = wb.worksheet_range("CRM_CLIENTES").unwrap();
    assert!(range
        .rows()
        .skip(4)
        .any(|r| r.get(2).map(|c| format!("{c}")).as_deref() == Some("Papelaria Central Ltda")));
    let empty = export_ods_native(&conn, &meta, DataMode::Empty).unwrap();
    let empty_entries = zip_entries(&empty);
    let empty_content = String::from_utf8_lossy(&empty_entries["content.xml"]);
    assert!(!empty_content.contains("Papelaria Central Ltda"));

    // PDF nativo: 139 abas, dados preenchidos, sem soffice.
    let pdf = export_pdf_native(&conn, &meta, DataMode::WithData).unwrap();
    assert!(pdf.starts_with(b"%PDF-"), "PDF deve ter cabeçalho válido");
    let pdf_text = String::from_utf8_lossy(&pdf);
    assert!(pdf_text.contains("KORVETLIA SUITE"));
    assert!(pdf_text.contains("CRM_CLIENTES"));
    assert!(pdf_text.contains("Papelaria Central Ltda"));
    assert!(pdf_text.contains("BIBLIOTECA"));
    assert!(pdf_text.len() > 20_000);
}

#[test]
fn import_roundtrip_preview_apply_backup_and_versions() {
    let mut conn = demo_conn();
    let meta = Meta::load();
    // 1) planilha exportada sem alterações: pré-visualização não pode acusar mudanças/erros (integridade do roundtrip)
    let original = export_xlsx(&conn, &meta, DataMode::WithData).unwrap();
    let base = preview_import(&mut conn, &meta, &original).unwrap();
    assert_eq!(
        base["ok"], true,
        "roundtrip base deveria ser válido: {}",
        base["errors"]
    );
    assert_eq!(
        base["totals"]["errors"], 0,
        "erros no roundtrip: {}",
        base["errors"]
    );
    assert_eq!(base["totals"]["creates"], 0);
    assert_eq!(
        base["totals"]["updates"], 0,
        "roundtrip não deveria alterar registros: {}",
        base["entities"]
    );

    // 2) altera o nome do cliente CLI-001 na planilha exportada (célula C5 da aba CRM_CLIENTES)
    let mut entries = zip_entries(&original);
    let sheet_key = entries
        .iter()
        .find(|(k, v)| {
            k.starts_with("xl/worksheets/sheet")
                && String::from_utf8_lossy(v).contains("Papelaria Central Ltda")
        })
        .map(|(k, _)| k.clone())
        .expect("aba CRM_CLIENTES no XLSX");
    let xml = String::from_utf8(entries[&sheet_key].clone()).unwrap();
    let n = xml.matches("Papelaria Central Ltda").count();
    assert_eq!(n, 1, "nome do cliente deve aparecer uma vez na aba");
    let xml2 = xml.replace(">Papelaria Central Ltda<", ">Papelaria Central Alterada<");
    entries.insert(sheet_key, xml2.into_bytes());
    let modified = write_zip(&entries);

    let preview = preview_import(&mut conn, &meta, &modified).unwrap();
    assert_eq!(preview["ok"], true, "{}", preview["errors"]);
    assert_eq!(preview["totals"]["updates"], 1, "{}", preview["entities"]);
    let cli_rep = preview["entities"]
        .as_array()
        .unwrap()
        .iter()
        .find(|e| e["entity"] == "clients")
        .expect("relatório de clients");
    assert_eq!(cli_rep["updates"], 1);
    // banco permanece inalterado após preview
    let nome_antes: String = conn
        .query_row("SELECT nome FROM clients WHERE id='CLI-001'", [], |r| {
            r.get(0)
        })
        .unwrap();
    assert_eq!(nome_antes, "Papelaria Central Ltda");

    // 3) aplicação sem confirmação é recusada
    let data_dir = tempfile::tempdir().unwrap();
    let err = apply_import(&mut conn, &meta, data_dir.path(), &modified, false).unwrap_err();
    assert_eq!(err.status, 422);

    // 4) aplicação confirmada: cria backup, atualiza somente o campo alterado e gera relatório
    let applied = apply_import(&mut conn, &meta, data_dir.path(), &modified, true).unwrap();
    assert_eq!(applied["ok"], true);
    assert_eq!(applied["applied"], true);
    assert_eq!(applied["totals"]["updates"], 1);
    assert!(applied["backup_id"].is_string());
    let backups = korvetlia_dashboard::backup::list_backups(data_dir.path()).unwrap();
    assert!(
        backups["items"].as_array().map(|a| a.len()).unwrap_or(0) >= 1,
        "backup automático criado: {backups}"
    );
    assert!(
        backups["items"]
            .as_array()
            .unwrap()
            .iter()
            .any(|b| b["id"] == applied["backup_id"]),
        "backup_id corresponde ao backup listado"
    );
    let nome_depois: String = conn
        .query_row("SELECT nome FROM clients WHERE id='CLI-001'", [], |r| {
            r.get(0)
        })
        .unwrap();
    assert_eq!(nome_depois, "Papelaria Central Alterada");

    // 5) reimportar a mesma planilha não altera mais nada
    let again = preview_import(&mut conn, &meta, &modified).unwrap();
    assert_eq!(again["totals"]["updates"], 0);
    assert!(again["totals"]["unchanged"].as_u64().unwrap() >= 4);

    // 6) arquivo inválido é recusado com mensagem clara
    let err = preview_import(&mut conn, &meta, b"conteudo que nao e planilha").unwrap_err();
    assert_eq!(err.status, 422);
}

#[test]
fn import_rejects_duplicate_ids_in_sheet() {
    let mut conn = demo_conn();
    let meta = Meta::load();
    let original = export_xlsx(&conn, &meta, DataMode::WithData).unwrap();
    let mut entries = zip_entries(&original);
    let sheet_key = entries
        .iter()
        .find(|(k, v)| {
            k.starts_with("xl/worksheets/sheet")
                && String::from_utf8_lossy(v).contains("Papelaria Central Ltda")
        })
        .map(|(k, _)| k.clone())
        .unwrap();
    let xml = String::from_utf8(entries[&sheet_key].clone()).unwrap();
    // altera o ID do segundo cliente (CLI-002) para CLI-001 → duplicidade na planilha
    let xml2 = xml.replace(">CLI-002<", ">CLI-001<");
    assert_ne!(xml, xml2);
    entries.insert(sheet_key, xml2.into_bytes());
    let bad = write_zip(&entries);
    let preview = preview_import(&mut conn, &meta, &bad).unwrap();
    assert_eq!(preview["ok"], false);
    assert!(preview["errors"]
        .as_array()
        .unwrap()
        .iter()
        .any(|e| e["message"].as_str().unwrap_or("").contains("duplicado")));
    let data_dir = tempfile::tempdir().unwrap();
    let err = apply_import(&mut conn, &meta, data_dir.path(), &bad, true).unwrap_err();
    assert_eq!(err.status, 422);
}
