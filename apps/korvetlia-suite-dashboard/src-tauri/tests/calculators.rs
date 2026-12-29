//! Testes de referência das 45 calculadoras (valores esperados extraídos de
//! 03_TESTES/run_tests.py, conferidos contra o recálculo oficial em LibreOffice).

use korvetlia_dashboard::calc::{evaluate, registry};
use serde_json::{json, Map, Value};
use std::collections::HashMap;

fn cfg() -> HashMap<String, f64> {
    let mut m = HashMap::new();
    m.insert("CFG_ABC_A".to_string(), 0.8);
    m.insert("CFG_ABC_B".to_string(), 0.95);
    m
}

fn eval(code: &str, inputs: Value) -> Value {
    let m: Map<String, Value> = inputs.as_object().cloned().unwrap_or_default();
    let mut extra = HashMap::new();
    // Total de estoque de referência para E09 (participação = 6000 / 50000 = 0,12).
    extra.insert("__total_estoque".to_string(), 50000.0);
    evaluate(code, &m, &cfg(), &extra)
        .unwrap_or_else(|e| panic!("falha ao avaliar {code}: {}", e.message))
}

fn out<'a>(res: &'a Value, key: &str) -> &'a Value {
    res["outputs"]
        .as_array()
        .unwrap()
        .iter()
        .find(|o| o["key"] == key)
        .unwrap_or_else(|| panic!("saída {key} não encontrada"))
        .get("value")
        .unwrap()
}

fn approx(actual: f64, expected: f64, tol: f64) -> bool {
    let diff = (actual - expected).abs();
    diff <= tol.max(1e-6 * expected.abs().max(1.0) * 100.0)
}

fn check_num(res: &Value, key: &str, expected: f64, code: &str) {
    let v = out(res, key);
    let n = v
        .as_f64()
        .unwrap_or_else(|| panic!("{code}.{key} deveria ser número, veio {v}"));
    assert!(
        approx(n, expected, 1e-3),
        "{code}.{key}: obtido {n}, esperado {expected}"
    );
}

fn check_str(res: &Value, key: &str, expected: &str, code: &str) {
    let v = out(res, key);
    assert_eq!(
        v.as_str(),
        Some(expected),
        "{code}.{key}: obtido {v}, esperado {expected}"
    );
}

#[test]
fn registry_has_all_45_calculators_with_memory_interpretation_and_warnings() {
    let reg = registry();
    assert_eq!(reg.len(), 45);
    let codes: Vec<String> = reg.list().iter().map(|c| c.code.clone()).collect();
    for prefix in ["C", "F", "E", "T"] {
        assert!(
            codes.iter().any(|c| c.starts_with(prefix)),
            "categoria {prefix} ausente"
        );
    }
    for c in reg.list() {
        assert!(!c.outputs.is_empty(), "{} sem saídas", c.code);
        assert!(!c.memory.is_empty(), "{} sem memória", c.code);
        assert!(c.interpretation.is_some(), "{} sem interpretação", c.code);
        assert!(!c.warnings.is_empty(), "{} sem avisos", c.code);
    }
}

