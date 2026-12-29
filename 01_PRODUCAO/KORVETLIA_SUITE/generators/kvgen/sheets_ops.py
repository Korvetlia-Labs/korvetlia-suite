"""MÓDULOS 08 a 13 — Serviços/Projetos, Produção, Marketing, Pessoas, Documentos e Fiscal."""
from __future__ import annotations

from .model import SheetDef, Column, col, CF, cf_fk, RED_FILL, RED_FONT, YEL_FILL, YEL_FONT, GRN_FILL, GRN_FONT, BLU_FILL, BLU_FONT
from .sheets_config import vlist, vnum, vpct, vdate


# ---------------------------------------------------------------------------
# SERVIÇOS / ORDENS DE SERVIÇO
# ---------------------------------------------------------------------------
def sheet_srv_ordens() -> SheetDef:
    cols = [
        col("ID_OS", "ID OS", kind="input", width=12, fmt="text", required=True, desc="Identificador único da ordem de serviço (ex.: OS-0001).", data_type="text"),
        col("DATA_ABERTURA", "Data de abertura", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de abertura da OS.", data_type="date"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", required=True, desc="Cliente da OS.", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("ID_SERVICO", "Código do serviço", kind="input", width=13, fmt="text", desc="Serviço do catálogo (opcional).", cf=[cf_fk("ID_SERVICO", "VEN_SERVICOS", "CODIGO_SERVICO")], data_type="text", relation="VEN_SERVICOS.CODIGO_SERVICO"),
        col("DESCRICAO", "Descrição / solicitação", kind="input", width=32, required=True, desc="Descrição do serviço solicitado.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Técnico/responsável pela execução.", data_type="text"),
        col("PRIORIDADE", "Prioridade", kind="input", width=11, fmt="text", validation=vlist("PRIORIDADE"), desc="Prioridade da OS.", data_type="text"),
        col("STATUS", "Situação", kind="input", width=16, fmt="text", validation=vlist("STATUS_OS"), required=True, desc="Situação da OS.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Concluída"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Cancelada")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='OR({c:STATUS}5="Em execução",{c:STATUS}5="Aguardando aprovação")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DATA_PREVISAO", "Previsão de conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Prazo previsto de conclusão.", data_type="date"),
        col("DATA_CONCLUSAO", "Data de conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data efetiva de conclusão.", data_type="date"),
        col("HORAS_ESTIMADAS", "Horas estimadas", kind="input", width=11, fmt="hours", validation=vnum(0), desc="Horas estimadas para execução.", data_type="number"),
        col("VALOR_COBRADO", "Valor cobrado (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Receita cobrada do cliente pela OS.", data_type="money"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo (opcional).", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("APROVACAO", "Aprovação do cliente", kind="input", width=11, fmt="text", validation=vlist("SIM_NAO"), desc="Sim/Não para aprovação formal do cliente.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("HORAS_APONTADAS", "Horas apontadas", kind="formula", width=11, fmt="hours",
            formula='=IF({c:ID_OS}{r}="","",SUMIFS({rng:SRV_APONTAMENTOS.QUANTIDADE},{rng:SRV_APONTAMENTOS.ID_OS},{c:ID_OS}{r},{rng:SRV_APONTAMENTOS.TIPO},"Hora"))',
            desc="Soma das horas apontadas (tipo Hora) em SRV_APONTAMENTOS.", data_type="number"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_OS}{r}="","",SUMIFS({rng:SRV_APONTAMENTOS.CUSTO_TOTAL},{rng:SRV_APONTAMENTOS.ID_OS},{c:ID_OS}{r}))',
            desc="Custo de horas e materiais apontados.", data_type="money"),
        col("RESULTADO", "Resultado (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_OS}{r}="","",IFERROR({c:VALOR_COBRADO}{r}-{c:CUSTO_TOTAL}{r},0))',
            desc="Valor cobrado − custo total.", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:RESULTADO}5),{c:RESULTADO}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("MARGEM", "Margem", kind="formula", width=10, fmt="pct",
            formula='=IF(OR({c:ID_OS}{r}="",NOT(ISNUMBER({c:VALOR_COBRADO}{r})),{c:VALOR_COBRADO}{r}<=0),"",{c:RESULTADO}{r}/{c:VALOR_COBRADO}{r})',
            desc="Resultado ÷ valor cobrado.", data_type="percent"),
        col("DIAS_EXECUCAO", "Dias de execução", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_OS}{r}="","",IF(NOT(ISNUMBER({c:DATA_ABERTURA}{r})),"",IF(ISNUMBER({c:DATA_CONCLUSAO}{r}),{c:DATA_CONCLUSAO}{r}-{c:DATA_ABERTURA}{r},IF(OR({c:STATUS}{r}="Cancelada"),"",DATA_REFERENCIA-{c:DATA_ABERTURA}{r}))))',
            desc="Dias entre a abertura e a conclusão (ou a data de referência).", data_type="number"),
        col("SITUACAO_PRAZO", "Situação do prazo", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_OS}{r}="","",IF({c:STATUS}{r}="Cancelada","Cancelada",IF(OR({c:STATUS}{r}="Concluída"),IF(AND(ISNUMBER({c:DATA_PREVISAO}{r}),ISNUMBER({c:DATA_CONCLUSAO}{r})),IF({c:DATA_CONCLUSAO}{r}<={c:DATA_PREVISAO}{r},"No prazo","Concluída com atraso"),"Concluída"),IF(AND(ISNUMBER({c:DATA_PREVISAO}{r}),{c:DATA_PREVISAO}{r}<DATA_REFERENCIA),"Atrasada","No prazo"))))',
            desc="No prazo, Atrasada, Concluída com atraso ou Cancelada.", data_type="text",
            cf=[CF(formula='OR({c:SITUACAO_PRAZO}5="Atrasada",{c:SITUACAO_PRAZO}5="Concluída com atraso")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:SITUACAO_PRAZO}5="No prazo"', fill=GRN_FILL, font_color=GRN_FONT)]),
    ]
    return SheetDef(
        "SRV_ORDENS", "ORDENS DE SERVIÇO", "operacoes",
        "Ordens de serviço e atendimentos: abertura, responsável, prazo, aprovação, horas e materiais apontados, receita, custo, resultado e margem.",
        cols, capacity=500, tab_color="56606E",
        notes="Aponte horas e materiais em SRV_APONTAMENTOS usando o ID_OS. O custo e a margem são calculados automaticamente.",
    )


