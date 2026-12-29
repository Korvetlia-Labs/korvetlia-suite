//! Testes das bibliotecas: templates (instalar/personalizar/atualizar/desinstalar)
//! e kits (builder + execução ponta a ponta com checklist, formulário e relatório).

mod common;
use common::*;
use korvetlia_dashboard::library;
use serde_json::{json, Value};

fn d(s: &str) -> chrono::NaiveDate {
    chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").unwrap()
}

#[test]
fn seeded_template_catalog_is_real_and_filterable() {
    let conn = mem();
    let meta = meta();
    let all = library::list_templates(&conn, &meta, None, None, None).unwrap();
    let total = all["total"].as_i64().unwrap();
    assert!(
        total >= 12,
        "catálogo deve ter ao menos 12 modelos, tem {total}"
    );
    let items = all["items"].as_array().unwrap();
    // 12+ modelos cobrindo segmentos variados
    let segmentos: Vec<String> = all["segmentos"]
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|s| s.as_str().map(|x| x.to_string()))
        .collect();
    for seg in [
        "MEI",
        "Autônomos",
        "Comércio",
        "Serviços",
        "E-commerce",
        "Alimentação",
        "Oficina",
        "Consultoria",
        "Marketing",
        "Projetos",
    ] {
        assert!(
            segmentos.iter().any(|s| s == seg),
            "segmento ausente: {seg}"
        );
    }
    // Todo modelo tem conteúdo estruturado, instruções, versão, changelog e dependências
    for t in items {
        assert!(
            t["conteudo_json"]["secoes"]
                .as_array()
                .map(|s| !s.is_empty())
                .unwrap_or(false),
            "modelo {} sem seções",
            t["codigo"]
        );
        assert!(!t["instrucoes"].as_str().unwrap_or("").is_empty());
        assert!(t["versao"].as_str().is_some());
        assert!(!t["changelog"].as_str().unwrap_or("").is_empty());
        assert!(t["dependencias_json"].is_array());
        assert_eq!(t["builtin"], true);
    }
    // Busca textual e filtros
    let mei = library::list_templates(&conn, &meta, Some("MEI"), None, None).unwrap();
    assert!(mei["total"].as_i64().unwrap() >= 2);
    let oficina = library::list_templates(&conn, &meta, None, None, Some("Oficina")).unwrap();
    assert_eq!(oficina["total"], 1);
    assert_eq!(oficina["items"][0]["codigo"], "TPL-OFICINA-OS");
    let fin = library::list_templates(&conn, &meta, None, Some("Financeiro"), None).unwrap();
    assert!(fin["total"].as_i64().unwrap() >= 3);
    // Modelo integrado não pode ser editado nem excluído
    assert_eq!(
        library::update_template(
            &conn,
            &meta,
            "TPL-MEI-ABERTURA",
            &json!({"nome": "Hack"}),
            "t"
        )
        .unwrap_err()
        .status,
        409
    );
    assert_eq!(
        library::delete_template(&conn, &meta, "TPL-MEI-ABERTURA", "t")
            .unwrap_err()
            .status,
        409
    );
}