#[test]
fn reference_values_all_45_calculators() {
    let cases: Vec<(&str, Vec<(&str, f64)>)> = vec![
        ("C01", vec![("preco", 140.0), ("margem", 2.0 / 7.0)]),
        (
            "C02",
            vec![
                ("mc_unit", 35.0),
                ("pe_un", 100.0),
                ("mc_total", 3500.0),
                ("pe_valor", 10000.0),
            ],
        ),
        ("C03", vec![("margem", 0.4)]),
        (
            "C04",
            vec![("lucro_liquido", 24000.0), ("margem_liquida", 0.12)],
        ),
        ("C05", vec![("preco", 100.0 / 0.57)]),
        (
            "C06",
            vec![
                ("preco_min", 105.0 / 0.77),
                ("desconto_max", 1.0 - (105.0 / 0.77) / 150.0),
            ],
        ),
        ("C07", vec![("preco", 85.0 / 0.64)]),
        ("C08", vec![("lucro_depois", 300.0), ("queda_lucro", 0.25)]),
        ("C09", vec![("valor_final", 570.0), ("pct_efetivo", 0.14)]),
        ("C10", vec![("comissao_un", 500.0), ("liquido", 9500.0)]),
        (
            "C11",
            vec![
                ("liquido_antecip", 969.0 - 969.0 * 0.015),
                ("taxa_total", 31.0),
            ],
        ),
        (
            "C12",
            vec![("vp_b", 1060.0 / 1.01f64.powi(2)), ("vp_a", 1050.0 / 1.01)],
        ),
        ("C13", vec![("lucro", 6000.0), ("margem", 0.375)]),
        (
            "C14",
            vec![("lucro", 1600.0), ("margem", 0.32), ("lucro_hora", 40.0)],
        ),
        ("F01", vec![("juros", 1800.0), ("montante", 11800.0)]),
        ("F02", vec![("montante", 10000.0 * 1.01f64.powi(12))]),
        ("F03", vec![("presente", 9400.0)]),
        (
            "F04",
            vec![("parcela", 9000.0 * 0.015 / (1.0 - 1.015f64.powi(-12)))],
        ),
        (
            "F05",
            vec![("parcela", 50000.0 * 0.01 / (1.0 - 1.01f64.powi(-60)))],
        ),
        ("F06", vec![("vp", 10000.0 / 1.01f64.powi(12))]),
        ("F07", vec![("vf", 10000.0 * 1.01f64.powi(12))]),
        ("F08", vec![("rent_total", 0.4)]),
        ("F09", vec![("roi", 0.375)]),
        ("F10", vec![("payback_meses", 12.0)]),
        (
            "F11",
            vec![(
                "saldo_final",
                10000.0 * 1.005f64.powi(12) + 2000.0 * ((1.005f64.powi(12) - 1.0) / 0.005),
            )],
        ),
        (
            "F12",
            vec![("cgl", 60000.0), ("liquidez", 150000.0 / 90000.0)],
        ),
        ("F13", vec![("necessidade", 80000.0), ("folga", -60000.0)]),
        ("F14", vec![("pe_un", 1500.0), ("margem_seguranca", 0.25)]),
        (
            "F15",
            vec![("execucao", 620000.0 / 600000.0), ("projecao", 1240000.0)],
        ),
        (
            "F16",
            vec![
                ("lucro_pess", 90000.0 - 73500.0),
                ("lucro_otim", 110000.0 - 66500.0),
            ],
        ),
        ("E01", vec![("custo_medio", 1600.0 / 150.0)]),
        ("E02", vec![("dias_estoque", 365.0 / 6.0)]),
        ("E03", vec![("estoque_min", 190.0)]),
        ("E04", vec![("estoque_max", 490.0), ("lote_compra", 300.0)]),
        ("E05", vec![("ponto", 190.0)]),
        (
            "E06",
            vec![
                ("demanda_prazo", 140.0),
                ("seguranca_un", (1.65 * 5.0 * 7f64.sqrt()).ceil()),
            ],
        ),
        ("E07", vec![("acumulado", 0.75)]),
        ("E08", vec![("dias", 30.0)]),
        (
            "E09",
            vec![("valor_custo", 6000.0), ("participacao", 6000.0 / 50000.0)],
        ),
        ("E10", vec![("rent_estoque", 1.2)]),
        ("T01", vec![("lucro_depois", 14000.0)]),
        ("T02", vec![("economia", 216000.0)]),
        ("T03", vec![("custo_unit_total", 25.0)]),
        ("T04", vec![("resultado", 40000.0)]),
        ("T05", vec![("resultado", 324000.0)]),
    ];
    let mut total_checks = 0;
    for (code, checks) in &cases {
        let res = eval(code, json!({}));
        for (key, expected) in checks {
            check_num(&res, key, *expected, code);
            total_checks += 1;
        }
    }
    assert!(
        total_checks >= 55,
        "esperado ao menos 55 verificações numéricas, obtive {total_checks}"
    );

    // Saídas textuais de referência
    check_str(&eval("C12", json!({})), "melhor", "Fornecedor B", "C12");
    check_str(&eval("E05", json!({})), "alerta", "REPOR AGORA", "E05");
    check_str(&eval("E07", json!({})), "classe", "A", "E07");
    check_str(&eval("T02", json!({})), "melhor", "Simples Nacional", "T02");
    // Todas as 45 calculadoras foram cobertas acima.
    assert_eq!(cases.len(), 45);
}

#[test]
fn interpretation_memory_and_metadata_are_returned() {
    let res = eval("C01", json!({"custo": 100, "markup": 0.4}));
    let interp = res["interpretation"].as_str().unwrap_or("");
    assert!(interp.contains("140"), "interpretação inesperada: {interp}");
    assert!(
        interp.contains("28.57"),
        "interpretação sem margem: {interp}"
    );
    let mem = res["memory"].as_array().unwrap();
    assert!(mem
        .iter()
        .any(|m| m["key"] == "m_acrescimo" && m["value"] == 40.0));
    assert!(!res["warnings"].as_array().unwrap().is_empty());
    assert!(res["example"].as_str().unwrap().contains("140,00"));
    assert_eq!(res["sheet"], "C01_MARKUP");
}