def sheet_srv_apontamentos() -> SheetDef:
    cols = [
        col("ID_APONTAMENTO", "ID Apontamento", kind="input", width=13, fmt="text", required=True, desc="Identificador único do apontamento (ex.: AP-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data do apontamento.", data_type="date"),
        col("ID_OS", "ID OS", kind="input", width=12, fmt="text", required=True, desc="Ordem de serviço relacionada.", cf=[cf_fk("ID_OS", "SRV_ORDENS", "ID_OS")], data_type="text", relation="SRV_ORDENS.ID_OS"),
        col("TIPO", "Tipo", kind="input", width=11, fmt="text", validation=vlist("TIPO_APONTAMENTO"), required=True, desc="Hora, Material, Deslocamento ou Outro.", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=32, required=True, desc="Descrição do trabalho/material.", data_type="text"),
        col("QUANTIDADE", "Quantidade", kind="input", width=10, fmt="qty", validation=vnum(0.0001), required=True, desc="Horas ou quantidade de material.", data_type="number"),
        col("CUSTO_UNITARIO", "Custo unitário (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Custo por hora/unidade.", data_type="money"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Profissional responsável.", data_type="text"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_APONTAMENTO}{r}="","",IFERROR({c:QUANTIDADE}{r}*IF(ISNUMBER({c:CUSTO_UNITARIO}{r}),{c:CUSTO_UNITARIO}{r},0),0))',
            desc="Quantidade × custo unitário.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("SRV_APONTAMENTOS", "APONTAMENTOS DE SERVIÇOS", "operacoes",
                    "Horas trabalhadas, materiais utilizados e outros custos por ordem de serviço.", cols, capacity=1500, tab_color="56606E")


# ---------------------------------------------------------------------------
# PROJETOS E TAREFAS
# ---------------------------------------------------------------------------
def sheet_prj_projetos() -> SheetDef:
    cols = [
        col("ID_PROJETO", "ID Projeto", kind="input", width=13, fmt="text", required=True, desc="Identificador único do projeto (ex.: PRJ-001).", data_type="text"),
        col("NOME", "Nome do projeto", kind="input", width=28, required=True, desc="Nome do projeto.", data_type="text"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", desc="Cliente relacionado (opcional).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Gestor do projeto.", data_type="text"),
        col("DATA_INICIO", "Data de início", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de início.", data_type="date"),
        col("DATA_FIM_PREVISTA", "Fim previsto", kind="input", width=12, fmt="date", validation=vdate(), desc="Data prevista de término.", data_type="date"),
        col("DATA_FIM_REAL", "Fim real", kind="input", width=12, fmt="date", validation=vdate(), desc="Data efetiva de término.", data_type="date"),
        col("STATUS", "Situação", kind="input", width=13, fmt="text", validation=vlist("STATUS_PROJETO"), required=True, desc="Situação do projeto.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Concluído"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='{c:STATUS}5="Cancelado"', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Em andamento"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("ORCAMENTO", "Orçamento (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Orçamento aprovado do projeto.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("HORAS_TAREFAS", "Horas realizadas", kind="formula", width=11, fmt="hours",
            formula='=IF({c:ID_PROJETO}{r}="","",SUMIFS({rng:PRJ_TAREFAS.HORAS_REALIZADAS},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r}))',
            desc="Soma das horas realizadas nas tarefas do projeto.", data_type="number"),
        col("CUSTO_TAREFAS", "Custo das tarefas (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_PROJETO}{r}="","",SUMIFS({rng:PRJ_TAREFAS.CUSTO_REALIZADO},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r}))',
            desc="Soma dos custos realizados das tarefas.", data_type="money"),
        col("PERCENTUAL_CONCLUIDO", "Concluído", kind="formula", width=11, fmt="pct",
            formula='=IF({c:ID_PROJETO}{r}="","",IF(COUNTIFS({rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r})=0,0,AVERAGEIFS({rng:PRJ_TAREFAS.PERCENTUAL},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r})))',
            desc="Média do percentual de conclusão das tarefas do projeto.", data_type="percent"),
        col("RESULTADO_ESTIMADO", "Resultado estimado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_PROJETO}{r}="","",IFERROR({c:ORCAMENTO}{r}-{c:CUSTO_TAREFAS}{r},0))',
            desc="Orçamento − custo das tarefas.", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:RESULTADO_ESTIMADO}5),{c:RESULTADO_ESTIMADO}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("TAREFAS_ATRASADAS", "Tarefas atrasadas", kind="formula", width=11, fmt="int",
            formula='=IF({c:ID_PROJETO}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r},{rng:PRJ_TAREFAS.ATRASADA},"Sim"))',
            desc="Quantidade de tarefas atrasadas do projeto.", data_type="number",
            cf=[CF(formula='AND(ISNUMBER({c:TAREFAS_ATRASADAS}5),{c:TAREFAS_ATRASADAS}5>0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("DIAS_RESTANTES", "Dias restantes", kind="formula", width=10, fmt="int",
            formula='=IF(OR({c:ID_PROJETO}{r}="",NOT(ISNUMBER({c:DATA_FIM_PREVISTA}{r})),{c:STATUS}{r}="Concluído",{c:STATUS}{r}="Cancelado"),"",{c:DATA_FIM_PREVISTA}{r}-DATA_REFERENCIA)',
            desc="Fim previsto − data de referência (para projetos abertos).", data_type="number"),
    ]
    return SheetDef("PRJ_PROJETOS", "PROJETOS", "operacoes",
                    "Projetos com orçamento, prazos, responsável e indicadores consolidados das tarefas (horas, custo, conclusão, atrasos e resultado estimado).", cols, capacity=200, tab_color="56606E")


def sheet_prj_tarefas() -> SheetDef:
    cols = [
        col("ID_TAREFA", "ID Tarefa", kind="input", width=13, fmt="text", required=True, desc="Identificador único da tarefa (ex.: TRF-0001).", data_type="text"),
        col("ID_PROJETO", "ID Projeto", kind="input", width=12, fmt="text", required=True, desc="Projeto da tarefa.", cf=[cf_fk("ID_PROJETO", "PRJ_PROJETOS", "ID_PROJETO")], data_type="text", relation="PRJ_PROJETOS.ID_PROJETO"),
        col("TITULO", "Título", kind="input", width=30, required=True, desc="Título da tarefa.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Responsável (nome igual ao cadastro em PES_COLABORADORES para produtividade).", data_type="text"),
        col("PRIORIDADE", "Prioridade", kind="input", width=11, fmt="text", validation=vlist("PRIORIDADE"), desc="Prioridade.", data_type="text"),
        col("STATUS", "Situação", kind="input", width=13, fmt="text", validation=vlist("STATUS_TAREFA"), required=True, desc="Situação da tarefa.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Concluída"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='{c:STATUS}5="Cancelada"', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Em andamento"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DATA_INICIO", "Início", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de início.", data_type="date"),
        col("PRAZO", "Prazo", kind="input", width=12, fmt="date", validation=vdate(), desc="Prazo da tarefa.", data_type="date"),
        col("DATA_CONCLUSAO", "Conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de conclusão.", data_type="date"),
        col("HORAS_ESTIMADAS", "Horas estimadas", kind="input", width=11, fmt="hours", validation=vnum(0), desc="Horas estimadas.", data_type="number"),
        col("HORAS_REALIZADAS", "Horas realizadas", kind="input", width=11, fmt="hours", validation=vnum(0), desc="Horas realizadas.", data_type="number"),
        col("CUSTO_REALIZADO", "Custo realizado (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Custo realizado da tarefa.", data_type="money"),
        col("PERCENTUAL", "Percentual concluído", kind="input", width=11, fmt="pct", validation=vpct(), desc="Percentual de conclusão (0% a 100%).", data_type="percent"),
        col("ATRASADA", "Atrasada?", kind="formula", width=10, fmt="text",
            formula='=IF({c:ID_TAREFA}{r}="","",IF(AND({c:STATUS}{r}<>"Concluída",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:PRAZO}{r}),{c:PRAZO}{r}<DATA_REFERENCIA),"Sim","Não"))',
            desc="Sim quando o prazo venceu e a tarefa não foi concluída/cancelada.", data_type="text",
            cf=[CF(formula='{c:ATRASADA}5="Sim"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("DIAS_ATRASO", "Dias de atraso", kind="formula", width=9, fmt="int",
            formula='=IF({c:ATRASADA}{r}="Sim",DATA_REFERENCIA-{c:PRAZO}{r},0)', desc="Dias corridos de atraso.", data_type="number"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("PRJ_TAREFAS", "TAREFAS DE PROJETOS", "operacoes",
                    "Tarefas dos projetos e também base de produtividade por responsável (PES_COLABORADORES). O responsável deve usar o mesmo nome do colaborador.", cols, capacity=600, tab_color="56606E")


# ---------------------------------------------------------------------------
# PRODUÇÃO
# ---------------------------------------------------------------------------
def sheet_pro_fichas() -> SheetDef:
    cols = [
        col("ID_FICHA", "ID Ficha", kind="input", width=12, fmt="text", required=True, desc="Identificador único da linha da ficha técnica (ex.: FT-0001).", data_type="text"),
        col("CODIGO_PRODUTO", "Produto acabado", kind="input", width=14, fmt="text", required=True, desc="Produto acabado (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_PRODUTO", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("CODIGO_COMPONENTE", "Componente / matéria-prima", kind="input", width=14, fmt="text", required=True, desc="Componente (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_COMPONENTE", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("QUANTIDADE_POR_UNIDADE", "Quantidade por unidade", kind="input", width=12, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade do componente para produzir 1 unidade do produto acabado.", data_type="number"),
        col("PERDA_PERCENTUAL", "Perda estimada (%)", kind="input", width=11, fmt="pct", validation=vpct(), desc="Percentual de perda/rendimento do componente.", data_type="percent"),
        col("UNIDADE", "Unidade", kind="input", width=9, fmt="text", validation=vlist("UNIDADE"), desc="Unidade do componente.", data_type="text"),
        col("CUSTO_UNITARIO", "Custo unitário (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_FICHA}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.CUSTO_MEDIO},MATCH({c:CODIGO_COMPONENTE}{r},{rng:VEN_PRODUTOS.CODIGO},0)),0))',
            desc="Custo médio do componente (ou custo cadastrado).", data_type="money"),
        col("CUSTO_COMPONENTE", "Custo do componente (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_FICHA}{r}="","",IFERROR({c:QUANTIDADE_POR_UNIDADE}{r}*(1+IF(ISNUMBER({c:PERDA_PERCENTUAL}{r}),{c:PERDA_PERCENTUAL}{r},0))*{c:CUSTO_UNITARIO}{r},0))',
            desc="Quantidade × (1 + perda) × custo unitário.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("PRO_FICHAS", "FICHAS TÉCNICAS (BOM)", "producao",
                    "Estrutura de materiais (ficha técnica) por produto acabado: componentes, quantidades, perdas e custo. Alimenta o custo planejado das ordens de produção.", cols, capacity=1000, tab_color="3C434F")


def sheet_pro_ordens() -> SheetDef:
    cols = [
        col("ID_OP", "ID Ordem de produção", kind="input", width=13, fmt="text", required=True, desc="Identificador único da ordem de produção (ex.: OP-0001).", data_type="text"),
        col("DATA_ABERTURA", "Data de abertura", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de abertura da OP.", data_type="date"),
        col("CODIGO_PRODUTO", "Produto acabado", kind="input", width=14, fmt="text", required=True, desc="Produto a ser produzido (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_PRODUTO", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("QUANTIDADE_PLANEJADA", "Quantidade planejada", kind="input", width=11, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade planejada de produção.", data_type="number"),
        col("QUANTIDADE_PRODUZIDA", "Quantidade produzida", kind="input", width=11, fmt="qty", validation=vnum(0), desc="Quantidade efetivamente produzida (entra no estoque quando Concluída).", data_type="number"),
        col("PERDAS", "Perdas (qtd)", kind="input", width=10, fmt="qty", validation=vnum(0), desc="Quantidade perdida/refugada.", data_type="number"),
        col("STATUS", "Situação", kind="input", width=14, fmt="text", validation=vlist("STATUS_OP"), required=True, desc="Situação da OP. 'Concluída' dá entrada do produto acabado no estoque.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Concluída"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='{c:STATUS}5="Cancelada"', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Em produção"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DATA_PREVISTA", "Previsão de conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Previsão de término.", data_type="date"),
        col("DATA_CONCLUSAO", "Data de conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data efetiva de conclusão.", data_type="date"),
        col("ID_DEPOSITO", "ID Depósito de entrada", kind="input", width=12, fmt="text", desc="Depósito de entrada do produto acabado (opcional).", cf=[cf_fk("ID_DEPOSITO", "EST_DEPOSITOS", "ID_DEPOSITO")], data_type="text", relation="EST_DEPOSITOS.ID_DEPOSITO"),
        col("CUSTO_MAO_OBRA", "Mão de obra (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Custo da mão de obra direta da OP.", data_type="money"),
        col("CUSTO_OUTROS", "Outros custos (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Energia, embalagem, terceiros etc.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("CUSTO_MATERIAL_PLANEJADO", "Custo material planejado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_OP}{r}="","",IFERROR({c:QUANTIDADE_PLANEJADA}{r}*SUMIFS({rng:PRO_FICHAS.CUSTO_COMPONENTE},{rng:PRO_FICHAS.CODIGO_PRODUTO},{c:CODIGO_PRODUTO}{r}),0))',
            desc="Quantidade planejada × custo da ficha técnica por unidade.", data_type="money"),
        col("CUSTO_MATERIAL_REAL", "Custo material real (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_OP}{r}="","",SUMIFS({rng:PRO_CONSUMOS.CUSTO_TOTAL},{rng:PRO_CONSUMOS.ID_OP},{c:ID_OP}{r}))',
            desc="Soma dos consumos reais registrados em PRO_CONSUMOS.", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_OP}{r}="","",{c:CUSTO_MATERIAL_REAL}{r}+IF(ISNUMBER({c:CUSTO_MAO_OBRA}{r}),{c:CUSTO_MAO_OBRA}{r},0)+IF(ISNUMBER({c:CUSTO_OUTROS}{r}),{c:CUSTO_OUTROS}{r},0))',
            desc="Material real + mão de obra + outros custos.", data_type="money"),
        col("CUSTO_POR_UNIDADE", "Custo por unidade (R$)", kind="formula", width=13, fmt="money",
            formula='=IF(OR({c:ID_OP}{r}="",NOT(ISNUMBER({c:QUANTIDADE_PRODUZIDA}{r})),{c:QUANTIDADE_PRODUZIDA}{r}<=0),"",{c:CUSTO_TOTAL}{r}/{c:QUANTIDADE_PRODUZIDA}{r})',
            desc="Custo total ÷ quantidade produzida.", data_type="money"),
        col("RENDIMENTO", "Rendimento", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_OP}{r}="",NOT(ISNUMBER({c:QUANTIDADE_PLANEJADA}{r})),{c:QUANTIDADE_PLANEJADA}{r}<=0),"",{c:QUANTIDADE_PRODUZIDA}{r}/{c:QUANTIDADE_PLANEJADA}{r})',
            desc="Quantidade produzida ÷ quantidade planejada.", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:RENDIMENTO}5),{c:RENDIMENTO}5<1)', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("VARIACAO_MATERIAL", "Variação de material (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_OP}{r}="","",{c:CUSTO_MATERIAL_REAL}{r}-{c:CUSTO_MATERIAL_PLANEJADO}{r})',
            desc="Custo real − custo planejado de material (positivo = custo acima do previsto).", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:VARIACAO_MATERIAL}5),{c:VARIACAO_MATERIAL}5>0)', fill=RED_FILL, font_color=RED_FONT)]),
    ]
    return SheetDef(
        "PRO_ORDENS", "ORDENS DE PRODUÇÃO", "producao",
        "Ordens de produção com custo planejado pela ficha técnica, consumo real, mão de obra, outros custos, rendimento e variação. Ordens concluídas dão entrada do produto acabado em EST_SALDOS.",
        cols, capacity=300, tab_color="3C434F",
        notes="Registre os materiais efetivamente consumidos em PRO_CONSUMOS. A quantidade produzida entra no estoque quando a OP é marcada como Concluída.",
    )


def sheet_pro_consumos() -> SheetDef:
    cols = [
        col("ID_CONSUMO", "ID Consumo", kind="input", width=13, fmt="text", required=True, desc="Identificador único do consumo (ex.: CS-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data do consumo.", data_type="date"),
        col("ID_OP", "ID Ordem de produção", kind="input", width=13, fmt="text", required=True, desc="OP relacionada.", cf=[cf_fk("ID_OP", "PRO_ORDENS", "ID_OP")], data_type="text", relation="PRO_ORDENS.ID_OP"),
        col("CODIGO_COMPONENTE", "Componente", kind="input", width=14, fmt="text", required=True, desc="Componente consumido (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_COMPONENTE", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("QUANTIDADE", "Quantidade consumida", kind="input", width=11, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade efetivamente consumida.", data_type="number"),
        col("CUSTO_UNITARIO", "Custo unitário (R$)", kind="input", width=13, fmt="money", validation=vnum(0), required=True, desc="Custo unitário do componente.", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_CONSUMO}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:CUSTO_UNITARIO}{r},0))', desc="Quantidade × custo unitário.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("PRO_CONSUMOS", "CONSUMOS DE PRODUÇÃO", "producao",
                    "Materiais efetivamente consumidos por ordem de produção. Reduzem o saldo dos componentes em EST_SALDOS e compõem o custo real da OP.", cols, capacity=1500, tab_color="3C434F")


# ---------------------------------------------------------------------------
# MARKETING
# ---------------------------------------------------------------------------
def sheet_mkt_campanhas() -> SheetDef:
    cols = [
        col("ID_CAMPANHA", "ID Campanha", kind="input", width=12, fmt="text", required=True, desc="Identificador único da campanha (ex.: CMP-MKT-01).", data_type="text"),
        col("NOME", "Nome da campanha", kind="input", width=26, required=True, desc="Nome da campanha.", data_type="text"),
        col("CANAL", "Canal", kind="input", width=14, fmt="text", validation=vlist("CANAL_MKT"), required=True, desc="Canal de marketing.", data_type="text"),
        col("DATA_INICIO", "Início", kind="input", width=12, fmt="date", validation=vdate(), desc="Início da campanha.", data_type="date"),
        col("DATA_FIM", "Fim", kind="input", width=12, fmt="date", validation=vdate(), desc="Fim da campanha.", data_type="date"),
        col("INVESTIMENTO", "Investimento (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Valor investido na campanha.", data_type="money"),
        col("ORCAMENTO", "Orçamento (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Orçamento aprovado para a campanha.", data_type="money"),
        col("STATUS", "Situação", kind="input", width=12, fmt="text", validation=vlist("STATUS_CAMPANHA"), required=True, desc="Situação da campanha.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Ativa"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Encerrada",{c:STATUS}5="Pausada")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Responsável pela campanha.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("LEADS_GERADOS", "Leads gerados", kind="formula", width=11, fmt="int",
            formula='=IF({c:ID_CAMPANHA}{r}="","",COUNTIFS({rng:CRM_LEADS.CAMPANHA},{c:ID_CAMPANHA}{r}))', desc="Leads do CRM atribuídos à campanha.", data_type="number"),
        col("CONVERSOES", "Conversões", kind="formula", width=11, fmt="int",
            formula='=IF({c:ID_CAMPANHA}{r}="","",COUNTIFS({rng:CRM_LEADS.CAMPANHA},{c:ID_CAMPANHA}{r},{rng:CRM_LEADS.SITUACAO},"Convertido"))', desc="Leads da campanha com situação Convertido.", data_type="number"),
        col("TAXA_CONVERSAO", "Taxa de conversão", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_CAMPANHA}{r}="",{c:LEADS_GERADOS}{r}=0),"",{c:CONVERSOES}{r}/{c:LEADS_GERADOS}{r})', desc="Conversões ÷ leads gerados.", data_type="percent"),
        col("RECEITA_ATRIBUIDA", "Receita atribuída (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_CAMPANHA}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.CAMPANHA},{c:ID_CAMPANHA}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))',
            desc="Receita líquida de pedidos faturados/entregues vinculados à campanha.", data_type="money"),
        col("CUSTO_POR_LEAD", "Custo por lead (R$)", kind="formula", width=12, fmt="money",
            formula='=IF(OR({c:ID_CAMPANHA}{r}="",{c:LEADS_GERADOS}{r}=0),"",{c:INVESTIMENTO}{r}/{c:LEADS_GERADOS}{r})', desc="Investimento ÷ leads gerados.", data_type="money"),
        col("CAC", "CAC (R$)", kind="formula", width=12, fmt="money",
            formula='=IF(OR({c:ID_CAMPANHA}{r}="",{c:CONVERSOES}{r}=0),"",{c:INVESTIMENTO}{r}/{c:CONVERSOES}{r})', desc="Investimento ÷ conversões (custo de aquisição).", data_type="money"),
        col("ROI", "ROI", kind="formula", width=10, fmt="pct",
            formula='=IF(OR({c:ID_CAMPANHA}{r}="",NOT(ISNUMBER({c:INVESTIMENTO}{r})),{c:INVESTIMENTO}{r}<=0),"",({c:RECEITA_ATRIBUIDA}{r}-{c:INVESTIMENTO}{r})/{c:INVESTIMENTO}{r})',
            desc="(Receita atribuída − investimento) ÷ investimento (receita antes de custos).", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:ROI}5),{c:ROI}5<0)', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='AND(ISNUMBER({c:ROI}5),{c:ROI}5>=0)', fill=GRN_FILL, font_color=GRN_FONT)]),
        col("ROAS", "ROAS", kind="formula", width=10, fmt="qty",
            formula='=IF(OR({c:ID_CAMPANHA}{r}="",NOT(ISNUMBER({c:INVESTIMENTO}{r})),{c:INVESTIMENTO}{r}<=0),"",{c:RECEITA_ATRIBUIDA}{r}/{c:INVESTIMENTO}{r})',
            desc="Receita atribuída ÷ investimento (retorno por real investido).", data_type="number"),
        col("STATUS_ORCAMENTO", "Orçamento", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_CAMPANHA}{r}="","",IF(NOT(ISNUMBER({c:ORCAMENTO}{r})),"Sem orçamento",IF({c:INVESTIMENTO}{r}<={c:ORCAMENTO}{r},"Dentro do orçamento","Acima do orçamento")))',
            desc="Compara investimento realizado com o orçamento.", data_type="text",
            cf=[CF(formula='{c:STATUS_ORCAMENTO}5="Acima do orçamento"', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS_ORCAMENTO}5="Dentro do orçamento"', fill=GRN_FILL, font_color=GRN_FONT)]),
    ]
    return SheetDef("MKT_CAMPANHAS", "CAMPANHAS DE MARKETING", "marketing",
                    "Campanhas, canais, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Tudo calculado a partir do CRM e dos pedidos, sem integração online.", cols, capacity=100, tab_color="C3CBD6")


# ---------------------------------------------------------------------------
# PESSOAS E EQUIPE
# ---------------------------------------------------------------------------
def sheet_pes_colaboradores() -> SheetDef:
    cols = [
        col("ID_COLABORADOR", "ID Colaborador", kind="input", width=13, fmt="text", required=True, desc="Identificador único do colaborador/prestador (ex.: COL-001).", data_type="text"),
        col("NOME", "Nome", kind="input", width=28, required=True, desc="Nome completo (use o mesmo nome como responsável em tarefas para produtividade).", data_type="text"),
        col("TIPO", "Tipo de vínculo", kind="input", width=13, fmt="text", validation=vlist("TIPO_PESSOA_EQUIPE"), required=True, desc="Colaborador, Prestador, Estagiário ou Sócio.", data_type="text"),
        col("DEPARTAMENTO", "Departamento", kind="input", width=16, desc="Departamento/área.", data_type="text"),
        col("FUNCAO", "Função", kind="input", width=20, desc="Cargo/função gerencial.", data_type="text"),
        col("EMAIL", "E-mail", kind="input", width=26, desc="E-mail.", data_type="text"),
        col("TELEFONE", "Telefone", kind="input", width=16, fmt="text", desc="Telefone.", data_type="text"),
        col("DATA_ADMISSAO", "Data de admissão/início", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de início.", data_type="date"),
        col("CUSTO_MENSAL", "Custo mensal (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Custo mensal gerencial (salário/contrato + encargos estimados).", data_type="money"),
        col("STATUS", "Situação", kind="input", width=11, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("HORAS_REGISTRADAS", "Horas registradas", kind="formula", width=11, fmt="hours",
            formula='=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_HORAS.HORAS},{rng:PES_HORAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))', desc="Soma das horas em PES_HORAS.", data_type="number"),
        col("CUSTO_HORAS", "Custo das horas (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_HORAS.CUSTO_TOTAL},{rng:PES_HORAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))', desc="Custo estimado das horas registradas.", data_type="money"),
        col("TAREFAS_ABERTAS", "Tarefas abertas", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_COLABORADOR}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Pendente")+COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Em andamento"))',
            desc="Tarefas pendentes/em andamento atribuídas ao nome do colaborador.", data_type="number"),
        col("TAREFAS_CONCLUIDAS", "Tarefas concluídas", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_COLABORADOR}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Concluída"))',
            desc="Tarefas concluídas atribuídas ao nome do colaborador.", data_type="number"),
        col("TAXA_CONCLUSAO", "Taxa de conclusão", kind="formula", width=11, fmt="pct",
            formula='=IF({c:ID_COLABORADOR}{r}="","",IF(NOT(ISNUMBER({c:TAREFAS_ABERTAS}{r})),"",IF(NOT(ISNUMBER({c:TAREFAS_CONCLUIDAS}{r})),"",IF(({c:TAREFAS_ABERTAS}{r}+{c:TAREFAS_CONCLUIDAS}{r})=0,"",{c:TAREFAS_CONCLUIDAS}{r}/({c:TAREFAS_ABERTAS}{r}+{c:TAREFAS_CONCLUIDAS}{r})))))',
            desc="Tarefas concluídas ÷ (abertas + concluídas).", data_type="percent"),
        col("AUSENCIAS_DIAS", "Dias de ausência", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_AUSENCIAS.DIAS},{rng:PES_AUSENCIAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))', desc="Soma dos dias de ausência registrados.", data_type="number"),
        col("REEMBOLSOS_PENDENTES", "Reembolsos pendentes (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_REEMBOLSOS.VALOR},{rng:PES_REEMBOLSOS.ID_COLABORADOR},{c:ID_COLABORADOR}{r},{rng:PES_REEMBOLSOS.STATUS},"Pendente"))',
            desc="Valor de reembolsos/adiantamentos com situação Pendente.", data_type="money"),
    ]
    return SheetDef(
        "PES_COLABORADORES", "COLABORADORES E PRESTADORES", "pessoas",
        "Controle gerencial de colaboradores, prestadores, departamentos, funções, custo mensal, horas, produtividade em tarefas, ausências e reembolsos. NÃO substitui folha de pagamento oficial nem sistema trabalhista legal.",
        cols, capacity=200, tab_color="7A8594",
    )