#[test]
fn template_install_customize_duplicate_uninstall_and_rebase() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Maria Oliveira");

    // Instalar modelo integrado
    let inst = library::install_template(
        &conn,
        &meta,
        "TPL-MEI-ABERTURA",
        &json!({"id_cliente": "CLI-0001"}),
        "t",
    )
    .unwrap();
    assert_eq!(inst["id"], "TIN-0001");
    assert_eq!(inst["status"], "Ativo");
    assert_eq!(inst["versao_template_origem"], "1.0.0");
    assert_eq!(inst["atualizacao_disponivel"], false);
    assert_eq!(inst["cliente_nome"], "Maria Oliveira");
    assert_eq!(inst["total_personalizacoes"], 0);
    assert_eq!(
        inst["conteudo_efetivo"]["secoes"].as_array().unwrap().len(),
        4
    );

    // Personalizar campos e seção
    let upd = library::update_instance(&conn, &meta, "TIN-0001", &json!({
        "personalizacoes_json": {
            "campos": {"identificacao.titular": "Maria Oliveira", "identificacao.cpf": "123.456.789-09"},
            "secoes": {"organizacao": "Conta: Banco do Brasil. Meta: R$ 5.000/mês."}
        }
    }), "t").unwrap();
    assert_eq!(upd["total_personalizacoes"], 3);
    let ef = &upd["conteudo_efetivo"];
    assert_eq!(ef["secoes"][0]["campos"][0]["valor"], "Maria Oliveira");
    assert_eq!(ef["secoes"][0]["campos"][0]["personalizado"], true);
    assert_eq!(
        ef["secoes"][2]["conteudo"],
        "Conta: Banco do Brasil. Meta: R$ 5.000/mês."
    );
    assert_eq!(ef["secoes"][2]["personalizado"], true);
    // O snapshot base não é alterado
    assert!(
        upd["conteudo_efetivo"]["secoes"][0]["campos"][0]["valor"] != ef["secoes"][1]["conteudo"]
    );

    // Validação de personalizações
    assert_eq!(
        library::update_instance(
            &conn,
            &meta,
            "TIN-0001",
            &json!({"personalizacoes_json": {"hack": {}}}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    assert_eq!(
        library::update_instance(
            &conn,
            &meta,
            "TIN-0001",
            &json!({"personalizacoes_json": "nao é objeto"}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    // Nome vazio / status inválido
    assert_eq!(
        library::update_instance(
            &conn,
            &meta,
            "TIN-0001",
            &json!({"nome_personalizado": "  "}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    assert_eq!(
        library::update_instance(&conn, &meta, "TIN-0001", &json!({"status": "Sumiu"}), "t")
            .unwrap_err()
            .status,
        422
    );

    // Duplicar preserva personalizações e é independente
    let dup = library::duplicate_instance(&conn, &meta, "TIN-0001", "t").unwrap();
    assert_eq!(dup["id"], "TIN-0002");
    assert!(dup["nome_personalizado"]
        .as_str()
        .unwrap()
        .ends_with("(cópia)"));
    assert_eq!(dup["total_personalizacoes"], 3);
    let edited = library::update_instance(
        &conn,
        &meta,
        "TIN-0002",
        &json!({"personalizacoes_json": {}}),
        "t",
    )
    .unwrap();
    assert_eq!(edited["total_personalizacoes"], 0);
    assert_eq!(
        library::get_instance(&conn, &meta, "TIN-0001").unwrap()["total_personalizacoes"],
        3
    );

    // Desinstalar (excluir) a cópia; a original permanece
    library::uninstall_instance(&conn, &meta, "TIN-0002", "t").unwrap();
    assert_eq!(
        library::get_instance(&conn, &meta, "TIN-0002")
            .unwrap_err()
            .status,
        404
    );
    assert_eq!(
        library::list_instances(&conn, &meta, None, None).unwrap()["total"],
        1
    );

    // Modelo personalizado: criar, instalar, personalizar, atualizar versão e rebasear
    let content_v1 = json!({
        "escopo": "Documento de teste",
        "secoes": [
            {"id": "a", "titulo": "Seção A", "conteudo": "Original A", "campos": [{"key": "nome", "label": "Nome", "tipo": "text"}]},
            {"id": "b", "titulo": "Seção B", "conteudo": "Original B", "campos": []}
        ],
        "checklist_implantacao": ["Passo 1"]
    });
    let tpl = library::create_template(&conn, &meta, &json!({"nome": "Modelo de Teste", "categoria": "Testes", "segmento": "MEI", "conteudo_json": content_v1}), "t").unwrap();
    assert_eq!(tpl["id"], "TPL-0001");
    assert_eq!(tpl["codigo"], "TPL-CUSTOM-0001");
    assert_eq!(tpl["versao"], "1.0.0");
    assert_eq!(tpl["builtin"], false);

    let inst2 = library::install_template(
        &conn,
        &meta,
        "TPL-0001",
        &json!({"nome_personalizado": "Doc da Maria"}),
        "t",
    )
    .unwrap();
    let inst2_id = inst2["id"].as_str().unwrap().to_string();
    library::update_instance(&conn, &meta, &inst2_id, &json!({
        "personalizacoes_json": {"campos": {"a.nome": "João", "b.antigo": "órfão"}, "secoes": {"a": "Texto personalizado A"}}
    }), "t").unwrap();
    // Atualizar o modelo (sem informar versão => bump automático de patch + changelog)
    let content_v2 = json!({
        "escopo": "Documento de teste v2",
        "secoes": [
            {"id": "a", "titulo": "Seção A (revisada)", "conteudo": "Original A v2", "campos": [{"key": "nome", "label": "Nome", "tipo": "text"}]},
            {"id": "c", "titulo": "Seção C (nova)", "conteudo": "Nova seção", "campos": []}
        ],
        "checklist_implantacao": ["Passo 1", "Passo 2"]
    });
    let tpl2 = library::update_template(
        &conn,
        &meta,
        "TPL-0001",
        &json!({"conteudo_json": content_v2}),
        "t",
    )
    .unwrap();
    assert_eq!(tpl2["versao"], "1.0.1");
    assert!(tpl2["changelog"].as_str().unwrap().contains("1.0.1"));
    // Instância detecta atualização disponível
    let before = library::get_instance(&conn, &meta, &inst2_id).unwrap();
    assert_eq!(before["atualizacao_disponivel"], true);
    assert_eq!(before["template_versao_atual"], "1.0.1");
    // Rebase preserva personalizações válidas e descarta as que não existem mais
    let rebase = library::rebase_instance(&conn, &meta, &inst2_id, "t").unwrap();
    assert_eq!(rebase["updated"], true);
    assert_eq!(rebase["versao_anterior"], "1.0.0");
    assert_eq!(rebase["versao_nova"], "1.0.1");
    assert_eq!(rebase["personalizacoes_mantidas"], 2);
    let desc: Vec<String> = rebase["personalizacoes_descartadas"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap().to_string())
        .collect();
    assert_eq!(desc, vec!["campo:b.antigo".to_string()]);
    let after = &rebase["instance"];
    assert_eq!(after["atualizacao_disponivel"], false);
    assert_eq!(after["versao_template_origem"], "1.0.1");
    let secoes = after["conteudo_efetivo"]["secoes"].as_array().unwrap();
    assert_eq!(secoes.len(), 2);
    assert_eq!(secoes[0]["titulo"], "Seção A (revisada)");
    assert_eq!(secoes[0]["conteudo"], "Texto personalizado A");
    assert_eq!(secoes[0]["campos"][0]["valor"], "João");
    assert_eq!(secoes[1]["id"], "c");
    assert_eq!(after["total_personalizacoes"], 2);
    // Rebase novamente é no-op
    let again = library::rebase_instance(&conn, &meta, &inst2_id, "t").unwrap();
    assert_eq!(again["updated"], false);

    // Modelo com instâncias não pode ser excluído; instância inexistente => 404
    assert_eq!(
        library::delete_template(&conn, &meta, "TPL-0001", "t")
            .unwrap_err()
            .status,
        409
    );
    assert_eq!(
        library::install_template(&conn, &meta, "TPL-9999", &json!({}), "t")
            .unwrap_err()
            .status,
        404
    );
    assert_eq!(
        library::rebase_instance(&conn, &meta, "TIN-9999", "t")
            .unwrap_err()
            .status,
        404
    );

    // Instância desativada (soft uninstall) e reativação
    let off = library::update_instance(&conn, &meta, &inst2_id, &json!({"status": "Inativo"}), "t")
        .unwrap();
    assert_eq!(off["status"], "Inativo");
    assert_eq!(
        library::list_instances(&conn, &meta, None, Some("Inativo")).unwrap()["total"],
        1
    );
    assert_eq!(
        library::list_instances(&conn, &meta, None, Some("Ativo")).unwrap()["total"],
        1
    );
}

#[test]
fn seeded_kit_catalog_and_builder_operations() {
    let conn = mem();
    let meta = meta();
    let all = library::list_kits(&conn, &meta, None, None, None).unwrap();
    let total = all["total"].as_i64().unwrap();
    assert!(total >= 8, "catálogo deve ter ao menos 8 kits, tem {total}");
    for k in all["items"].as_array().unwrap() {
        let n = k["total_componentes"].as_i64().unwrap();
        assert!(n >= 4, "kit {} tem apenas {n} componentes", k["codigo"]);
        assert_eq!(k["builtin"], true);
        assert_eq!(k["status"], "Publicado");
    }
    // Detalhe resolve componentes reais (formulário com schema, checklist com itens)
    let mei = library::get_kit(&conn, &meta, "KIT-MEI-ABERTURA").unwrap();
    let comps = mei["componentes"].as_array().unwrap();
    assert_eq!(comps.len(), 6);
    assert_eq!(comps[0]["tipo"], "Formulário");
    assert!(
        comps[0]["componente"]["schema_json"]
            .as_array()
            .unwrap()
            .len()
            >= 5
    );
    let chk = comps.iter().find(|c| c["tipo"] == "Checklist").unwrap();
    assert!(chk["componente"]["itens"].as_array().unwrap().len() >= 4);
    // Filtros e busca
    let busca = library::list_kits(&conn, &meta, Some("estoque"), None, None).unwrap();
    assert!(busca["total"].as_i64().unwrap() >= 1);
    let seg = library::list_kits(&conn, &meta, None, None, Some("MEI")).unwrap();
    assert_eq!(seg["total"], 1);
    // Integridade referencial dos componentes de todos os kits
    for k in all["items"].as_array().unwrap() {
        let detail = library::get_kit(&conn, &meta, k["id"].as_str().unwrap()).unwrap();
        for c in detail["componentes"].as_array().unwrap() {
            assert!(
                !c["componente"].is_null(),
                "componente {} do kit {} não resolve",
                c["id_componente"],
                k["codigo"]
            );
            assert!(!c["titulo"].as_str().unwrap_or("").is_empty());
        }
    }

    // Builder: kit em branco
    let blank = library::create_kit(&conn, &meta, &json!({"nome": "Meu processo", "categoria": "Personalizado", "segmento": "Serviços", "descricao": "Kit de teste"}), "t").unwrap();
    let kit_id = blank["id"].as_str().unwrap().to_string();
    assert_eq!(kit_id, "KIT-0001");
    assert_eq!(blank["builtin"], false);
    assert_eq!(blank["status"], "Rascunho");
    assert_eq!(blank["versao"], "1.0.0");
    assert!(blank["componentes"].as_array().unwrap().is_empty());

    // Começar execução de kit vazio => erro de validação
    assert_eq!(
        library::start_execution(&conn, &meta, &json!({"id_kit": kit_id}), "t")
            .unwrap_err()
            .status,
        422
    );

    // Adicionar componentes (com validação de tipo e existência)
    let e1 = library::add_kit_component(
        &conn,
        &meta,
        &kit_id,
        &json!({"tipo": "Formulário", "id_componente": "FRM-DIAGNOSTICO", "prazo_dias": 2}),
        "t",
    )
    .unwrap();
    let c1 = e1["componentes"][0]["id"].as_str().unwrap().to_string();
    let e2 = library::add_kit_component(&conn, &meta, &kit_id, &json!({"tipo": "Checklist", "id_componente": "CHK-COMERCIAL-SEMANAL", "titulo": "Rotina semanal", "obrigatorio": false}), "t").unwrap();
    let c2 = e2["componentes"][1]["id"].as_str().unwrap().to_string();
    let e3 = library::add_kit_component(
        &conn,
        &meta,
        &kit_id,
        &json!({"tipo": "POP", "id_componente": "POP-CADASTRO-CLIENTE", "prazo_dias": 5}),
        "t",
    )
    .unwrap();
    let c3 = e3["componentes"][2]["id"].as_str().unwrap().to_string();
    assert_eq!(e3["componentes"].as_array().unwrap().len(), 3);
    assert_eq!(
        e3["componentes"][0]["titulo"],
        "Diagnóstico empresarial inicial"
    ); // título padrão = nome do componente
    assert_eq!(e3["componentes"][1]["titulo"], "Rotina semanal");
    assert_eq!(e3["componentes"][1]["obrigatorio"], false);
    assert_eq!(e3["componentes"][0]["obrigatorio"], true);
    assert_eq!(e3["componentes"][1]["ordem"], 2);
    // Erros de componente
    assert_eq!(
        library::add_kit_component(
            &conn,
            &meta,
            &kit_id,
            &json!({"tipo": "Formulário", "id_componente": "CHK-COMERCIAL-SEMANAL"}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    assert_eq!(
        library::add_kit_component(
            &conn,
            &meta,
            &kit_id,
            &json!({"tipo": "Inexistente", "id_componente": "X"}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    assert_eq!(
        library::add_kit_component(
            &conn,
            &meta,
            &kit_id,
            &json!({"tipo": "POP", "id_componente": "POP-NAO-EXISTE"}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );
    assert_eq!(
        library::add_kit_component(
            &conn,
            &meta,
            &kit_id,
            &json!({"tipo": "POP", "id_componente": "POP-CADASTRO-CLIENTE", "prazo_dias": -1}),
            "t"
        )
        .unwrap_err()
        .status,
        422
    );

    // Reordenar (lista deve conter exatamente os componentes)
    let err =
        library::reorder_kit_components(&conn, &meta, &kit_id, &json!({"ids": [c1, c2]}), "t")
            .unwrap_err();
    assert_eq!(err.status, 422);
    let re =
        library::reorder_kit_components(&conn, &meta, &kit_id, &json!({"ids": [c3, c1, c2]}), "t")
            .unwrap();
    let ord: Vec<&str> = re["componentes"]
        .as_array()
        .unwrap()
        .iter()
        .map(|c| c["id"].as_str().unwrap())
        .collect();
    assert_eq!(ord, vec![c3.as_str(), c1.as_str(), c2.as_str()]);
    assert_eq!(re["componentes"][0]["ordem"], 1);

    // Editar componente
    let ed = library::update_kit_component(
        &conn,
        &meta,
        &kit_id,
        &c2,
        &json!({"titulo": "Rotina semanal revisada", "obrigatorio": true, "prazo_dias": 7}),
        "t",
    )
    .unwrap();
    let c2v = ed["componentes"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["id"] == c2.as_str())
        .unwrap();
    assert_eq!(c2v["titulo"], "Rotina semanal revisada");
    assert_eq!(c2v["obrigatorio"], true);
    assert_eq!(c2v["prazo_dias"], 7);
    // Trocar o componente referenciado mantém consistência
    let ed2 = library::update_kit_component(
        &conn,
        &meta,
        &kit_id,
        &c3,
        &json!({"tipo": "Manual", "id_componente": "MAN-FINANCEIRO-BASICO"}),
        "t",
    )
    .unwrap();
    let c3v = ed2["componentes"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["id"] == c3.as_str())
        .unwrap();
    assert_eq!(c3v["titulo"], "Manual de finanças para pequenos negócios");
    assert_eq!(c3v["componente"]["entidade"], "manuals");

    // Remover componente e reordenar restantes
    let rm = library::delete_kit_component(&conn, &meta, &kit_id, &c1, "t").unwrap();
    let after: Vec<&Value> = rm["componentes"].as_array().unwrap().iter().collect();
    assert_eq!(after.len(), 2);
    assert_eq!(after[0]["ordem"], 1);
    assert_eq!(after[1]["ordem"], 2);
    assert_eq!(
        library::delete_kit_component(&conn, &meta, &kit_id, "KCO-9999", "t")
            .unwrap_err()
            .status,
        404
    );

    // Nova versão (bump minor + changelog + Publicado)
    let ver = library::new_kit_version(
        &conn,
        &meta,
        &kit_id,
        &json!({"changelog": "Adicionada rotina revisada"}),
        "t",
    )
    .unwrap();
    assert_eq!(ver["versao"], "1.1.0");
    assert_eq!(ver["status"], "Publicado");
    assert!(ver["changelog"].as_str().unwrap().contains("1.1.0"));
    assert!(ver["changelog"]
        .as_str()
        .unwrap()
        .contains("Adicionada rotina revisada"));

    // Derivar kit integrado: copia componentes sem alterar o original
    let derived = library::create_kit(
        &conn,
        &meta,
        &json!({"derivar_de": "KIT-MEI-ABERTURA", "nome": "MEI — versão da consultoria"}),
        "t",
    )
    .unwrap();
    assert_eq!(derived["codigo"], "KIT-CUSTOM-0002");
    assert_eq!(derived["builtin"], false);
    assert_eq!(derived["componentes"].as_array().unwrap().len(), 6);
    assert!(derived["changelog"]
        .as_str()
        .unwrap()
        .contains("KIT-MEI-ABERTURA"));

    // Kit integrado não pode ser editado/alterado/excluído
    assert_eq!(
        library::update_kit(&conn, &meta, "KIT-MEI-ABERTURA", &json!({"nome": "X"}), "t")
            .unwrap_err()
            .status,
        409
    );
    assert_eq!(
        library::add_kit_component(
            &conn,
            &meta,
            "KIT-MEI-ABERTURA",
            &json!({"tipo": "POP", "id_componente": "POP-CADASTRO-CLIENTE"}),
            "t"
        )
        .unwrap_err()
        .status,
        409
    );
    assert_eq!(
        library::new_kit_version(&conn, &meta, "KIT-MEI-ABERTURA", &json!({}), "t")
            .unwrap_err()
            .status,
        409
    );
    assert_eq!(
        library::delete_kit(&conn, &meta, "KIT-MEI-ABERTURA", "t")
            .unwrap_err()
            .status,
        409
    );

    // Editar metadados do kit personalizado e excluir (sem execuções)
    let ed_kit = library::update_kit(
        &conn,
        &meta,
        &kit_id,
        &json!({"descricao": "Nova descrição", "status": "Arquivado"}),
        "t",
    )
    .unwrap();
    assert_eq!(ed_kit["descricao"], "Nova descrição");
    assert_eq!(ed_kit["status"], "Arquivado");
    library::delete_kit(&conn, &meta, &kit_id, "t").unwrap();
    assert_eq!(
        library::get_kit(&conn, &meta, &kit_id).unwrap_err().status,
        404
    );
    // Kit arquivado não pode ser executado
    let arch = library::create_kit(
        &conn,
        &meta,
        &json!({"derivar_de": "KIT-POS-VENDA", "nome": "Arquivado", "status": "Arquivado"}),
        "t",
    )
    .unwrap();
    assert_eq!(
        library::update_kit(
            &conn,
            &meta,
            arch["id"].as_str().unwrap(),
            &json!({"status": "Arquivado"}),
            "t"
        )
        .unwrap()["status"],
        "Arquivado"
    );
    assert_eq!(
        library::start_execution(&conn, &meta, &json!({"id_kit": arch["id"]}), "t")
            .unwrap_err()
            .status,
        409
    );
}

fn find_item<'a>(exec: &'a Value, tipo: &str) -> &'a Value {
    exec["itens"]
        .as_array()
        .unwrap()
        .iter()
        .find(|i| i["tipo"] == tipo)
        .unwrap_or_else(|| panic!("item {tipo} ausente"))
}

#[test]
fn kit_execution_end_to_end_with_checklist_form_finish_and_report() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Studio Bela");
    let exec = library::start_execution(&conn, &meta, &json!({"id_kit": "KIT-ONBOARDING-CLIENTE", "id_cliente": "CLI-0001", "responsavel": "Ana", "data_inicio": "2026-06-01", "prazo": "2026-06-30"}), "t").unwrap();
    assert_eq!(exec["id"], "EXE-0001");
    assert_eq!(exec["status"], "Em andamento");
    assert_eq!(exec["nome"], "Onboarding de novos clientes — Studio Bela");
    assert_eq!(exec["total_itens"], 6);
    assert_eq!(exec["itens_concluidos"], 0);
    assert_eq!(exec["progresso_percentual"], 0.0);
    assert_eq!(exec["pode_concluir"], false);

    // Não pode concluir com obrigatórios pendentes
    let err = library::finish_execution(&conn, &meta, "EXE-0001", "t").unwrap_err();
    assert_eq!(err.status, 422);
    assert!(err.message.contains("obrigatórios pendentes"));

    // 1) Formulário: validação e resposta
    let form_item = find_item(&exec, "Formulário");
    let form_item_id = form_item["id"].as_str().unwrap();
    assert_eq!(
        form_item["snapshot"]["schema_json"]
            .as_array()
            .unwrap()
            .len(),
        9
    );
    let bad = library::answer_execution_form(
        &conn,
        &meta,
        "EXE-0001",
        form_item_id,
        &json!({"respostas": {"razao_social": "Studio Bela"}}),
        "t",
    )
    .unwrap_err();
    assert_eq!(bad.status, 422);
    let bad_fields: Vec<String> = bad
        .details
        .unwrap()
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|d| d["field"].as_str().map(|s| s.to_string()))
        .collect();
    assert!(
        bad_fields.contains(&"responsavel".to_string())
            && bad_fields.contains(&"email".to_string())
    );
    let bad2 = library::answer_execution_form(&conn, &meta, "EXE-0001", form_item_id, &json!({"respostas": {"razao_social": "Studio Bela", "documento": "123", "responsavel": "Bia", "email": "bia@ex.com", "telefone": "11 9999", "servicos_contratados": "Consultoria", "consentimento_dados": "talvez"}}), "t").unwrap_err();
    assert_eq!(bad2.status, 422);

    let answered = library::answer_execution_form(&conn, &meta, "EXE-0001", form_item_id, &json!({"respondente": "Bia", "respostas": {"razao_social": "Studio Bela", "documento": "123", "responsavel": "Bia", "email": "bia@ex.com", "telefone": "11 9999", "servicos_contratados": "Consultoria", "consentimento_dados": true, "expectativas": "Organizar o comercial"}}), "t").unwrap();
    let fi = find_item(&answered, "Formulário");
    assert_eq!(fi["status"], "Concluído");
    assert_eq!(fi["resposta_form"]["respondente"], "Bia");
    assert_eq!(
        fi["resposta_form"]["respostas"]["razao_social"],
        "Studio Bela"
    );
    assert_eq!(answered["itens_concluidos"], 1);
    // Resposta também aparece no CRUD genérico de form_responses, vinculada à execução
    let responses = korvetlia_dashboard::entities::list_entity(
        &conn,
        &meta,
        "form_responses",
        &[],
        d("2026-06-15"),
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(responses["total"], 1);
    assert_eq!(responses["items"][0]["id_kit_execution"], "EXE-0001");
    assert_eq!(responses["items"][0]["id_cliente"], "CLI-0001");
    // Reabrir e responder de novo reutiliza a mesma resposta (sem duplicar)
    let reopened =
        library::reopen_execution_item(&conn, &meta, "EXE-0001", form_item_id, "t").unwrap();
    assert_eq!(find_item(&reopened, "Formulário")["status"], "Pendente");
    let reanswered = library::answer_execution_form(&conn, &meta, "EXE-0001", form_item_id, &json!({"respostas": {"razao_social": "Studio Bela", "documento": "123", "responsavel": "Bia", "email": "bia@ex.com", "telefone": "11 9999", "servicos_contratados": "Consultoria", "consentimento_dados": true, "expectativas": "Atualizada"}}), "t").unwrap();
    assert_eq!(find_item(&reanswered, "Formulário")["status"], "Concluído");
    let responses = korvetlia_dashboard::entities::list_entity(
        &conn,
        &meta,
        "form_responses",
        &[],
        d("2026-06-15"),
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(responses["total"], 1);
    assert_eq!(
        responses["items"][0]["respostas_json"]["expectativas"],
        "Atualizada"
    );

    // 2) Checklist: marcar subitens com evidência
    let chk_item = find_item(&exec, "Checklist");
    let chk_item_id = chk_item["id"].as_str().unwrap(); // usar a referência do snapshot inicial (IDs estáveis)
    let checks = find_item(&reanswered, "Checklist")["checks"]
        .as_array()
        .unwrap()
        .clone();
    assert_eq!(checks.len(), 6);
    let first_check = checks[0]["id"].as_str().unwrap();
    let toggled = library::toggle_execution_check(
        &conn,
        &meta,
        "EXE-0001",
        chk_item_id,
        first_check,
        &json!({"concluido": true, "evidencia": "Formulário recebido por e-mail"}),
        "t",
    )
    .unwrap();
    let ci = find_item(&toggled, "Checklist");
    assert_eq!(ci["status"], "Em andamento");
    assert_eq!(ci["checks"][0]["concluido"], true);
    assert_eq!(
        ci["checks"][0]["evidencia"],
        "Formulário recebido por e-mail"
    );
    // Concluir checklist manualmente ainda é bloqueado (há itens obrigatórios pendentes)
    assert_eq!(
        library::complete_execution_item(&conn, &meta, "EXE-0001", chk_item_id, &json!({}), "t")
            .unwrap_err()
            .status,
        422
    );

    let mut last = toggled;
    for c in checks.iter().skip(1) {
        last = library::toggle_execution_check(
            &conn,
            &meta,
            "EXE-0001",
            chk_item_id,
            c["id"].as_str().unwrap(),
            &json!({"concluido": true, "evidencia": "OK"}),
            "t",
        )
        .unwrap();
    }
    let ci = find_item(&last, "Checklist");
    assert_eq!(ci["status"], "Concluído");
    assert!(ci["data_conclusao"].is_string());
    // Desmarcar um item reabre o componente
    let undone = library::toggle_execution_check(
        &conn,
        &meta,
        "EXE-0001",
        chk_item_id,
        first_check,
        &json!({"concluido": false}),
        "t",
    )
    .unwrap();
    assert_eq!(find_item(&undone, "Checklist")["status"], "Em andamento");
    let done_again = library::toggle_execution_check(
        &conn,
        &meta,
        "EXE-0001",
        chk_item_id,
        first_check,
        &json!({"concluido": true}),
        "t",
    )
    .unwrap();
    assert_eq!(find_item(&done_again, "Checklist")["status"], "Concluído");

    // Subitem de outro item / inexistente
    let other_check = find_item(&done_again, "Formulário")["id"].as_str().unwrap();
    assert_eq!(
        library::toggle_execution_check(
            &conn,
            &meta,
            "EXE-0001",
            chk_item_id,
            other_check,
            &json!({"concluido": true}),
            "t"
        )
        .unwrap_err()
        .status,
        404
    );

    // 3) Demais componentes obrigatórios (Briefing, Mensagem, POP) e opcional (Jornada)
    let mut cur = done_again;
    for tipo in ["Briefing", "Mensagem", "POP"] {
        let id = find_item(&cur, tipo)["id"].as_str().unwrap().to_string();
        cur = library::complete_execution_item(
            &conn,
            &meta,
            "EXE-0001",
            &id,
            &json!({"evidencia": format!("Evidência de {tipo}"), "observacao": "Feito"}),
            "t",
        )
        .unwrap();
        assert_eq!(find_item(&cur, tipo)["status"], "Concluído");
    }
    // Reabrir e concluir de novo já concluído => 409
    let pop_id = find_item(&cur, "POP")["id"].as_str().unwrap().to_string();
    assert_eq!(
        library::complete_execution_item(&conn, &meta, "EXE-0001", &pop_id, &json!({}), "t")
            .unwrap_err()
            .status,
        409
    );

    assert_eq!(cur["obrigatorios_total"], 5);
    assert_eq!(cur["obrigatorios_concluidos"], 5);
    assert_eq!(cur["itens_concluidos"], 5);
    assert_eq!(cur["pode_concluir"], true);
    assert!((cur["progresso_percentual"].as_f64().unwrap() - 5.0 / 6.0).abs() < 1e-9);

    // 4) Concluir execução => relatório/ resumo
    let finished = library::finish_execution(&conn, &meta, "EXE-0001", "t").unwrap();
    assert_eq!(finished["status"], "Concluído");
    assert_eq!(
        finished["data_conclusao"],
        korvetlia_dashboard::db::today_string()
    );
    let resumo = finished["resumo"].as_str().unwrap();
    assert!(resumo.contains("# Relatório de execução de kit"));
    assert!(resumo.contains("Studio Bela"));
    assert!(resumo.contains("Onboarding de novos clientes"));
    assert!(resumo.contains("5/6 componentes concluídos"));
    assert!(resumo.contains("Evidência de POP"));
    assert!(resumo.contains("Formulário recebido por e-mail"));
    assert!(resumo.contains("razao_social: Studio Bela"));
    assert!(resumo.contains("Jornada de onboarding")); // componente opcional pendente listado
    let (report, nome) = library::execution_report(&conn, "EXE-0001").unwrap();
    assert_eq!(report, resumo);
    assert_eq!(nome, "Onboarding de novos clientes — Studio Bela");

    // Execução concluída não aceita mais alterações
    assert_eq!(
        library::finish_execution(&conn, &meta, "EXE-0001", "t")
            .unwrap_err()
            .status,
        409
    );
    assert_eq!(
        library::toggle_execution_check(
            &conn,
            &meta,
            "EXE-0001",
            chk_item_id,
            first_check,
            &json!({"concluido": false}),
            "t"
        )
        .unwrap_err()
        .status,
        409
    );
    assert_eq!(
        library::complete_execution_item(&conn, &meta, "EXE-0001", &pop_id, &json!({}), "t")
            .unwrap_err()
            .status,
        409
    );
    assert_eq!(
        library::answer_execution_form(
            &conn,
            &meta,
            "EXE-0001",
            form_item_id,
            &json!({"respostas": {}}),
            "t"
        )
        .unwrap_err()
        .status,
        409
    );
    // Não pode "voltar" para Em andamento
    assert_eq!(
        library::update_execution(
            &conn,
            &meta,
            "EXE-0001",
            &json!({"status": "Em andamento"}),
            "t"
        )
        .unwrap_err()
        .status,
        409
    );

    // Kit com execução não pode ser excluído (FK RESTRICT)
    assert_eq!(
        library::delete_kit(&conn, &meta, "KIT-ONBOARDING-CLIENTE", "t")
            .unwrap_err()
            .status,
        409
    );

    // Listagens
    let list = library::list_executions(&conn, &meta, Some("Concluído")).unwrap();
    assert_eq!(list["total"], 1);
    assert!((list["items"][0]["progresso_percentual"].as_f64().unwrap() - 5.0 / 6.0).abs() < 1e-9);
    assert_eq!(list["items"][0]["atrasada"], false);
}

#[test]
fn kit_execution_overdue_detection_with_reference_date() {
    let conn = mem();
    let meta = meta();
    let exec = library::start_execution(&conn, &meta, &json!({"id_kit": "KIT-OS-OFICINA", "nome": "OS atrasada", "data_inicio": "2026-01-01", "prazo": "2026-01-10"}), "t").unwrap();
    let id = exec["id"].as_str().unwrap();
    // Item com prazo_dias (POP = 2 dias) venceu em 2026-01-03
    let detail_late = library::get_execution(&conn, &meta, id, Some(d("2026-02-01"))).unwrap();
    assert_eq!(detail_late["atrasada"], true);
    let late_items: Vec<&Value> = detail_late["itens"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|i| i["atrasado"] == true)
        .collect();
    assert!(
        late_items.len() >= 4,
        "itens com prazo vencido deveriam estar atrasados"
    );
    // Na data de início nada está atrasado
    let detail_ok = library::get_execution(&conn, &meta, id, Some(d("2026-01-01"))).unwrap();
    assert_eq!(detail_ok["atrasada"], false);
    assert!(detail_ok["itens"]
        .as_array()
        .unwrap()
        .iter()
        .all(|i| i["atrasado"] == false));
    // Sem prazo final e sem atraso: execução sem prazo não é considerada atrasada
    let exec2 = library::start_execution(
        &conn,
        &meta,
        &json!({"id_kit": "KIT-POS-VENDA", "data_inicio": "2026-01-01"}),
        "t",
    )
    .unwrap();
    let d2 = library::get_execution(
        &conn,
        &meta,
        exec2["id"].as_str().unwrap(),
        Some(d("2026-03-01")),
    )
    .unwrap();
    assert_eq!(d2["atrasada"], false);
    // Cancelar execução impede alterações e não conta como atrasada
    let cancelled =
        library::update_execution(&conn, &meta, id, &json!({"status": "Cancelado"}), "t").unwrap();
    assert_eq!(cancelled["status"], "Cancelado");
    assert_eq!(cancelled["atrasada"], false);
    assert_eq!(
        library::finish_execution(&conn, &meta, id, "t")
            .unwrap_err()
            .status,
        409
    );
}
