//! Dados de demonstração (fictícios), usados apenas pelo comando `demo-data`
//! para avaliação local/smoke tests. Nunca são inseridos automaticamente.

use crate::db::audit;
use crate::entities::create_entity;
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use chrono::{Duration, Local};
use rusqlite::Connection;
use serde_json::{json, Value};

fn d(offset: i64) -> String {
    (Local::now().date_naive() + Duration::days(offset))
        .format("%Y-%m-%d")
        .to_string()
}

pub fn seed_demo(conn: &mut Connection) -> AppResult<Value> {
    let meta = Meta::load();
    let existing: i64 = conn.query_row("SELECT COUNT(*) FROM clients", [], |r| r.get(0))?;
    if existing > 0 {
        return Err(AppError::conflict("O banco já contém clientes cadastrados; dados de demonstração só são inseridos em banco sem clientes."));
    }
    let tx = conn.transaction()?;
    {
        let c = &tx;
        let mk = |entity: &str, payload: Value| -> AppResult<()> {
            create_entity(c, &meta, entity, &payload, "demo")?;
            Ok(())
        };

        // Configuração
        mk(
            "companies",
            json!({"id":"EMP-001","razao_social":"Korvetlia Demonstração Ltda","nome_fantasia":"Korvetlia Demo","cnpj":"11222333000181","regime_tributario":"Simples Nacional","cidade":"São Paulo","uf":"SP","situacao":"Ativo"}),
        )?;
        mk(
            "cost_centers",
            json!({"id":"CC-001","nome":"Operações","responsavel":"Ana Souza","situacao":"Ativo"}),
        )?;
        mk(
            "cost_centers",
            json!({"id":"CC-002","nome":"Comercial","responsavel":"Bruno Lima","situacao":"Ativo"}),
        )?;
        mk(
            "finance_categories",
            json!({"id":"CAT-REC","nome":"Receita de vendas","grupo":"Receita","situacao":"Ativo"}),
        )?;
        mk(
            "finance_categories",
            json!({"id":"CAT-SRV","nome":"Receita de serviços","grupo":"Receita","situacao":"Ativo"}),
        )?;
        mk(
            "finance_categories",
            json!({"id":"CAT-CMV","nome":"Custo das mercadorias","grupo":"Custo","situacao":"Ativo"}),
        )?;
        mk(
            "finance_categories",
            json!({"id":"CAT-DESP","nome":"Despesas operacionais","grupo":"Despesa","situacao":"Ativo"}),
        )?;
        mk(
            "finance_categories",
            json!({"id":"CAT-MKT","nome":"Marketing e anúncios","grupo":"Despesa","situacao":"Ativo"}),
        )?;
        mk(
            "finance_accounts",
            json!({"id":"CTA-001","nome":"Caixa","tipo":"Caixa","saldo_inicial":2000,"data_saldo_inicial":d(-120),"situacao":"Ativo"}),
        )?;
        mk(
            "finance_accounts",
            json!({"id":"CTA-002","nome":"Banco Principal","tipo":"Conta bancária","banco":"Banco Demo","saldo_inicial":15000,"data_saldo_inicial":d(-120),"situacao":"Ativo"}),
        )?;
        mk(
            "payment_methods",
            json!({"id":"FPG-001","nome":"Pix","tipo":"Pix","taxa_percentual":0,"prazo_dias":0,"situacao":"Ativo"}),
        )?;
        mk(
            "payment_methods",
            json!({"id":"FPG-002","nome":"Cartão de crédito","tipo":"Cartão de crédito","taxa_percentual":0.03,"prazo_dias":30,"situacao":"Ativo"}),
        )?;

        // Equipe
        mk(
            "employees",
            json!({"id":"COL-001","nome":"Ana Souza","tipo":"Colaborador","departamento":"Operações","funcao":"Gestora de operações","email":"ana@demo.local","data_admissao":d(-400),"custo_mensal":5200,"status":"Ativo"}),
        )?;
        mk(
            "employees",
            json!({"id":"COL-002","nome":"Bruno Lima","tipo":"Colaborador","departamento":"Comercial","funcao":"Consultor comercial","email":"bruno@demo.local","data_admissao":d(-200),"custo_mensal":4100,"status":"Ativo"}),
        )?;

        // Fornecedores e catálogo
        mk(
            "suppliers",
            json!({"id":"FOR-001","razao_social":"Distribuidora Alfa Ltda","nome_fantasia":"Alfa","cnpj":"22333444000155","email":"vendas@alfa.demo","telefone":"(11) 3000-1000","cidade":"São Paulo","uf":"SP","prazo_pagto_dias":30,"avaliacao":4,"situacao":"Ativo"}),
        )?;
        mk(
            "suppliers",
            json!({"id":"FOR-002","razao_social":"Embalagens Beta ME","cnpj":"33444555000166","cidade":"Campinas","uf":"SP","prazo_pagto_dias":15,"avaliacao":5,"situacao":"Ativo"}),
        )?;

        mk(
            "products",
            json!({"id":"PRD-001","codigo":"SKU-001","descricao":"Kit organizador de mesa","tipo_produto":"Revenda","categoria":"Escritório","unidade":"UN","preco_custo":45,"preco_venda":89.9,"estoque_minimo":8,"estoque_maximo":60,"id_fornecedor":"FOR-001","situacao":"Ativo"}),
        )?;
        mk(
            "products",
            json!({"id":"PRD-002","codigo":"SKU-002","descricao":"Caderno executivo A5","tipo_produto":"Revenda","categoria":"Papelaria","unidade":"UN","preco_custo":18,"preco_venda":39.9,"estoque_minimo":15,"estoque_maximo":120,"id_fornecedor":"FOR-001","situacao":"Ativo"}),
        )?;
        mk(
            "products",
            json!({"id":"PRD-003","codigo":"SKU-003","descricao":"Caneta gel preta (cx. 12)","tipo_produto":"Revenda","categoria":"Papelaria","unidade":"CX","preco_custo":22,"preco_venda":49.9,"estoque_minimo":5,"estoque_maximo":40,"id_fornecedor":"FOR-002","situacao":"Ativo"}),
        )?;
        mk(
            "products",
            json!({"id":"PRD-004","codigo":"SKU-004","descricao":"Planner semanal impresso","tipo_produto":"Produto acabado","categoria":"Papelaria","unidade":"UN","preco_custo":9.5,"preco_venda":24.9,"estoque_minimo":10,"estoque_maximo":100,"situacao":"Ativo"}),
        )?;

        mk(
            "services",
            json!({"id":"SRV-001","codigo":"SRV-001","descricao":"Consultoria de organização financeira","categoria":"Consultoria","unidade":"SERVIÇO","preco_base":1800,"custo_base":700,"duracao_estimada_h":10,"situacao":"Ativo"}),
        )?;
        mk(
            "services",
            json!({"id":"SRV-002","codigo":"SRV-002","descricao":"Implantação de rotina comercial","categoria":"Consultoria","unidade":"SERVIÇO","preco_base":2600,"custo_base":1100,"duracao_estimada_h":16,"situacao":"Ativo"}),
        )?;

        // Clientes e CRM
        mk(
            "clients",
            json!({"id":"CLI-001","tipo_pessoa":"Pessoa Jurídica","nome":"Papelaria Central Ltda","nome_fantasia":"Papelaria Central","documento":"12345678000199","email":"compras@central.demo","telefone":"(11) 98888-1001","cidade":"São Paulo","uf":"SP","segmento":"Comércio","classificacao":"A","origem":"Indicação","responsavel":"Bruno Lima","data_cadastro":d(-95),"situacao":"Ativo"}),
        )?;
        mk(
            "clients",
            json!({"id":"CLI-002","tipo_pessoa":"Pessoa Jurídica","nome":"Studio Bela Imagem ME","documento":"23456789000188","email":"contato@studiobela.demo","telefone":"(11) 97777-2002","cidade":"Santo André","uf":"SP","segmento":"Serviços","classificacao":"B","origem":"Instagram","responsavel":"Bruno Lima","data_cadastro":d(-60),"situacao":"Ativo"}),
        )?;
        mk(
            "clients",
            json!({"id":"CLI-003","tipo_pessoa":"Pessoa Física","nome":"Carla Mendes","documento":"12345678909","email":"carla@demo.local","telefone":"(11) 96666-3003","cidade":"São Paulo","uf":"SP","segmento":"Serviços","classificacao":"C","origem":"Site","data_cadastro":d(-30),"situacao":"Ativo"}),
        )?;
        mk(
            "clients",
            json!({"id":"CLI-004","tipo_pessoa":"Pessoa Jurídica","nome":"Mercado Bom Preço Ltda","documento":"34567890000177","email":"financeiro@bompreco.demo","cidade":"Osasco","uf":"SP","segmento":"Comércio","classificacao":"B","origem":"Prospecção ativa","data_cadastro":d(-20),"situacao":"Ativo"}),
        )?;

        mk(
            "campaigns",
            json!({"id":"MKT-001","nome":"Volta às aulas — Instagram","canal":"Instagram","data_inicio":d(-45),"data_fim":d(15),"investimento":1500,"orcamento":2000,"status":"Ativa","responsavel":"Bruno Lima"}),
        )?;
        mk(
            "campaigns",
            json!({"id":"MKT-002","nome":"Google Ads — consultoria","canal":"Google Ads","data_inicio":d(-30),"data_fim":d(30),"investimento":900,"orcamento":1200,"status":"Ativa","responsavel":"Bruno Lima"}),
        )?;

        mk(
            "leads",
            json!({"id":"LD-0001","data_entrada":d(-12),"nome":"Ricardo Alves","empresa":"Alves & Filhos","telefone":"(11) 95555-0001","email":"ricardo@alves.demo","origem":"Instagram","id_campanha":"MKT-001","segmento":"Comércio","valor_potencial":4500,"prioridade":"Alta","estagio":"Proposta","situacao":"Em andamento","responsavel":"Bruno Lima","interesse":"Kit de organização para loja"}),
        )?;
        mk(
            "leads",
            json!({"id":"LD-0002","data_entrada":d(-8),"nome":"Fernanda Costa","empresa":"Costa Consultoria","telefone":"(11) 95555-0002","email":"fernanda@costa.demo","origem":"Google","id_campanha":"MKT-002","segmento":"Serviços","valor_potencial":8000,"prioridade":"Alta","estagio":"Negociação","situacao":"Qualificado","responsavel":"Bruno Lima","interesse":"Implantação comercial"}),
        )?;
        mk(
            "leads",
            json!({"id":"LD-0003","data_entrada":d(-5),"nome":"Paulo Ribeiro","empresa":"Ribeiro Autopeças","telefone":"(11) 95555-0003","origem":"Indicação","segmento":"Comércio","valor_potencial":3000,"prioridade":"Média","estagio":"Qualificação","situacao":"Aberto","responsavel":"Bruno Lima"}),
        )?;
        mk(
            "leads",
            json!({"id":"LD-0004","data_entrada":d(-20),"nome":"Juliana Prado","empresa":"Prado Design","origem":"Instagram","id_campanha":"MKT-001","segmento":"Serviços","valor_potencial":2200,"prioridade":"Baixa","estagio":"Novo lead","situacao":"Aberto"}),
        )?;
        mk(
            "leads",
            json!({"id":"LD-0005","data_entrada":d(-25),"nome":"Marcos Teixeira","empresa":"Teixeira Log","origem":"Site","segmento":"Logística","valor_potencial":6000,"prioridade":"Média","estagio":"Ganho","situacao":"Convertido","data_conversao":d(-9),"id_cliente":"CLI-004"}),
        )?;
        mk(
            "leads",
            json!({"id":"LD-0006","data_entrada":d(-18),"nome":"Sônia Duarte","origem":"Facebook","segmento":"Comércio","valor_potencial":1500,"prioridade":"Baixa","estagio":"Perdido","situacao":"Perdido","data_conversao":d(-10)}),
        )?;

        mk(
            "activities",
            json!({"id":"ATV-0001","data":d(-2),"tipo":"Follow-up","assunto":"Retornar proposta da Alves & Filhos","id_lead":"LD-0001","responsavel":"Bruno Lima","prioridade":"Alta","status":"Pendente","prazo":d(-1),"descricao":"Cliente pediu para retomar após a feira."}),
        )?;
        mk(
            "activities",
            json!({"id":"ATV-0002","data":d(-1),"tipo":"Reunião","assunto":"Apresentar proposta Costa Consultoria","id_lead":"LD-0002","responsavel":"Bruno Lima","prioridade":"Alta","status":"Pendente","prazo":d(2)}),
        )?;

        // Pedidos e itens
        mk(
            "orders",
            json!({"id":"PED-0001","data":d(-40),"id_cliente":"CLI-001","id_centro_custo":"CC-002","vendedor":"Bruno Lima","id_campanha":"MKT-001","condicao_pagamento":"Parcelado","forma_pagamento":"Boleto","parcelas":2,"primeiro_vencimento":d(-25),"status":"Entregue","desconto_extra":0,"comissao_perc":0.05}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0001","id_pedido":"PED-0001","tipo_item":"Produto","id_produto":"PRD-001","quantidade":30,"preco_unitario":89.9,"desconto_pct":0.05}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0002","id_pedido":"PED-0001","tipo_item":"Produto","id_produto":"PRD-002","quantidade":40,"preco_unitario":39.9,"desconto_pct":0}),
        )?;

        mk(
            "orders",
            json!({"id":"PED-0002","data":d(-18),"id_cliente":"CLI-002","id_centro_custo":"CC-002","vendedor":"Bruno Lima","id_campanha":"MKT-002","condicao_pagamento":"Pix","forma_pagamento":"Pix","parcelas":1,"primeiro_vencimento":d(-10),"status":"Faturado","comissao_perc":0.05}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0003","id_pedido":"PED-0002","tipo_item":"Serviço","id_servico":"SRV-001","quantidade":1,"preco_unitario":1800,"desconto_pct":0}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0004","id_pedido":"PED-0002","tipo_item":"Produto","id_produto":"PRD-003","quantidade":6,"preco_unitario":49.9,"desconto_pct":0}),
        )?;

        mk(
            "orders",
            json!({"id":"PED-0003","data":d(-6),"id_cliente":"CLI-004","id_centro_custo":"CC-002","vendedor":"Bruno Lima","condicao_pagamento":"Parcelado","parcelas":3,"primeiro_vencimento":d(24),"status":"Faturado","desconto_extra":50,"comissao_perc":0.04}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0005","id_pedido":"PED-0003","tipo_item":"Produto","id_produto":"PRD-001","quantidade":10,"preco_unitario":89.9,"desconto_pct":0}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0006","id_pedido":"PED-0003","tipo_item":"Serviço","id_servico":"SRV-002","quantidade":1,"preco_unitario":2600,"desconto_pct":0}),
        )?;

        mk(
            "orders",
            json!({"id":"PED-0004","data":d(-35),"id_cliente":"CLI-001","id_centro_custo":"CC-002","id_campanha":"MKT-001","status":"Entregue","condicao_pagamento":"À vista","parcelas":1,"primeiro_vencimento":d(-35),"comissao_perc":0.05}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0007","id_pedido":"PED-0004","tipo_item":"Produto","id_produto":"PRD-002","quantidade":25,"preco_unitario":39.9}),
        )?;

        mk(
            "orders",
            json!({"id":"PED-0005","data":d(-2),"id_cliente":"CLI-003","id_centro_custo":"CC-002","status":"Orçamento","condicao_pagamento":"À vista","parcelas":1}),
        )?;
        mk(
            "order_items",
            json!({"id":"IT-0008","id_pedido":"PED-0005","tipo_item":"Produto","id_produto":"PRD-004","quantidade":5,"preco_unitario":24.9}),
        )?;

        // Compras e estoque
        mk(
            "purchases",
            json!({"id":"CMP-0001","data_pedido":d(-50),"id_fornecedor":"FOR-001","id_produto":"PRD-001","quantidade":40,"preco_unitario":44,"frete":80,"outras_despesas":0,"id_categoria":"CAT-CMV","id_centro_custo":"CC-001","parcelas":1,"primeiro_vencimento":d(-20),"data_prevista":d(-45),"data_recebimento":d(-46),"status":"Recebida"}),
        )?;
        mk(
            "purchases",
            json!({"id":"CMP-0002","data_pedido":d(-12),"id_fornecedor":"FOR-001","id_produto":"PRD-002","quantidade":80,"preco_unitario":17.5,"frete":60,"id_categoria":"CAT-CMV","id_centro_custo":"CC-001","parcelas":2,"primeiro_vencimento":d(18),"data_prevista":d(-5),"status":"Aprovada"}),
        )?;
        mk(
            "purchases",
            json!({"id":"CMP-0003","data_pedido":d(-3),"id_fornecedor":"FOR-002","id_produto":"PRD-003","quantidade":20,"preco_unitario":21.5,"frete":25,"id_categoria":"CAT-CMV","parcelas":1,"primeiro_vencimento":d(27),"data_prevista":d(4),"status":"Solicitada"}),
        )?;

        mk(
            "stock_movements",
            json!({"id":"MOV-0001","data":d(-46),"tipo":"Saldo inicial","id_produto":"PRD-001","quantidade":10,"custo_unitario":45,"origem":"Manual","observacoes":"Saldo inicial fictício."}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0002","data":d(-46),"tipo":"Entrada","id_produto":"PRD-001","quantidade":40,"custo_unitario":46,"origem":"Compra","id_origem":"CMP-0001"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0003","data":d(-40),"tipo":"Saída","id_produto":"PRD-001","quantidade":30,"origem":"Venda","id_origem":"PED-0001"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0004","data":d(-6),"tipo":"Saída","id_produto":"PRD-001","quantidade":10,"origem":"Venda","id_origem":"PED-0003"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0005","data":d(-45),"tipo":"Saldo inicial","id_produto":"PRD-002","quantidade":35,"custo_unitario":18,"origem":"Manual"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0006","data":d(-40),"tipo":"Saída","id_produto":"PRD-002","quantidade":40,"origem":"Venda","id_origem":"PED-0001"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0007","data":d(-35),"tipo":"Saída","id_produto":"PRD-002","quantidade":25,"origem":"Venda","id_origem":"PED-0004"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0008","data":d(-20),"tipo":"Ajuste positivo","id_produto":"PRD-002","quantidade":50,"custo_unitario":18,"observacoes":"Regularização de inventário fictícia."}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0009","data":d(-30),"tipo":"Saldo inicial","id_produto":"PRD-003","quantidade":12,"custo_unitario":22}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0010","data":d(-18),"tipo":"Saída","id_produto":"PRD-003","quantidade":6,"origem":"Venda","id_origem":"PED-0002"}),
        )?;
        mk(
            "stock_movements",
            json!({"id":"MOV-0011","data":d(-30),"tipo":"Saldo inicial","id_produto":"PRD-004","quantidade":8,"custo_unitario":9.5}),
        )?;

        // Financeiro: títulos e liquidações parciais
        mk(
            "finance_titles",
            json!({"id":"TIT-0001","tipo":"Receber","descricao":"Parcela 1/2 — Pedido PED-0001","id_cliente":"CLI-001","id_categoria":"CAT-REC","id_centro_custo":"CC-002","id_conta":"CTA-002","documento":"PED-0001-01","data_emissao":d(-40),"vencimento":d(-25),"valor_original":1400,"origem":"Venda","id_origem":"PED-0001","parcela":1,"total_parcelas":2}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0002","tipo":"Receber","descricao":"Parcela 2/2 — Pedido PED-0001","id_cliente":"CLI-001","id_categoria":"CAT-REC","id_centro_custo":"CC-002","id_conta":"CTA-002","documento":"PED-0001-02","data_emissao":d(-40),"vencimento":d(5),"valor_original":1400,"origem":"Venda","id_origem":"PED-0001","parcela":2,"total_parcelas":2}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0003","tipo":"Receber","descricao":"Serviço de consultoria — Studio Bela","id_cliente":"CLI-002","id_categoria":"CAT-SRV","id_conta":"CTA-001","documento":"PED-0002-01","data_emissao":d(-18),"vencimento":d(-10),"valor_original":2099.4,"origem":"Venda","id_origem":"PED-0002"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0004","tipo":"Receber","descricao":"Parcela 1/3 — Pedido PED-0003","id_cliente":"CLI-004","id_categoria":"CAT-REC","id_conta":"CTA-002","documento":"PED-0003-01","data_emissao":d(-6),"vencimento":d(24),"valor_original":1165.5,"origem":"Venda","id_origem":"PED-0003","parcela":1,"total_parcelas":3}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0005","tipo":"Receber","descricao":"Parcela 2/3 — Pedido PED-0003","id_cliente":"CLI-004","id_categoria":"CAT-REC","id_conta":"CTA-002","documento":"PED-0003-02","data_emissao":d(-6),"vencimento":d(54),"valor_original":1165.5,"origem":"Venda","id_origem":"PED-0003","parcela":2,"total_parcelas":3}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0006","tipo":"Receber","descricao":"Parcela 3/3 — Pedido PED-0003","id_cliente":"CLI-004","id_categoria":"CAT-REC","id_conta":"CTA-002","documento":"PED-0003-03","data_emissao":d(-6),"vencimento":d(84),"valor_original":1165.48,"origem":"Venda","id_origem":"PED-0003","parcela":3,"total_parcelas":3}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0007","tipo":"Receber","descricao":"Consultoria avulsa — Carla Mendes","id_cliente":"CLI-003","id_categoria":"CAT-SRV","id_conta":"CTA-001","documento":"REC-0001","data_emissao":d(-35),"vencimento":d(-12),"valor_original":950,"juros":20,"multa":19,"origem":"Avulso"}),
        )?;

        mk(
            "finance_titles",
            json!({"id":"TIT-0010","tipo":"Pagar","descricao":"Compra CMP-0001 — Distribuidora Alfa","id_fornecedor":"FOR-001","id_categoria":"CAT-CMV","id_centro_custo":"CC-001","id_conta":"CTA-002","documento":"NF-1001","data_emissao":d(-46),"vencimento":d(-20),"valor_original":1840,"origem":"Compra","id_origem":"CMP-0001"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0011","tipo":"Pagar","descricao":"Anúncios Instagram — MKT-001","id_categoria":"CAT-MKT","id_centro_custo":"CC-002","id_conta":"CTA-002","documento":"MKT-001-01","data_emissao":d(-40),"vencimento":d(-15),"valor_original":900,"origem":"Avulso"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0012","tipo":"Pagar","descricao":"Anúncios Instagram — MKT-001 (2ª parcela)","id_categoria":"CAT-MKT","id_centro_custo":"CC-002","id_conta":"CTA-002","documento":"MKT-001-02","data_emissao":d(-10),"vencimento":d(8),"valor_original":600,"origem":"Avulso"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0013","tipo":"Pagar","descricao":"Aluguel do escritório","id_categoria":"CAT-DESP","id_centro_custo":"CC-001","id_conta":"CTA-002","documento":"ALUGUEL","data_emissao":d(-8),"vencimento":d(4),"valor_original":2200,"origem":"Avulso"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0014","tipo":"Pagar","descricao":"Energia elétrica e internet","id_categoria":"CAT-DESP","id_centro_custo":"CC-001","id_conta":"CTA-001","documento":"UTIL-01","data_emissao":d(-25),"vencimento":d(-8),"valor_original":480,"origem":"Avulso"}),
        )?;
        mk(
            "finance_titles",
            json!({"id":"TIT-0015","tipo":"Pagar","descricao":"Compra CMP-0002 — Distribuidora Alfa","id_fornecedor":"FOR-001","id_categoria":"CAT-CMV","id_conta":"CTA-002","documento":"NF-1002","data_emissao":d(-12),"vencimento":d(18),"valor_original":1460,"origem":"Compra","id_origem":"CMP-0002"}),
        )?;

        mk(
            "settlements",
            json!({"id":"LIQ-0001","id_titulo":"TIT-0001","data":d(-22),"valor":600,"id_conta":"CTA-002","forma_pagamento":"Pix","conciliado":true,"observacao":"Pagamento parcial (fictício)."}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0002","id_titulo":"TIT-0002","data":d(-3),"valor":1400,"id_conta":"CTA-002","forma_pagamento":"Transferência","conciliado":true}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0003","id_titulo":"TIT-0004","data":d(-1),"valor":500,"id_conta":"CTA-002","forma_pagamento":"Pix","conciliado":false,"observacao":"Entrada parcial."}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0004","id_titulo":"TIT-0003","data":d(-1),"valor":2099.4,"id_conta":"CTA-001","forma_pagamento":"Pix","conciliado":true}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0005","id_titulo":"TIT-0010","data":d(-20),"valor":1840,"id_conta":"CTA-002","forma_pagamento":"Boleto","conciliado":true}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0006","id_titulo":"TIT-0011","data":d(-15),"valor":900,"id_conta":"CTA-002","forma_pagamento":"Cartão de crédito","conciliado":true}),
        )?;
        mk(
            "settlements",
            json!({"id":"LIQ-0007","id_titulo":"TIT-0014","data":d(-8),"valor":250,"id_conta":"CTA-001","forma_pagamento":"Pix","conciliado":true,"observacao":"Parcial (fictício)."}),
        )?;

        // Serviços, projetos e tarefas
        mk(
            "service_orders",
            json!({"id":"OS-0001","data_abertura":d(-9),"id_cliente":"CLI-002","id_servico":"SRV-002","descricao":"Implantar rotina comercial e funil no painel","responsavel":"Ana Souza","prioridade":"Alta","status":"Em execução","data_previsao":d(-2),"horas_estimadas":16,"valor_cobrado":2600,"id_centro_custo":"CC-001","aprovacao":"Sim"}),
        )?;
        mk(
            "service_orders",
            json!({"id":"OS-0002","data_abertura":d(-38),"id_cliente":"CLI-001","id_servico":"SRV-001","descricao":"Organização financeira inicial","responsavel":"Ana Souza","prioridade":"Média","status":"Concluída","data_previsao":d(-30),"data_conclusao":d(-29),"horas_estimadas":10,"valor_cobrado":1800,"id_centro_custo":"CC-001","aprovacao":"Sim"}),
        )?;

        mk(
            "projects",
            json!({"id":"PRJ-001","nome":"Implantação comercial — Studio Bela","id_cliente":"CLI-002","responsavel":"Ana Souza","data_inicio":d(-9),"data_fim_prevista":d(21),"status":"Em andamento","orcamento":12000}),
        )?;
        mk(
            "projects",
            json!({"id":"PRJ-002","nome":"Organização financeira — Papelaria Central","id_cliente":"CLI-001","responsavel":"Ana Souza","data_inicio":d(-40),"data_fim_prevista":d(-5),"data_fim_real":d(-6),"status":"Concluído","orcamento":6500}),
        )?;

        mk(
            "tasks",
            json!({"id":"TRF-0001","id_projeto":"PRJ-001","titulo":"Mapear processos comerciais atuais","responsavel":"Ana Souza","prioridade":"Alta","status":"Concluída","data_inicio":d(-9),"prazo":d(-6),"data_conclusao":d(-6),"horas_estimadas":6,"horas_realizadas":7,"custo_realizado":700,"percentual":1}),
        )?;
        mk(
            "tasks",
            json!({"id":"TRF-0002","id_projeto":"PRJ-001","titulo":"Configurar funil e etapas no painel","responsavel":"Ana Souza","prioridade":"Alta","status":"Em andamento","data_inicio":d(-5),"prazo":d(-1),"horas_estimadas":8,"horas_realizadas":5,"custo_realizado":500,"percentual":0.6}),
        )?;
        mk(
            "tasks",
            json!({"id":"TRF-0003","id_projeto":"PRJ-001","titulo":"Treinar equipe nos novos POPs","responsavel":"Bruno Lima","prioridade":"Média","status":"Pendente","prazo":d(6),"horas_estimadas":4,"percentual":0}),
        )?;
        mk(
            "tasks",
            json!({"id":"TRF-0004","id_projeto":"PRJ-001","titulo":"Relatório final e aceite","responsavel":"Ana Souza","prioridade":"Média","status":"Pendente","prazo":d(14),"horas_estimadas":3,"percentual":0}),
        )?;
        mk(
            "tasks",
            json!({"id":"TRF-0005","id_projeto":"PRJ-002","titulo":"Fechamento e entrega","responsavel":"Ana Souza","prioridade":"Alta","status":"Concluída","prazo":d(-6),"data_conclusao":d(-6),"horas_realizadas":4,"custo_realizado":400,"percentual":1}),
        )?;

        // Documentos
        mk(
            "documents",
            json!({"id":"DOC-0001","categoria":"Certidão","titulo":"Certidão municipal fictícia","parte_relacionada":"Korvetlia Demonstração Ltda","numero":"CERT-2026-01","data_emissao":d(-400),"data_validade":d(-5),"responsavel":"Ana Souza","arquivado":false}),
        )?;
        mk(
            "documents",
            json!({"id":"DOC-0002","categoria":"Contrato","titulo":"Contrato de consultoria — Studio Bela","parte_relacionada":"Studio Bela Imagem ME","id_cliente":"CLI-002","numero":"CT-0001","data_emissao":d(-10),"data_validade":d(355),"arquivo_local":"/documentos/contratos/ct-0001.pdf","responsavel":"Ana Souza","arquivado":false}),
        )?;
        mk(
            "documents",
            json!({"id":"DOC-0003","categoria":"Licença","titulo":"Alvará de funcionamento fictício","numero":"ALV-001","data_emissao":d(-200),"data_validade":d(20),"arquivado":false}),
        )?;
    }
    tx.commit()?;
    audit(conn, "demo", "seed_demo", None, None, None);
    let counts = json!({
        "clients": 4, "leads": 6, "products": 4, "services": 2, "orders": 5, "order_items": 8,
        "purchases": 3, "stock_movements": 11, "finance_titles": 14, "settlements": 7,
        "templates_instaladas": 0,
    });
    Ok(json!({"seeded": true, "counts": counts}))
}