def sheet_pes_horas() -> SheetDef:
    cols = [
        col("ID_HORA", "ID Hora", kind="input", width=12, fmt="text", required=True, desc="Identificador único do apontamento (ex.: HR-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data do apontamento.", data_type="date"),
        col("ID_COLABORADOR", "ID Colaborador", kind="input", width=13, fmt="text", required=True, desc="Colaborador/prestador.", cf=[cf_fk("ID_COLABORADOR", "PES_COLABORADORES", "ID_COLABORADOR")], data_type="text", relation="PES_COLABORADORES.ID_COLABORADOR"),
        col("ID_PROJETO", "ID Projeto", kind="input", width=12, fmt="text", desc="Projeto relacionado (opcional).", cf=[cf_fk("ID_PROJETO", "PRJ_PROJETOS", "ID_PROJETO")], data_type="text", relation="PRJ_PROJETOS.ID_PROJETO"),
        col("ID_OS", "ID OS", kind="input", width=12, fmt="text", desc="Ordem de serviço relacionada (opcional).", cf=[cf_fk("ID_OS", "SRV_ORDENS", "ID_OS")], data_type="text", relation="SRV_ORDENS.ID_OS"),
        col("TIPO", "Tipo de hora", kind="input", width=12, fmt="text", validation=vlist("TIPO_HORA"), desc="Hora normal, extra, interna ou de projeto.", data_type="text"),
        col("HORAS", "Horas", kind="input", width=9, fmt="hours", validation=vnum(0), required=True, desc="Quantidade de horas.", data_type="number"),
        col("DESCRICAO", "Descrição", kind="input", width=30, desc="Atividade realizada.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=26, desc="Informações complementares.", data_type="text"),
        col("CUSTO_HORA", "Custo/hora (R$)", kind="formula", width=12, fmt="money",
            formula='=IF({c:ID_HORA}{r}="","",IFERROR(INDEX({rng:PES_COLABORADORES.CUSTO_MENSAL},MATCH({c:ID_COLABORADOR}{r},{rng:PES_COLABORADORES.ID_COLABORADOR},0))/(CFG_DIAS_UTEIS*8),0))',
            desc="Custo mensal ÷ (CFG_DIAS_UTEIS × 8 horas).", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_HORA}{r}="","",IFERROR({c:HORAS}{r}*{c:CUSTO_HORA}{r},0))', desc="Horas × custo/hora.", data_type="money"),
    ]
    return SheetDef("PES_HORAS", "APONTAMENTO DE HORAS", "pessoas",
                    "Horas trabalhadas por colaborador/prestador, com projeto/OS opcional e custo estimado pela taxa horária derivada do custo mensal.", cols, capacity=1500, tab_color="7A8594")