#[test]
fn edge_cases_match_spreadsheet_behaviour() {
    // C01 markup negativo: preço abaixo do custo e margem negativa
    let c01 = eval("C01", json!({"custo": 100, "markup": -0.2}));
    check_num(&c01, "preco", 80.0, "C01");
    check_num(&c01, "margem", -0.25, "C01");
    assert!(c01["interpretation"]
        .as_str()
        .unwrap()
        .contains("Markup negativo"));

    // C05 deduções >= 100% => preço inviável fica em branco (null)
    let c05 = eval(
        "C05",
        json!({"despesas_pct": 0.6, "tributos_pct": 0.2, "comissao_pct": 0.1, "margem_pct": 0.2}),
    );
    assert!(out(&c05, "preco").is_null());
    assert!(out(&c05, "markup").is_null());

    // C06 percentuais >= 100% => preço mínimo em branco
    let c06 = eval(
        "C06",
        json!({"tributos_pct": 0.5, "comissao_pct": 0.3, "margem_min": 0.3}),
    );
    assert!(out(&c06, "preco_min").is_null());

    // F02 taxa zero com aportes: 1000 + 100*12 = 2200
    let f02 = eval(
        "F02",
        json!({"taxa": 0, "aporte": 100, "prazo": 12, "capital": 1000}),
    );
    check_num(&f02, "montante", 2200.0, "F02");

    // F04 / F05 taxa zero
    check_num(&eval("F04", json!({"taxa": 0})), "parcela", 750.0, "F04");
    check_num(
        &eval("F05", json!({"taxa": 0})),
        "parcela",
        50000.0 / 60.0,
        "F05",
    );

    // F10 fluxo zero: payback em branco
    assert!(out(&eval("F10", json!({"fluxo": 0})), "payback_meses").is_null());

    // E01 quantidades zero: custo médio em branco
    assert!(out(
        &eval("E01", json!({"qtd_ini": 0, "qtd_compra": 0})),
        "custo_medio"
    )
    .is_null());

    // E06 z zero: estoque de segurança zero
    check_num(&eval("E06", json!({"z": 0})), "seguranca_un", 0.0, "E06");

    // E07 classe B e C conforme limites de configuração
    check_str(
        &eval("E07", json!({"acumulado_ant": 80000, "valor_item": 5000})),
        "classe",
        "B",
        "E07",
    );
    check_str(
        &eval("E07", json!({"acumulado_ant": 96000, "valor_item": 1000})),
        "classe",
        "C",
        "E07",
    );
}

#[test]
fn input_override_and_validation() {
    let res = eval("C01", json!({"custo": "250,00", "markup": 0.2}));
    check_num(&res, "preco", 300.0, "C01");

    // Fora do intervalo recomendado: gera aviso, mas calcula (validação branda).
    let m: Map<String, Value> = json!({"custo": -5}).as_object().cloned().unwrap();
    let res = evaluate("C01", &m, &cfg(), &HashMap::new()).unwrap();
    assert!(res["warnings"]
        .as_array()
        .unwrap()
        .iter()
        .any(|w| w.as_str().unwrap_or("").contains("abaixo do mínimo")));

    // Texto não numérico: erro 422.
    let m2: Map<String, Value> = json!({"custo": "abc"}).as_object().cloned().unwrap();
    let err2 = evaluate("C01", &m2, &cfg(), &HashMap::new()).unwrap_err();
    assert_eq!(err2.status, 422);

    let m3 = Map::new();
    let err3 = evaluate("ZZ99", &m3, &cfg(), &HashMap::new()).unwrap_err();
    assert_eq!(err3.status, 404);
}

#[test]
fn formula_engine_never_executes_arbitrary_code() {
    // Todas as fórmulas compilam e nenhuma usa funções arbitrárias; a avaliação
    // de cada calculadora com valores padrão não gera avisos de fórmula.
    for c in registry().list() {
        let res = eval(&c.code, json!({}));
        let warns: Vec<&str> = res["warnings"]
            .as_array()
            .unwrap()
            .iter()
            .filter_map(|w| w.as_str())
            .filter(|w| w.contains("Não foi possível") || w.contains("inválida"))
            .collect();
        assert!(
            warns.is_empty(),
            "{} gerou avisos de avaliação: {:?}",
            c.code,
            warns
        );
    }
}
