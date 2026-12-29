#!/usr/bin/env python3
"""Preenche um conjunto SINTÉTICO de dados para testes de fórmulas e demonstração.

Nenhum dado real de terceiros é utilizado. Todos os nomes, documentos e valores
são fictícios. Uso:
    python3 seed_dataset.py --src KORVETLIA-SUITE.xlsx --out /tmp/demo.xlsx
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]  # korvetlia-suite
GEN = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE" / "generators"
sys.path.insert(0, str(GEN))
sys.path.insert(0, str(GEN / "_vendor"))

import openpyxl  # noqa: E402

SCHEMA = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE" / "data_model" / "schema.json"


def d(s: str) -> date:
    y, m, dd = map(int, s.split("-"))
    return date(y, m, dd)


def seed_dataset(src: str | Path, dst: str | Path, ref_date: date = date(2026, 6, 15)) -> None:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    cols = {s["name"]: {c["key"]: i + 1 for i, c in enumerate(s["columns"])} for s in schema["sheets"]}
    wb = openpyxl.load_workbook(src)

    def put(sheet: str, row: int, data: dict) -> None:
        ws = wb[sheet]
        for key, val in data.items():
            if key not in cols[sheet]:
                raise KeyError(f"{sheet}.{key}")
            ws.cell(row, cols[sheet][key], val)

    # ---- Configuração: data de referência fixa para teste
    wb["00_CONFIG"]["B5"] = ref_date

    # ---- Empresas, filiais, centros, categorias, contas, formas
    put("00_EMPRESAS", 5, dict(
        ID_EMPRESA="EMP-001", RAZAO_SOCIAL="Empresa Exemplo Ltda.", NOME_FANTASIA="Exemplo",
        CNPJ="11222333000181", INSCRICAO_ESTADUAL="ISENTO", CNAE="6201501",
        LOGRADOURO="Rua Exemplo", NUMERO="100", COMPLEMENTO="Sala 1", BAIRRO="Centro",
        CEP="01001000", MUNICIPIO="São Paulo", UF="SP", TELEFONE="1130001000",
        EMAIL="contato@exemplo.invalid", RESPONSAVEL="Diretoria", REGIME_TRIBUTARIO="Simples Nacional",
        DATA_INICIO=d("2020-01-01"), ATIVIDADE_PRINCIPAL="Serviços de informática", SITUACAO="Ativo",
        OBSERVACOES="Empresa fictícia para demonstração/teste."))
    put("00_FILIAIS", 5, dict(ID_FILIAL="FIL-001", ID_EMPRESA="EMP-001", NOME="Matriz", CNPJ="11222333000181",
                              MUNICIPIO="São Paulo", UF="SP", RESPONSAVEL="Diretoria", SITUACAO="Ativo"))
    put("00_CENTROS_CUSTO", 5, dict(ID_CENTRO_CUSTO="CC-001", NOME="Comercial", ID_EMPRESA="EMP-001", RESPONSAVEL="Ana", SITUACAO="Ativo"))
    put("00_CENTROS_CUSTO", 6, dict(ID_CENTRO_CUSTO="CC-002", NOME="Administrativo", ID_EMPRESA="EMP-001", RESPONSAVEL="Bruno", SITUACAO="Ativo"))
    put("00_CATEGORIAS", 5, dict(ID_CATEGORIA="CAT-REC", NOME="Receitas de vendas e serviços", GRUPO="Receita", SITUACAO="Ativo"))
    put("00_CATEGORIAS", 6, dict(ID_CATEGORIA="CAT-DESP-ADM", NOME="Despesas administrativas", GRUPO="Despesa", SITUACAO="Ativo"))
    put("00_CATEGORIAS", 7, dict(ID_CATEGORIA="CAT-CUSTO", NOME="Custos de aquisição", GRUPO="Custo", SITUACAO="Ativo"))
    put("00_CONTAS", 5, dict(ID_CONTA="CX-001", NOME="Caixa", TIPO="Caixa", SALDO_INICIAL=5000.0, DATA_SALDO_INICIAL=d("2026-01-01"), SITUACAO="Ativo"))
    put("00_CONTAS", 6, dict(ID_CONTA="BB-001", NOME="Banco Exemplo", TIPO="Conta bancária", BANCO="Banco Exemplo", AGENCIA="0001", NUMERO_CONTA="12345-6", SALDO_INICIAL=10000.0, DATA_SALDO_INICIAL=d("2026-01-01"), SITUACAO="Ativo"))
    put("00_FORMAS_PAGTO", 5, dict(ID_FORMA="FP-001", NOME="Pix", TIPO="Pix", TAXA_PERCENTUAL=0.0, TAXA_FIXA=0.0, PRAZO_DIAS=0, SITUACAO="Ativo"))
    put("00_FORMAS_PAGTO", 6, dict(ID_FORMA="FP-002", NOME="Boleto", TIPO="Boleto", TAXA_PERCENTUAL=0.0, TAXA_FIXA=2.5, PRAZO_DIAS=1, SITUACAO="Ativo"))

    # ---- CRM
    put("CRM_LEADS", 5, dict(ID_LEAD="LD-0001", DATA_ENTRADA=d("2026-01-10"), NOME="Contato Alfa", EMPRESA="Cliente Alfa Ltda.",
                             DOCUMENTO="11222333000181", TELEFONE="11999990001", EMAIL="alfa@exemplo.invalid", ORIGEM="Site",
                             CAMPANHA="MKT-001", SEGMENTO="Comércio", CIDADE="São Paulo", UF="SP", RESPONSAVEL="Ana",
                             INTERESSE="Produto A", VALOR_POTENCIAL=10000.0, PRIORIDADE="Alta", ESTAGIO="Ganho",
                             SITUACAO="Convertido", DATA_CONVERSAO=d("2026-02-01"), ID_CLIENTE="CLI-001"))
    put("CRM_LEADS", 6, dict(ID_LEAD="LD-0002", DATA_ENTRADA=d("2026-03-05"), NOME="Contato Beta", EMPRESA="Cliente Beta",
                             DOCUMENTO="52998224725", TELEFONE="11999990002", EMAIL="beta@exemplo.invalid", ORIGEM="Google",
                             CAMPANHA="MKT-001", SEGMENTO="Serviços", CIDADE="Campinas", UF="SP", RESPONSAVEL="Bruno",
                             INTERESSE="Instalação", VALOR_POTENCIAL=5000.0, PRIORIDADE="Média", ESTAGIO="Qualificação",
                             SITUACAO="Em andamento", ID_CLIENTE=""))
    put("CRM_LEADS", 7, dict(ID_LEAD="LD-0003", DATA_ENTRADA=d("2026-04-10"), NOME="Contato Gama", EMPRESA="Cliente Gama",
                             DOCUMENTO="", TELEFONE="11999990003", EMAIL="gama@exemplo.invalid", ORIGEM="Indicação",
                             SEGMENTO="Indústria", CIDADE="Sorocaba", UF="SP", RESPONSAVEL="Ana", INTERESSE="Serviço anual",
                             VALOR_POTENCIAL=20000.0, PRIORIDADE="Alta", ESTAGIO="Negociação", SITUACAO="Em andamento"))
    put("CRM_CLIENTES", 5, dict(ID_CLIENTE="CLI-001", TIPO_PESSOA="Pessoa Jurídica", NOME="Cliente Alfa Ltda.", NOME_FANTASIA="Alfa",
                                DOCUMENTO="11222333000181", INSCRICAO_ESTADUAL="ISENTO", EMAIL="alfa@exemplo.invalid", TELEFONE="1130002000",
                                CONTATO="Maria", LOGRADOURO="Av. Paulista", NUMERO="1000", BAIRRO="Bela Vista", CIDADE="São Paulo", UF="SP",
                                CEP="01310100", SEGMENTO="Comércio", CLASSIFICACAO="A", ORIGEM="Site", RESPONSAVEL="Ana",
                                DATA_CADASTRO=d("2025-12-01"), SITUACAO="Ativo"))
    put("CRM_CLIENTES", 6, dict(ID_CLIENTE="CLI-002", TIPO_PESSOA="Pessoa Física", NOME="Cliente Beta", DOCUMENTO="52998224725",
                                EMAIL="beta@exemplo.invalid", TELEFONE="19999990002", LOGRADOURO="Rua das Flores", NUMERO="50",
                                BAIRRO="Centro", CIDADE="Campinas", UF="SP", CEP="13010000", SEGMENTO="Serviços", CLASSIFICACAO="B",
                                ORIGEM="Google", RESPONSAVEL="Bruno", DATA_CADASTRO=d("2026-02-15"), SITUACAO="Ativo"))
    put("CRM_CLIENTES", 7, dict(ID_CLIENTE="CLI-003", TIPO_PESSOA="Pessoa Jurídica", NOME="Cliente Gama Ltda.", DOCUMENTO="11444777000161",
                                EMAIL="gama@exemplo.invalid", TELEFONE="1530003000", CIDADE="Sorocaba", UF="SP", CEP="18010000",
                                SEGMENTO="Indústria", CLASSIFICACAO="C", ORIGEM="Indicação", RESPONSAVEL="Ana",
                                DATA_CADASTRO=d("2024-05-10"), SITUACAO="Ativo"))
    put("CRM_ATIVIDADES", 5, dict(ID_ATIVIDADE="AT-0001", DATA=d("2026-06-01"), TIPO="Ligação", ASSUNTO="Retorno sobre proposta",
                                  ID_LEAD="LD-0003", ID_CLIENTE="", RESPONSAVEL="Ana", PRIORIDADE="Alta", STATUS="Em andamento",
                                  PRAZO=d("2026-06-10"), DESCRICAO="Contato telefônico realizado; aguardando decisão."))
    put("CRM_ATIVIDADES", 6, dict(ID_ATIVIDADE="AT-0002", DATA=d("2026-06-02"), TIPO="Reunião", ASSUNTO="Apresentação de resultados",
                                  ID_CLIENTE="CLI-001", RESPONSAVEL="Ana", PRIORIDADE="Média", STATUS="Concluída",
                                  PRAZO=d("2026-06-20"), DATA_CONCLUSAO=d("2026-06-04"), DESCRICAO="Reunião realizada."))

    # ---- Produtos, serviços, fornecedores
    put("VEN_PRODUTOS", 5, dict(CODIGO="PRD-001", DESCRICAO="Produto A", TIPO_PRODUTO="Revenda", CATEGORIA="Eletrônicos", UNIDADE="UN",
                                CODIGO_BARRAS="7890000000011", PRECO_CUSTO=50.0, PRECO_VENDA=80.0, ESTOQUE_MINIMO=10.0, ESTOQUE_MAXIMO=200.0,
                                ESTOQUE_SEGURANCA=5.0, LOCALIZACAO="A-01", ID_FORNECEDOR="FOR-001", SITUACAO="Ativo"))
    put("VEN_PRODUTOS", 6, dict(CODIGO="PRD-002", DESCRICAO="Produto B", TIPO_PRODUTO="Revenda", CATEGORIA="Acessórios", UNIDADE="UN",
                                PRECO_CUSTO=20.0, PRECO_VENDA=35.0, ESTOQUE_MINIMO=5.0, ESTOQUE_MAXIMO=100.0, ESTOQUE_SEGURANCA=2.0,
                                LOCALIZACAO="A-02", ID_FORNECEDOR="FOR-001", SITUACAO="Ativo"))
    put("VEN_PRODUTOS", 7, dict(CODIGO="PRD-003", DESCRICAO="Matéria-prima X", TIPO_PRODUTO="Matéria-prima", CATEGORIA="Insumos", UNIDADE="UN",
                                PRECO_CUSTO=5.0, PRECO_VENDA=10.0, ESTOQUE_MINIMO=0.0, ESTOQUE_MAXIMO=0.0, ESTOQUE_SEGURANCA=0.0,
                                LOCALIZACAO="B-01", SITUACAO="Ativo"))
    put("VEN_PRODUTOS", 8, dict(CODIGO="PRD-004", DESCRICAO="Produto Fabricado", TIPO_PRODUTO="Produto acabado", CATEGORIA="Eletrônicos", UNIDADE="UN",
                                PRECO_CUSTO=30.0, PRECO_VENDA=60.0, ESTOQUE_MINIMO=0.0, ESTOQUE_MAXIMO=0.0, ESTOQUE_SEGURANCA=0.0,
                                LOCALIZACAO="B-02", SITUACAO="Ativo"))
    put("VEN_SERVICOS", 5, dict(CODIGO_SERVICO="SRV-001", DESCRICAO="Instalação padrão", CATEGORIA="Serviços", UNIDADE="SERVIÇO",
                                PRECO_BASE=200.0, CUSTO_BASE=80.0, DURACAO_ESTIMADA_H=2.0, SITUACAO="Ativo"))
    put("COM_FORNECEDORES", 5, dict(ID_FORNECEDOR="FOR-001", RAZAO_SOCIAL="Fornecedor Exemplo Ltda.", NOME_FANTASIA="Fornecedor X",
                                    CNPJ="11222333000181", INSCRICAO_ESTADUAL="ISENTO", EMAIL="fornecedor@exemplo.invalid",
                                    TELEFONE="1130004000", CONTATO="João", CIDADE="São Paulo", UF="SP", CATEGORIA="Eletrônicos",
                                    FORMA_PAGTO_PADRAO="Boleto", PRAZO_PAGTO_DIAS=30, AVALIACAO=4, SITUACAO="Ativo"))

    # ---- Compras
    put("COM_COMPRAS", 5, dict(ID_COMPRA="CMP-001", DATA_PEDIDO=d("2026-01-05"), ID_FORNECEDOR="FOR-001", CODIGO_PRODUTO="PRD-001",
                               QUANTIDADE=100.0, PRECO_UNITARIO=50.0, FRETE=0.0, OUTRAS_DESPESAS=0.0, ID_CATEGORIA="CAT-CUSTO",
                               ID_CENTRO_CUSTO="CC-001", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001", CONDICAO_PAGAMENTO="Parcelado",
                               PARCELAS=2, PRIMEIRO_VENCIMENTO=d("2026-06-10"), DATA_PREVISTA=d("2026-01-10"), DATA_RECEBIMENTO=d("2026-01-10"),
                               STATUS="Recebida", OBSERVACOES="Compra fictícia para teste."))
    put("COM_COMPRAS", 6, dict(ID_COMPRA="CMP-002", DATA_PEDIDO=d("2026-05-05"), ID_FORNECEDOR="FOR-001", CODIGO_PRODUTO="PRD-002",
                               QUANTIDADE=50.0, PRECO_UNITARIO=20.0, FRETE=0.0, OUTRAS_DESPESAS=0.0, ID_CATEGORIA="CAT-CUSTO",
                               ID_CENTRO_CUSTO="CC-002", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001", CONDICAO_PAGAMENTO="Boleto",
                               PARCELAS=1, PRIMEIRO_VENCIMENTO=d("2026-06-05"), DATA_PREVISTA=d("2026-06-01"), STATUS="Aprovada",
                               OBSERVACOES="Compra aprovada, ainda não recebida."))
    put("COM_COTACOES", 5, dict(ID_COTACAO="COT-001", DATA=d("2026-05-01"), ID_FORNECEDOR="FOR-001", CODIGO_PRODUTO="PRD-002",
                                QUANTIDADE=50.0, PRECO_UNITARIO=20.0, PRAZO_ENTREGA_DIAS=10, CONDICAO_PAGAMENTO="Boleto", STATUS="Aprovada"))

    # ---- Estoque: depósitos e movimentos manuais
    put("EST_DEPOSITOS", 5, dict(ID_DEPOSITO="DEP-001", NOME="Depósito Principal", TIPO="Depósito", RESPONSAVEL="Carlos", SITUACAO="Ativo"))
    put("EST_MOVIMENTOS", 5, dict(ID_MOVIMENTO="MOV-001", DATA=d("2026-01-01"), TIPO="Saldo inicial", CODIGO_PRODUTO="PRD-001",
                                  ID_DEPOSITO="DEP-001", QUANTIDADE=10.0, CUSTO_UNITARIO=50.0, DESCRICAO="Saldo inicial de teste", RESPONSAVEL="Carlos"))
    put("EST_MOVIMENTOS", 6, dict(ID_MOVIMENTO="MOV-002", DATA=d("2026-01-01"), TIPO="Saldo inicial", CODIGO_PRODUTO="PRD-002",
                                  ID_DEPOSITO="DEP-001", QUANTIDADE=5.0, CUSTO_UNITARIO=20.0, DESCRICAO="Saldo inicial de teste", RESPONSAVEL="Carlos"))
    put("EST_MOVIMENTOS", 7, dict(ID_MOVIMENTO="MOV-003", DATA=d("2026-01-01"), TIPO="Saldo inicial", CODIGO_PRODUTO="PRD-003",
                                  ID_DEPOSITO="DEP-001", QUANTIDADE=100.0, CUSTO_UNITARIO=5.0, DESCRICAO="Saldo inicial de teste", RESPONSAVEL="Carlos"))
    put("EST_MOVIMENTOS", 8, dict(ID_MOVIMENTO="MOV-004", DATA=d("2026-06-02"), TIPO="Ajuste negativo", CODIGO_PRODUTO="PRD-001",
                                  ID_DEPOSITO="DEP-001", QUANTIDADE=4.0, CUSTO_UNITARIO=50.0, DESCRICAO="Ajuste após inventário INV-0001", RESPONSAVEL="Carlos"))
    put("EST_INVENTARIO", 5, dict(ID_INVENTARIO="INV-0001", DATA=d("2026-06-01"), ID_DEPOSITO="DEP-001", CODIGO_PRODUTO="PRD-001",
                                  QTD_CONTADA=100.0, STATUS="Ajustado", RESPONSAVEL="Carlos", OBSERVACOES="Contagem fictícia: 4 unidades de diferença."))

    # ---- Orçamentos, pedidos, itens, metas
    put("VEN_ORCAMENTOS", 5, dict(ID_ORCAMENTO="ORC-001", DATA=d("2026-01-20"), ID_CLIENTE="CLI-001", DESCRICAO="Implantação inicial",
                                  VALOR_PROPOSTO=500.0, CUSTO_ESTIMADO=300.0, VALIDADE=d("2026-02-20"), STATUS="Aprovado", VENDEDOR="Ana",
                                  CAMPANHA="MKT-001", ID_PEDIDO_GERADO="PED-001"))
    put("VEN_ORCAMENTOS", 6, dict(ID_ORCAMENTO="ORC-002", DATA=d("2026-04-15"), ID_CLIENTE="CLI-001", DESCRICAO="Ampliação",
                                  VALOR_PROPOSTO=400.0, CUSTO_ESTIMADO=250.0, VALIDADE=d("2026-05-15"), STATUS="Aprovado", VENDEDOR="Ana",
                                  CAMPANHA="MKT-001", ID_PEDIDO_GERADO="PED-003"))
    put("VEN_ORCAMENTOS", 7, dict(ID_ORCAMENTO="ORC-003", DATA=d("2026-05-10"), ID_CLIENTE="CLI-002", DESCRICAO="Proposta Beta",
                                  VALOR_PROPOSTO=700.0, CUSTO_ESTIMADO=500.0, VALIDADE=d("2026-06-10"), STATUS="Enviado", VENDEDOR="Bruno"))
    put("VEN_ORCAMENTOS", 8, dict(ID_ORCAMENTO="ORC-004", DATA=d("2026-06-01"), ID_CLIENTE="CLI-002", DESCRICAO="Proposta Beta 2",
                                  VALOR_PROPOSTO=300.0, CUSTO_ESTIMADO=200.0, VALIDADE=d("2026-07-01"), STATUS="Enviado", VENDEDOR="Bruno"))

    pedidos = [
        dict(ID_PEDIDO="PED-001", DATA=d("2026-02-10"), ID_CLIENTE="CLI-001", ID_ORCAMENTO="ORC-001", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001",
             ID_CENTRO_CUSTO="CC-001", VENDEDOR="Ana", CAMPANHA="MKT-001", CONDICAO_PAGAMENTO="Parcelado", FORMA_PAGAMENTO="Pix",
             PARCELAS=3, PRIMEIRO_VENCIMENTO=d("2026-03-10"), STATUS="Faturado", DESCONTO_EXTRA=100.0, COMISSAO_PERC=0.05),
        dict(ID_PEDIDO="PED-002", DATA=d("2026-05-20"), ID_CLIENTE="CLI-002", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001",
             ID_CENTRO_CUSTO="CC-002", VENDEDOR="Bruno", CAMPANHA="MKT-001", CONDICAO_PAGAMENTO="Parcelado", FORMA_PAGAMENTO="Boleto",
             PARCELAS=2, PRIMEIRO_VENCIMENTO=d("2026-06-20"), STATUS="Aguardando aprovação", DESCONTO_EXTRA=0.0),
        dict(ID_PEDIDO="PED-003", DATA=d("2026-06-05"), ID_CLIENTE="CLI-001", ID_ORCAMENTO="ORC-002", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001",
             ID_CENTRO_CUSTO="CC-001", VENDEDOR="Ana", CAMPANHA="MKT-001", CONDICAO_PAGAMENTO="À vista", FORMA_PAGAMENTO="Pix",
             PARCELAS=1, PRIMEIRO_VENCIMENTO=d("2026-05-01"), STATUS="Entregue", DESCONTO_EXTRA=0.0, COMISSAO_PERC=0.05),
        dict(ID_PEDIDO="PED-004", DATA=d("2026-06-10"), ID_CLIENTE="CLI-002", ID_EMPRESA="EMP-001", ID_FILIAL="FIL-001",
             ID_CENTRO_CUSTO="CC-002", VENDEDOR="Bruno", CONDICAO_PAGAMENTO="Parcelado", FORMA_PAGAMENTO="Boleto",
             PARCELAS=2, PRIMEIRO_VENCIMENTO=d("2026-07-10"), STATUS="Faturado", DESCONTO_EXTRA=0.0),
    ]
    for i, p in enumerate(pedidos, start=5):
        put("VEN_PEDIDOS", i, p)
    itens = [
        dict(ID_ITEM="IT-000001", ID_PEDIDO="PED-001", TIPO_ITEM="Produto", CODIGO_ITEM="PRD-001", QUANTIDADE=2.0, PRECO_UNITARIO=80.0, DESCONTO=0.0),
        dict(ID_ITEM="IT-000002", ID_PEDIDO="PED-001", TIPO_ITEM="Serviço", CODIGO_ITEM="SRV-001", QUANTIDADE=1.0, PRECO_UNITARIO=200.0, DESCONTO=0.0),
        dict(ID_ITEM="IT-000003", ID_PEDIDO="PED-002", TIPO_ITEM="Produto", CODIGO_ITEM="PRD-002", QUANTIDADE=10.0, PRECO_UNITARIO=35.0, DESCONTO=0.0),
        dict(ID_ITEM="IT-000004", ID_PEDIDO="PED-003", TIPO_ITEM="Produto", CODIGO_ITEM="PRD-001", QUANTIDADE=3.0, PRECO_UNITARIO=80.0, DESCONTO=0.0),
        dict(ID_ITEM="IT-000005", ID_PEDIDO="PED-003", TIPO_ITEM="Produto", CODIGO_ITEM="PRD-002", QUANTIDADE=2.0, PRECO_UNITARIO=35.0, DESCONTO=0.0),
        dict(ID_ITEM="IT-000006", ID_PEDIDO="PED-004", TIPO_ITEM="Produto", CODIGO_ITEM="PRD-001", QUANTIDADE=1.0, PRECO_UNITARIO=80.0, DESCONTO=0.0),
    ]
    for i, it in enumerate(itens, start=5):
        put("VEN_ITENS", i, it)
    put("VEN_METAS", 5, dict(ID_META="MT-001", ANO=2026, MES=6, VENDEDOR="Ana", META_FATURAMENTO=1000.0))

    # ---- Financeiro: recebimentos, pagamentos, movimentos, transferências, avulsos
    put("FIN_RECEBIMENTOS", 5, dict(ID_RECEBIMENTO="RC-0001", DATA=d("2026-03-15"), ID_TITULO="PED-001-01", ID_CONTA="BB-001",
                                    FORMA_PAGAMENTO="Pix", VALOR=86.67, CONCILIADO="Sim", OBSERVACAO="Recebimento fictício da 1ª parcela."))
    put("FIN_PAGAMENTOS", 5, dict(ID_PAGAMENTO="PG-0001", DATA=d("2026-06-10"), ID_TITULO="CMP-001-01", ID_CONTA="BB-001",
                                  FORMA_PAGAMENTO="Boleto", VALOR=2500.0, CONCILIADO="Sim", OBSERVACAO="Pagamento fictício da 1ª parcela."))
    put("FIN_PAGAMENTOS", 6, dict(ID_PAGAMENTO="PG-0002", DATA=d("2026-06-10"), ID_TITULO="PAG-001", ID_CONTA="BB-001",
                                  FORMA_PAGAMENTO="Transferência", VALOR=1000.0, CONCILIADO="Sim", OBSERVACAO="Aluguel fictício."))
    put("FIN_MOV_CAIXA", 5, dict(ID_MOVIMENTO="MC-0001", DATA=d("2026-06-01"), ID_CONTA="CX-001", TIPO="Entrada", DESCRICAO="Rendimento de caixa (fictício)",
                                 VALOR=50.0, CONCILIADO="Sim"))
    put("FIN_TRANSFERENCIAS", 5, dict(ID_TRANSFERENCIA="TR-0001", DATA=d("2026-06-01"), ID_CONTA_ORIGEM="CX-001", ID_CONTA_DESTINO="BB-001",
                                      VALOR=500.0, DESCRICAO="Transferência fictícia para banco", CONCILIADO="Sim"))
    put("FIN_RECEBER_AVULSO", 5, dict(ID_TITULO="REC-0001", DATA_EMISSAO=d("2026-05-01"), ID_CLIENTE="CLI-002", DESCRICAO="Consultoria avulsa (fictícia)",
                                      ID_CATEGORIA="CAT-REC", ID_CENTRO_CUSTO="CC-001", ID_CONTA="BB-001", DOCUMENTO="REC-001",
                                      VENCIMENTO=d("2026-06-10"), VALOR_ORIGINAL=400.0, DESCONTO=0.0, JUROS=10.0, MULTA=5.0,
                                      CANCELADO="Não", RECORRENTE="Não", PROVISAO="Não"))
    put("FIN_PAGAR_AVULSO", 5, dict(ID_TITULO="PAG-001", DATA_EMISSAO=d("2026-06-01"), ID_FORNECEDOR="FOR-001", DESCRICAO="Aluguel (fictício)",
                                    ID_CATEGORIA="CAT-DESP-ADM", ID_CENTRO_CUSTO="CC-002", ID_CONTA="BB-001", DOCUMENTO="ALU-001",
                                    VENCIMENTO=d("2026-06-10"), VALOR_ORIGINAL=1000.0, DESCONTO=0.0, JUROS=0.0, MULTA=0.0,
                                    CANCELADO="Não", RECORRENTE="Sim", PERIODICIDADE="Mensal", PROVISAO="Não"))
    put("FIN_PAGAR_AVULSO", 6, dict(ID_TITULO="PAG-002", DATA_EMISSAO=d("2026-06-05"), ID_FORNECEDOR="FOR-001", DESCRICAO="Energia elétrica (fictícia)",
                                    ID_CATEGORIA="CAT-DESP-ADM", ID_CENTRO_CUSTO="CC-002", ID_CONTA="BB-001", DOCUMENTO="ENE-001",
                                    VENCIMENTO=d("2026-07-05"), VALOR_ORIGINAL=500.0, DESCONTO=0.0, JUROS=0.0, MULTA=0.0,
                                    CANCELADO="Não", RECORRENTE="Sim", PERIODICIDADE="Mensal", PROVISAO="Não"))
    put("FIN_ORCAMENTO", 5, dict(ID_ORCAMENTO="ORC-ORC-001", ANO=2026, MES=2, TIPO="Receita", ID_CATEGORIA="CAT-REC",
                                 DESCRICAO="Receita de fevereiro", VALOR_ORCADO=1000.0))
    put("FIN_ORCAMENTO", 6, dict(ID_ORCAMENTO="ORC-ORC-002", ANO=2026, MES=6, TIPO="Despesa", ID_CATEGORIA="CAT-DESP-ADM",
                                 DESCRICAO="Despesas administrativas de junho", VALOR_ORCADO=2000.0))

    # ---- Serviços, projetos, produção, marketing, pessoas, documentos, fiscal
    put("SRV_ORDENS", 5, dict(ID_OS="OS-0001", DATA_ABERTURA=d("2026-02-01"), ID_CLIENTE="CLI-001", ID_SERVICO="SRV-001",
                              DESCRICAO="Instalação na unidade Alfa", RESPONSAVEL="Carlos", PRIORIDADE="Alta", STATUS="Concluída",
                              DATA_PREVISAO=d("2026-02-05"), DATA_CONCLUSAO=d("2026-02-04"), HORAS_ESTIMADAS=3.0, VALOR_COBRADO=500.0,
                              ID_CENTRO_CUSTO="CC-001", APROVACAO="Sim"))
    put("SRV_ORDENS", 6, dict(ID_OS="OS-0002", DATA_ABERTURA=d("2026-05-01"), ID_CLIENTE="CLI-002", ID_SERVICO="SRV-001",
                              DESCRICAO="Manutenção pendente", RESPONSAVEL="Carlos", PRIORIDADE="Média", STATUS="Em execução",
                              DATA_PREVISAO=d("2026-06-10"), HORAS_ESTIMADAS=2.0, VALOR_COBRADO=300.0, ID_CENTRO_CUSTO="CC-001", APROVACAO="Sim"))
    put("SRV_APONTAMENTOS", 5, dict(ID_APONTAMENTO="AP-0001", DATA=d("2026-02-02"), ID_OS="OS-0001", TIPO="Hora", DESCRICAO="Execução em campo",
                                    QUANTIDADE=3.0, CUSTO_UNITARIO=60.0, RESPONSAVEL="Carlos"))
    put("SRV_APONTAMENTOS", 6, dict(ID_APONTAMENTO="AP-0002", DATA=d("2026-02-03"), ID_OS="OS-0001", TIPO="Material", DESCRICAO="Cabo e conectores",
                                    QUANTIDADE=1.0, CUSTO_UNITARIO=50.0, RESPONSAVEL="Carlos"))
    put("PRJ_PROJETOS", 5, dict(ID_PROJETO="PRJ-001", NOME="Projeto Alfa (fictício)", ID_CLIENTE="CLI-001", RESPONSAVEL="Carlos",
                                DATA_INICIO=d("2026-01-01"), DATA_FIM_PREVISTA=d("2026-06-30"), STATUS="Em andamento", ORCAMENTO=10000.0))
    put("PRJ_TAREFAS", 5, dict(ID_TAREFA="TRF-0001", ID_PROJETO="PRJ-001", TITULO="Levantamento de requisitos", RESPONSAVEL="Carlos",
                               PRIORIDADE="Alta", STATUS="Concluída", DATA_INICIO=d("2026-01-05"), PRAZO=d("2026-02-01"),
                               DATA_CONCLUSAO=d("2026-01-30"), HORAS_ESTIMADAS=10.0, HORAS_REALIZADAS=12.0, CUSTO_REALIZADO=800.0, PERCENTUAL=1.0))
    put("PRJ_TAREFAS", 6, dict(ID_TAREFA="TRF-0002", ID_PROJETO="PRJ-001", TITULO="Implantação", RESPONSAVEL="Carlos",
                               PRIORIDADE="Alta", STATUS="Em andamento", DATA_INICIO=d("2026-02-02"), PRAZO=d("2026-05-01"),
                               HORAS_ESTIMADAS=10.0, HORAS_REALIZADAS=4.0, CUSTO_REALIZADO=300.0, PERCENTUAL=0.5))
    put("PRO_FICHAS", 5, dict(ID_FICHA="FT-0001", CODIGO_PRODUTO="PRD-004", CODIGO_COMPONENTE="PRD-003",
                              QUANTIDADE_POR_UNIDADE=2.0, PERDA_PERCENTUAL=0.0, UNIDADE="UN"))
    put("PRO_ORDENS", 5, dict(ID_OP="OP-0001", DATA_ABERTURA=d("2026-05-01"), CODIGO_PRODUTO="PRD-004", QUANTIDADE_PLANEJADA=10.0,
                              QUANTIDADE_PRODUZIDA=10.0, PERDAS=0.0, STATUS="Concluída", DATA_PREVISTA=d("2026-05-10"),
                              DATA_CONCLUSAO=d("2026-05-08"), ID_DEPOSITO="DEP-001", CUSTO_MAO_OBRA=100.0, CUSTO_OUTROS=20.0))
    put("PRO_CONSUMOS", 5, dict(ID_CONSUMO="CS-0001", DATA=d("2026-05-02"), ID_OP="OP-0001", CODIGO_COMPONENTE="PRD-003",
                                QUANTIDADE=20.0, CUSTO_UNITARIO=5.0))
    put("MKT_CAMPANHAS", 5, dict(ID_CAMPANHA="MKT-001", NOME="Campanha Google (fictícia)", CANAL="Google Ads", DATA_INICIO=d("2026-01-01"),
                                 DATA_FIM=d("2026-03-31"), INVESTIMENTO=500.0, ORCAMENTO=600.0, STATUS="Ativa", RESPONSAVEL="Ana"))
    put("PES_COLABORADORES", 5, dict(ID_COLABORADOR="COL-001", NOME="Carlos", TIPO="Colaborador", DEPARTAMENTO="Serviços", FUNCAO="Técnico",
                                     EMAIL="carlos@exemplo.invalid", TELEFONE="11999998888", DATA_ADMISSAO=d("2025-01-01"),
                                     CUSTO_MENSAL=4400.0, STATUS="Ativo"))
    put("PES_HORAS", 5, dict(ID_HORA="HR-0001", DATA=d("2026-02-02"), ID_COLABORADOR="COL-001", ID_PROJETO="PRJ-001",
                             TIPO="Hora normal", HORAS=4.0, DESCRICAO="Horas no projeto Alfa"))
    put("PES_AUSENCIAS", 5, dict(ID_AUSENCIA="AU-0001", ID_COLABORADOR="COL-001", TIPO="Férias", DATA_INICIO=d("2026-03-01"),
                                 DATA_FIM=d("2026-03-05"), MOTIVO="Férias programadas (fictícias)"))
    put("PES_REEMBOLSOS", 5, dict(ID_REEMBOLSO="RB-0001", DATA=d("2026-06-01"), ID_COLABORADOR="COL-001", TIPO="Reembolso",
                                  DESCRICAO="Despesa de viagem (fictícia)", VALOR=150.0, STATUS="Pendente"))
    put("PES_REEMBOLSOS", 6, dict(ID_REEMBOLSO="RB-0002", DATA=d("2026-06-02"), ID_COLABORADOR="COL-001", TIPO="Reembolso",
                                  DESCRICAO="Material de escritório (fictício)", VALOR=100.0, STATUS="Pago", DATA_PAGAMENTO=d("2026-06-05")))
    put("DOC_DOCUMENTOS", 5, dict(ID_DOCUMENTO="DOC-0001", CATEGORIA="Certidão", TITULO="Certidão negativa (fictícia)", NUMERO="CND-001",
                                  DATA_EMISSAO=d("2026-01-01"), DATA_VALIDADE=d("2026-06-30"), RESPONSAVEL="Bruno", ARQUIVADO="Não"))
    put("DOC_DOCUMENTOS", 6, dict(ID_DOCUMENTO="DOC-0002", CATEGORIA="Contrato", TITULO="Contrato vencido (fictício)", NUMERO="CT-001",
                                  DATA_EMISSAO=d("2025-05-01"), DATA_VALIDADE=d("2026-05-01"), RESPONSAVEL="Bruno", ARQUIVADO="Não"))
    put("DOC_DOCUMENTOS", 7, dict(ID_DOCUMENTO="DOC-0003", CATEGORIA="Comprovante", TITULO="Comprovante sem validade (fictício)", NUMERO="CP-001",
                                  DATA_EMISSAO=d("2026-02-01"), RESPONSAVEL="Bruno", ARQUIVADO="Não"))
    put("FIS_DOCUMENTOS", 5, dict(ID_DOC_FISCAL="DF-0001", TIPO="NF-e", NUMERO="000001", SERIE="1", DATA_EMISSAO=d("2026-02-10"),
                                  ID_FORNECEDOR="FOR-001", ID_COMPRA="CMP-001", CNPJ_EMITENTE="11222333000181", VALOR_TOTAL=5000.0,
                                  BASE_CALCULO=5000.0, ICMS=600.0, PIS=100.0, COFINS=200.0, STATUS="Recebido"))
    put("FIS_DOCUMENTOS", 6, dict(ID_DOC_FISCAL="DF-0002", TIPO="NFS-e", NUMERO="000010", SERIE="A", DATA_EMISSAO=d("2026-05-20"),
                                  ID_CLIENTE="CLI-001", CNPJ_EMITENTE="11222333000181", VALOR_TOTAL=1000.0, BASE_CALCULO=1000.0,
                                  ISS=50.0, STATUS="Recebido"))
    put("FIS_OBRIGACOES", 5, dict(ID_OBRIGACAO="OB-0001", TIPO="DAS", DESCRICAO="DAS maio/2026 (fictício)", REGIME="Simples Nacional",
                                  COMPETENCIA=d("2026-05-01"), VENCIMENTO=d("2026-06-20"), VALOR_ESTIMADO=600.0))
    put("FIS_OBRIGACOES", 6, dict(ID_OBRIGACAO="OB-0002", TIPO="DARF", DESCRICAO="DARF maio/2026 (fictício)", REGIME="Simples Nacional",
                                  COMPETENCIA=d("2026-05-01"), VENCIMENTO=d("2026-06-10"), VALOR_ESTIMADO=300.0))
    put("FIS_OBRIGACOES", 7, dict(ID_OBRIGACAO="OB-0003", TIPO="ISS", DESCRICAO="ISS abril/2026 (fictício)", REGIME="Simples Nacional",
                                  COMPETENCIA=d("2026-04-01"), VENCIMENTO=d("2026-05-10"), VALOR_ESTIMADO=50.0, DATA_PAGAMENTO=d("2026-05-08"), VALOR_PAGO=50.0))

    out = Path(dst)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", default="2026-06-15")
    args = ap.parse_args()
    seed_dataset(args.src, args.out, d(args.ref))
    print(f"dataset sintético gravado em {args.out}")