def sheet_pes_ausencias() -> SheetDef:
    cols = [
        col("ID_AUSENCIA", "ID Ausência", kind="input", width=12, fmt="text", required=True, desc="Identificador único da ausência (ex.: AU-0001).", data_type="text"),
        col("ID_COLABORADOR", "ID Colaborador", kind="input", width=13, fmt="text", required=True, desc="Colaborador ausente.", cf=[cf_fk("ID_COLABORADOR", "PES_COLABORADORES", "ID_COLABORADOR")], data_type="text", relation="PES_COLABORADORES.ID_COLABORADOR"),
        col("TIPO", "Tipo", kind="input", width=12, fmt="text", validation=vlist("TIPO_AUSENCIA"), required=True, desc="Férias, falta, atestado, licença, folga ou outro.", data_type="text"),
        col("DATA_INICIO", "Início", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Primeiro dia da ausência.", data_type="date"),
        col("DATA_FIM", "Fim", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Último dia da ausência.", data_type="date"),
        col("DIAS", "Dias", kind="formula", width=8, fmt="int",
            formula='=IF({c:ID_AUSENCIA}{r}="","",IF(AND(ISNUMBER({c:DATA_INICIO}{r}),ISNUMBER({c:DATA_FIM}{r}),{c:DATA_FIM}{r}>={c:DATA_INICIO}{r}),{c:DATA_FIM}{r}-{c:DATA_INICIO}{r}+1,""))',
            desc="Dias corridos inclusivos entre início e fim.", data_type="number"),
        col("MOTIVO", "Motivo", kind="input", width=30, desc="Motivo/observação.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=26, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("PES_AUSENCIAS", "AUSÊNCIAS", "pessoas", "Registro gerencial de férias, faltas, atestados, licenças e folgas. Não substitui controles legais/trabalhistas oficiais.", cols, capacity=500, tab_color="7A8594")


def sheet_pes_reembolsos() -> SheetDef:
    cols = [
        col("ID_REEMBOLSO", "ID Reembolso", kind="input", width=13, fmt="text", required=True, desc="Identificador único (ex.: RB-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data da despesa/solicitação.", data_type="date"),
        col("ID_COLABORADOR", "ID Colaborador", kind="input", width=13, fmt="text", required=True, desc="Colaborador/prestador.", cf=[cf_fk("ID_COLABORADOR", "PES_COLABORADORES", "ID_COLABORADOR")], data_type="text", relation="PES_COLABORADORES.ID_COLABORADOR"),
        col("TIPO", "Tipo", kind="input", width=14, fmt="text", validation=vlist("TIPO_REEMBOLSO"), required=True, desc="Reembolso, adiantamento, ajuda de custo ou outro.", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Descrição da despesa/adiantamento.", data_type="text"),
        col("VALOR", "Valor (R$)", kind="input", width=13, fmt="money", validation=vnum(0.01), required=True, desc="Valor solicitado.", data_type="money"),
        col("STATUS", "Situação", kind="input", width=12, fmt="text", validation=vlist("STATUS_REEMBOLSO"), required=True, desc="Situação do reembolso.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Pago"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Recusado")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Pendente"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DATA_PAGAMENTO", "Data do pagamento", kind="input", width=12, fmt="date", validation=vdate(), desc="Data do reembolso efetivo.", data_type="date"),
        col("COMPROVANTE", "Comprovante (caminho local)", kind="input", width=28, desc="Caminho local do comprovante.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=26, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("PES_REEMBOLSOS", "REEMBOLSOS E ADIANTAMENTOS", "pessoas", "Controle gerencial de reembolsos, adiantamentos e ajudas de custo, com situação e data de pagamento.", cols, capacity=500, tab_color="7A8594")


# ---------------------------------------------------------------------------
# DOCUMENTOS
# ---------------------------------------------------------------------------
def sheet_doc_documentos() -> SheetDef:
    cols = [
        col("ID_DOCUMENTO", "ID Documento", kind="input", width=13, fmt="text", required=True, desc="Identificador único do documento (ex.: DOC-0001).", data_type="text"),
        col("CATEGORIA", "Categoria", kind="input", width=15, fmt="text", validation=vlist("CATEGORIA_DOC"), required=True, desc="Categoria documental.", data_type="text"),
        col("TITULO", "Título / descrição", kind="input", width=30, required=True, desc="Título ou descrição do documento.", data_type="text"),
        col("PARTE_RELACIONADA", "Parte relacionada", kind="input", width=22, desc="Cliente, fornecedor, colaborador ou órgão relacionado.", data_type="text"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", desc="Cliente relacionado (opcional).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=12, fmt="text", desc="Fornecedor relacionado (opcional).", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("NUMERO", "Número do documento", kind="input", width=14, fmt="text", desc="Número/referência.", data_type="text"),
        col("DATA_EMISSAO", "Data de emissão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de emissão/assinatura.", data_type="date"),
        col("DATA_VALIDADE", "Validade / vencimento", kind="input", width=12, fmt="date", validation=vdate(), desc="Validade ou vencimento (opcional).", data_type="date"),
        col("ARQUIVO_LOCAL", "Arquivo local (caminho)", kind="input", width=30, desc="Caminho local do arquivo (ex.: C:\\Documentos\\contrato.pdf ou /home/usuario/contrato.pdf).", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Responsável pela guarda/renovação.", data_type="text"),
        col("ARQUIVADO", "Arquivado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para documentos arquivados (fora dos alertas).", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("DIAS_PARA_VENCER", "Dias para vencer", kind="formula", width=10, fmt="int",
            formula='=IF(OR({c:ID_DOCUMENTO}{r}="",NOT(ISNUMBER({c:DATA_VALIDADE}{r}))),"",{c:DATA_VALIDADE}{r}-DATA_REFERENCIA)', desc="Validade − data de referência.", data_type="number"),
        col("SITUACAO_DOC", "Situação", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_DOCUMENTO}{r}="","",IF({c:ARQUIVADO}{r}="Sim","Arquivado",IF(NOT(ISNUMBER({c:DATA_VALIDADE}{r})),"Sem validade",IF({c:DATA_VALIDADE}{r}<DATA_REFERENCIA,"Vencido",IF({c:DATA_VALIDADE}{r}<=DATA_REFERENCIA+CFG_ALERTA_DOC,"A vencer","Vigente")))))',
            desc="Vigente, A vencer, Vencido, Sem validade ou Arquivado.", data_type="text",
            cf=[CF(formula='{c:SITUACAO_DOC}5="Vencido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='{c:SITUACAO_DOC}5="A vencer"', fill=YEL_FILL, font_color=YEL_FONT),
                CF(formula='{c:SITUACAO_DOC}5="Vigente"', fill=GRN_FILL, font_color=GRN_FONT)]),
        col("LINK", "Abrir arquivo", kind="formula", width=12, fmt="text",
            formula='=IF({c:ID_DOCUMENTO}{r}="","",IF({c:ARQUIVO_LOCAL}{r}="","",HYPERLINK({c:ARQUIVO_LOCAL}{r},"Abrir")))',
            desc="Link local para o arquivo informado em ARQUIVO_LOCAL (quando preenchido).", data_type="text"),
    ]
    return SheetDef("DOC_DOCUMENTOS", "GESTÃO DOCUMENTAL", "documentos",
                    "Registro de contratos, propostas, comprovantes, certidões e documentos de clientes/fornecedores, com vencimentos, alertas e link local para o arquivo. Nenhum arquivo é enviado para a nuvem.", cols, capacity=600, tab_color="9AA4B2")


# ---------------------------------------------------------------------------
# FISCAL GERENCIAL
# ---------------------------------------------------------------------------
def sheet_fis_documentos() -> SheetDef:
    cols = [
        col("ID_DOC_FISCAL", "ID Documento fiscal", kind="input", width=13, fmt="text", required=True, desc="Identificador único do registro (ex.: DF-0001).", data_type="text"),
        col("TIPO", "Tipo", kind="input", width=10, fmt="text", validation=vlist("TIPO_DOC_FISCAL"), required=True, desc="NF-e, NFS-e, NFC-e, CT-e, Recibo ou Outro (apenas referência/controle).", data_type="text"),
        col("NUMERO", "Número", kind="input", width=12, fmt="text", desc="Número do documento.", data_type="text"),
        col("SERIE", "Série", kind="input", width=8, fmt="text", desc="Série.", data_type="text"),
        col("CHAVE_ACESSO", "Chave de acesso", kind="input", width=30, fmt="text", desc="Chave de acesso (44 dígitos) quando aplicável.", data_type="text"),
        col("DATA_EMISSAO", "Data de emissão", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de emissão do documento.", data_type="date"),
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=12, fmt="text", desc="Fornecedor/emitente relacionado (opcional).", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", desc="Cliente relacionado (opcional).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("ID_COMPRA", "ID Compra", kind="input", width=12, fmt="text", desc="Compra relacionada (opcional).", cf=[cf_fk("ID_COMPRA", "COM_COMPRAS", "ID_COMPRA")], data_type="text", relation="COM_COMPRAS.ID_COMPRA"),
        col("CNPJ_EMITENTE", "CNPJ do emitente", kind="input", width=16, fmt="text", desc="CNPJ do emitente (14 dígitos).", data_type="text"),
        col("VALOR_TOTAL", "Valor total (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Valor total do documento.", data_type="money"),
        col("BASE_CALCULO", "Base de cálculo (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Base de cálculo dos tributos.", data_type="money"),
        col("ICMS", "ICMS (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de ICMS destacado.", data_type="money"),
        col("ISS", "ISS (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de ISS destacado.", data_type="money"),
        col("PIS", "PIS (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de PIS.", data_type="money"),
        col("COFINS", "COFINS (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de COFINS.", data_type="money"),
        col("IRRF", "IRRF (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de IRRF retido.", data_type="money"),
        col("INSS", "INSS (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Valor de INSS retido.", data_type="money"),
        col("OUTROS_TRIBUTOS", "Outros tributos (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Outros tributos/encargos.", data_type="money"),
        col("STATUS", "Situação", kind="input", width=13, fmt="text", validation=vlist("STATUS_DOC_FISCAL"), required=True, desc="Situação do documento.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Recebido"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Cancelado",{c:STATUS}5="Denegado")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Em conferência"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("OBSERVACOES", "Observações", kind="input", width=26, desc="Informações complementares.", data_type="text"),
        col("TOTAL_TRIBUTOS", "Total de tributos (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_DOC_FISCAL}{r}="","",IFERROR({c:ICMS}{r},0)+IFERROR({c:ISS}{r},0)+IFERROR({c:PIS}{r},0)+IFERROR({c:COFINS}{r},0)+IFERROR({c:IRRF}{r},0)+IFERROR({c:INSS}{r},0)+IFERROR({c:OUTROS_TRIBUTOS}{r},0))',
            desc="Soma dos tributos destacados no documento.", data_type="money"),
        col("ALIQUOTA_EFETIVA", "Alíquota efetiva", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_DOC_FISCAL}{r}="",NOT(ISNUMBER({c:VALOR_TOTAL}{r})),{c:VALOR_TOTAL}{r}<=0),"",{c:TOTAL_TRIBUTOS}{r}/{c:VALOR_TOTAL}{r})',
            desc="Total de tributos ÷ valor total.", data_type="percent"),
    ]
    return SheetDef(
        "FIS_DOCUMENTOS", "DOCUMENTOS FISCAIS — CONTROLE GERENCIAL", "fiscal",
        "Registro gerencial de NF-e, NFS-e, NFC-e, CT-e e outros documentos recebidos/emitidos, com tributos destacados e alíquota efetiva. O Korvetlia Suite NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui a escrita fiscal oficial.",
        cols, capacity=600, tab_color="3C434F",
    )


def sheet_fis_obrigacoes() -> SheetDef:
    cols = [
        col("ID_OBRIGACAO", "ID Obrigação", kind="input", width=13, fmt="text", required=True, desc="Identificador único (ex.: OB-0001).", data_type="text"),
        col("TIPO", "Tipo", kind="input", width=13, fmt="text", validation=vlist("TIPO_OBRIGACAO"), required=True, desc="Tipo de obrigação tributária/gerencial.", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Descrição da obrigação.", data_type="text"),
        col("REGIME", "Regime tributário", kind="input", width=17, fmt="text", validation=vlist("REGIME_TRIBUTARIO"), desc="Regime aplicável.", data_type="text"),
        col("COMPETENCIA", "Competência", kind="input", width=11, fmt="date", validation=vdate(), desc="Mês de competência (qualquer data do mês).", data_type="date"),
        col("VENCIMENTO", "Vencimento", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de vencimento.", data_type="date"),
        col("VALOR_ESTIMADO", "Valor estimado (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Valor estimado/configurado da obrigação.", data_type="money"),
        col("DATA_PAGAMENTO", "Data do pagamento", kind="input", width=12, fmt="date", validation=vdate(), desc="Data do pagamento efetivo.", data_type="date"),
        col("VALOR_PAGO", "Valor pago (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Valor efetivamente pago.", data_type="money"),
        col("GUIA_ARQUIVO", "Guia (caminho local)", kind="input", width=28, desc="Caminho local da guia/comprovante.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("DIAS_PARA_VENCER", "Dias para vencer", kind="formula", width=10, fmt="int",
            formula='=IF(OR({c:ID_OBRIGACAO}{r}="",NOT(ISNUMBER({c:VENCIMENTO}{r}))),"",{c:VENCIMENTO}{r}-DATA_REFERENCIA)', desc="Vencimento − data de referência.", data_type="number"),
        col("SITUACAO", "Situação", kind="formula", width=12, fmt="text",
            formula='=IF({c:ID_OBRIGACAO}{r}="","",IF(ISNUMBER({c:DATA_PAGAMENTO}{r}),"Paga",IF(NOT(ISNUMBER({c:VENCIMENTO}{r})),"Pendente",IF({c:VENCIMENTO}{r}<DATA_REFERENCIA,"Atrasada",IF({c:VENCIMENTO}{r}<=DATA_REFERENCIA+CFG_ALERTA_OBRIG,"A vencer","Pendente")))))',
            desc="Paga, Atrasada, A vencer ou Pendente.", data_type="text",
            cf=[CF(formula='{c:SITUACAO}5="Atrasada"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='{c:SITUACAO}5="A vencer"', fill=YEL_FILL, font_color=YEL_FONT),
                CF(formula='{c:SITUACAO}5="Paga"', fill=GRN_FILL, font_color=GRN_FONT)]),
        col("LINK_GUIA", "Abrir guia", kind="formula", width=11, fmt="text",
            formula='=IF({c:ID_OBRIGACAO}{r}="","",IF({c:GUIA_ARQUIVO}{r}="","",HYPERLINK({c:GUIA_ARQUIVO}{r},"Abrir")))', desc="Link local para a guia/comprovante.", data_type="text"),
    ]
    return SheetDef(
        "FIS_OBRIGACOES", "OBRIGAÇÕES FISCAIS E GUIA DE CONTROLE", "fiscal",
        "Controle gerencial de obrigações tributárias, vencimentos, estimativas, pagamentos e guias locais. Não gera guias oficiais nem transmite declarações; valores e parâmetros devem ser validados por profissional contábil.",
        cols, capacity=300, tab_color="3C434F",
    )


def ops_sheets() -> list[SheetDef]:
    return [
        sheet_srv_ordens(), sheet_srv_apontamentos(), sheet_prj_projetos(), sheet_prj_tarefas(),
        sheet_pro_fichas(), sheet_pro_ordens(), sheet_pro_consumos(), sheet_mkt_campanhas(),
        sheet_pes_colaboradores(), sheet_pes_horas(), sheet_pes_ausencias(), sheet_pes_reembolsos(),
        sheet_doc_documentos(), sheet_fis_documentos(), sheet_fis_obrigacoes(),
    ]
