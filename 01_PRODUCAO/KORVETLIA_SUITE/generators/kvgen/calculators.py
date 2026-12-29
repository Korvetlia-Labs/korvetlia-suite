"""Central de Calculadoras Empresariais — 45 calculadoras independentes e integradas.

Cada calculadora é uma planilha própria com: dados de entrada, resultados,
memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas.
Todas as fórmulas são fórmulas reais de planilha, sem macros.
"""
from __future__ import annotations

import re

from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.hyperlink import Hyperlink

from . import styles as S
from .builder import add_internal_link
from .custom_common import new_custom, merge_set, paint, section_bar, protect
from .layout import Layout, _render
from .model import Validation
from .sheets_config import vnum, vpct

TOKEN_RE = re.compile(r"\{([^{}]+)\}")


def _fmt(formula: str, tokens: dict[str, str]) -> str:
    return _render(formula, tokens)


def I(key, label, unit, default, fmt, desc, min=0, max=None, options=None, example=None, step=None):
    return dict(key=key, label=label, unit=unit, default=default, fmt=fmt, desc=desc, min=min, max=max,
                options=options, example=example)


def O(key, label, unit, formula, fmt, desc, formula_text, bold=False):
    return dict(key=key, label=label, unit=unit, formula=formula, fmt=fmt, desc=desc, formula_text=formula_text, bold=bold)


def M(key, label, unit, formula, fmt, desc):
    return dict(key=key, label=label, unit=unit, formula=formula, fmt=fmt, desc=desc)


def C(code, sheet, title, category, objective, inputs, outputs, memory, interpretation, example, warnings):
    return dict(code=code, sheet=sheet, title=title, category=category, objective=objective, inputs=inputs,
                outputs=outputs, memory=memory, interpretation=interpretation, example=example, warnings=warnings)


CALCS = [
    # =====================================================================
    # COMERCIAL E PRECIFICAÇÃO (14)
    # =====================================================================
    C("C01", "C01_MARKUP", "Markup", "Comercial e precificação",
      "Calcula o preço de venda a partir do custo e do markup desejado, mostrando lucro e margem sobre a venda.",
      [I("custo", "Custo unitário", "R$", 100.0, "money", "Custo de aquisição ou produção por unidade.", example="100,00"),
       I("markup", "Markup desejado", "%", 0.40, "pct", "Percentual aplicado sobre o custo (não é margem sobre a venda).", max=None, example="40%")],
      [O("preco", "Preço de venda sugerido", "R$", "={custo}*(1+{markup})", "money", "Custo × (1 + markup).", "Preço = Custo × (1 + Markup)", bold=True),
       O("lucro", "Lucro bruto por unidade", "R$", "={preco}-{custo}", "money", "Preço − custo.", "Lucro = Preço − Custo"),
       O("margem", "Margem sobre a venda", "%", "=IF({preco}<=0,0,{lucro}/{preco})", "pct", "Lucro ÷ preço de venda.", "Margem = Lucro ÷ Preço")],
      [M("m_custo", "Custo informado", "R$", "={custo}", "money", "Ponto de partida."),
       M("m_acrescimo", "Valor adicionado ao custo", "R$", "={custo}*{markup}", "money", "Custo × markup.")],
      '=IF({markup}<0,"Markup negativo: o preço fica abaixo do custo.","Preço de venda de R$ "&ROUND({preco},2)&"; margem sobre a venda de "&ROUND({margem}*100,2)&"%.")',
      "Custo R$ 100,00 e markup de 40% resultam em preço de R$ 140,00; lucro de R$ 40,00 e margem sobre a venda de 28,57%.",
      ["Markup incide sobre o custo; margem incide sobre o preço. Não confunda os conceitos.",
       "Tributos, comissões, fretes e despesas variáveis devem ser considerados na formação do preço (ver C05 e C06)."]),

    C("C02", "C02_MARGEM_CONTRIB", "Margem de contribuição", "Comercial e precificação",
      "Apura a margem de contribuição unitária e total e estima o ponto de equilíbrio em unidades.",
      [I("preco", "Preço de venda unitário", "R$", 100.0, "money", "Preço líquido de venda por unidade."),
       I("custo_var", "Custo variável unitário", "R$", 60.0, "money", "Custo que varia com a quantidade vendida."),
       I("desp_var", "Despesas variáveis unitárias", "R$", 5.0, "money", "Comissões, taxas e fretes por unidade."),
       I("qtd", "Quantidade vendida", "un", 100.0, "qty", "Quantidade no período."),
       I("custos_fixos", "Custos e despesas fixos do período", "R$", 3500.0, "money", "Aluguéis, folha, software etc.")],
      [O("mc_unit", "Margem de contribuição unitária", "R$", "={preco}-{custo_var}-{desp_var}", "money", "Preço − custos variáveis − despesas variáveis.", "MC unit. = Preço − Custo variável − Despesas variáveis", bold=True),
       O("mc_total", "Margem de contribuição total", "R$", "={mc_unit}*{qtd}", "money", "Margem unitária × quantidade.", "MC total = MC unit. × Quantidade"),
       O("mc_pct", "Margem de contribuição (%)", "%", "=IF({preco}<=0,0,{mc_unit}/{preco})", "pct", "Margem unitária ÷ preço.", "MC % = MC unit. ÷ Preço"),
       O("pe_un", "Ponto de equilíbrio (unidades)", "un", '=IF({mc_unit}<=0,"",ROUNDUP({custos_fixos}/{mc_unit},0))', "qty", "Custos fixos ÷ margem de contribuição unitária.", "PE (un.) = Custos fixos ÷ MC unit."),
       O("pe_valor", "Ponto de equilíbrio (valor)", "R$", '=IF(ISNUMBER({pe_un}),{pe_un}*{preco},"")', "money", "Unidades de equilíbrio × preço.", "PE (R$) = PE (un.) × Preço")],
      [M("m_cv_total", "Custos e despesas variáveis totais", "R$", "=({custo_var}+{desp_var})*{qtd}", "money", "Variáveis por unidade × quantidade."),
       M("m_resultado", "Resultado antes dos custos fixos", "R$", "={preco}*{qtd}-{m_cv_total}", "money", "Receita − variáveis totais.")],
      '=IF({mc_unit}<=0,"A margem de contribuição é nula ou negativa: cada venda não cobre os custos variáveis e o ponto de equilíbrio não é atingível.",IF(ISNUMBER({pe_un}),"Cada unidade contribui com R$ "&ROUND({mc_unit},2)&". São necessárias "&{pe_un}&" unidades para cobrir os custos fixos.","Vendas atuais geram contribuição total de R$ "&ROUND({mc_total},2)&"."))',
      "Preço R$ 100,00, custo variável R$ 60,00, despesas variáveis R$ 5,00 e custos fixos R$ 3.500,00: MC unitária R$ 35,00 (35%) e ponto de equilíbrio de 100 unidades.",
      ["Classifique corretamente custos fixos e variáveis; a precisão do ponto de equilíbrio depende disso.",
       "O ponto de equilíbrio é arredondado para cima (unidades inteiras)."]),

    C("C03", "C03_MARGEM_BRUTA", "Margem bruta", "Comercial e precificação",
      "Calcula lucro bruto, margem bruta e markup a partir da receita líquida e do custo dos produtos/serviços vendidos.",
      [I("receita", "Receita líquida", "R$", 200000.0, "money", "Receita após deduções e descontos."),
       I("cmv", "Custo dos produtos/serviços vendidos", "R$", 120000.0, "money", "CMV/CSV do período.", max=None)],
      [O("lucro", "Lucro bruto", "R$", "={receita}-{cmv}", "money", "Receita líquida − custo.", "Lucro bruto = Receita líquida − CMV", bold=True),
       O("margem", "Margem bruta", "%", "=IF({receita}<=0,0,{lucro}/{receita})", "pct", "Lucro bruto ÷ receita líquida.", "Margem bruta = Lucro bruto ÷ Receita líquida"),
       O("markup", "Markup sobre o custo", "%", "=IF({cmv}<=0,0,{lucro}/{cmv})", "pct", "Lucro bruto ÷ custo.", "Markup = Lucro bruto ÷ CMV")],
      [M("m_receita_custo", "Relação receita/custo", "x", "=IF({cmv}>0,{receita}/{cmv},0)", "qty", "Quanto de receita cada R$ 1,00 de custo gera.")],
      '=IF({receita}<=0,"Receita líquida inválida ou zero.",IF({margem}>=0,"A operação retém "&ROUND({margem}*100,2)&"% da receita líquida após os custos diretos.","A operação vende abaixo do custo: margem bruta negativa de "&ROUND(ABS({margem})*100,2)&"%."))',
      "Receita líquida de R$ 200.000,00 e CMV de R$ 120.000,00 resultam em lucro bruto de R$ 80.000,00, margem bruta de 40% e markup de 66,67%.",
      ["Use receita líquida (após descontos, devoluções e tributos sobre venda) para comparar com o CMV.",
       "A margem bruta não considera despesas operacionais, financeiras ou impostos sobre o lucro."]),

    C("C04", "C04_MARGEM_LIQUIDA", "Margem líquida estimada", "Comercial e precificação",
      "Estima o lucro líquido e a margem líquida após custos, despesas e tributos sobre o lucro.",
      [I("receita", "Receita líquida", "R$", 200000.0, "money", "Receita líquida do período."),
       I("custos", "Custos totais", "R$", 120000.0, "money", "Custos diretos (CMV/CSV)."),
       I("despesas", "Despesas operacionais e financeiras", "R$", 50000.0, "money", "Despesas do período."),
       I("tributos", "Tributos sobre o lucro (estimativa)", "R$", 6000.0, "money", "IRPJ/CSLL ou estimativa configurável.")],
      [O("lucro_bruto", "Lucro bruto", "R$", "={receita}-{custos}", "money", "Receita − custos.", "Lucro bruto = Receita − Custos"),
       O("lucro_liquido", "Lucro líquido estimado", "R$", "={receita}-{custos}-{despesas}-{tributos}", "money", "Receita − custos − despesas − tributos.", "Lucro líquido = Receita − Custos − Despesas − Tributos", bold=True),
       O("margem_bruta", "Margem bruta", "%", "=IF({receita}<=0,0,{lucro_bruto}/{receita})", "pct", "Lucro bruto ÷ receita.", "Margem bruta = Lucro bruto ÷ Receita"),
       O("margem_liquida", "Margem líquida estimada", "%", "=IF({receita}<=0,0,{lucro_liquido}/{receita})", "pct", "Lucro líquido ÷ receita.", "Margem líquida = Lucro líquido ÷ Receita"),
       O("despesas_pct", "Despesas + tributos sobre a receita", "%", "=IF({receita}<=0,0,({despesas}+{tributos})/{receita})", "pct", "Peso das despesas e tributos na receita.", "(Despesas + Tributos) ÷ Receita")],
      [M("m_total_saidas", "Total de custos, despesas e tributos", "R$", "={custos}+{despesas}+{tributos}", "money", "Somatório das saídas deduzidas.")],
      '=IF({receita}<=0,"Receita inválida ou zero.",IF({lucro_liquido}>=0,"O lucro líquido estimado é R$ "&ROUND({lucro_liquido},2)&", equivalente a "&ROUND({margem_liquida}*100,2)&"% da receita líquida.","Prejuízo estimado de R$ "&ROUND(ABS({lucro_liquido}),2)&" no período."))',
      "Receita R$ 200.000,00, custos R$ 120.000,00, despesas R$ 50.000,00 e tributos R$ 6.000,00: lucro líquido R$ 24.000,00 e margem líquida de 12%.",
      ["Os tributos sobre o lucro são uma estimativa; confirme o cálculo com contador.",
       "Não inclui depreciação, resultado financeiro ou itens não recorrentes."]),

    C("C05", "C05_FORMACAO_PRECO", "Formação de preço por dentro", "Comercial e precificação",
      "Calcula o preço de venda necessário para cobrir custo, despesas, tributos, comissão e a margem desejada (% sobre o preço).",
      [I("custo", "Custo unitário", "R$", 100.0, "money", "Custo de aquisição/produção por unidade."),
       I("despesas_pct", "Despesas operacionais (% do preço)", "%", 0.10, "pct", "Peso das despesas sobre o preço de venda.", max=0.99),
       I("tributos_pct", "Tributos sobre a venda (% do preço)", "%", 0.08, "pct", "Alíquota estimada incidente sobre o preço.", max=0.99),
       I("comissao_pct", "Comissão (% do preço)", "%", 0.05, "pct", "Comissão de vendas.", max=0.99),
       I("margem_pct", "Margem desejada (% do preço)", "%", 0.20, "pct", "Lucro desejado como percentual do preço.", max=0.99)],
      [O("deducoes", "Total de deduções (% do preço)", "%", "={despesas_pct}+{tributos_pct}+{comissao_pct}+{margem_pct}", "pct", "Soma dos percentuais que incidem sobre o preço.", "Deduções % = Despesas + Tributos + Comissão + Margem", bold=True),
       O("preco", "Preço de venda sugerido", "R$", '=IF({deducoes}>=1,"",{custo}/(1-{deducoes}))', "money", "Custo ÷ (1 − deduções).", "Preço = Custo ÷ (1 − Deduções %)"),
       O("valor_deducoes", "Valor das deduções", "R$", '=IF(ISNUMBER({preco}),{preco}*{deducoes},"")', "money", "Preço × deduções %.", "Deduções (R$) = Preço × Deduções %"),
       O("lucro", "Lucro desejado por unidade", "R$", '=IF(ISNUMBER({preco}),{preco}*{margem_pct},"")', "money", "Preço × margem desejada.", "Lucro = Preço × Margem %"),
       O("markup", "Markup implícito", "%", '=IF(OR(NOT(ISNUMBER({preco})),{custo}<=0),"",({preco}-{custo})/{custo})', "pct", "Margem sobre o custo equivalente.", "Markup = (Preço − Custo) ÷ Custo")],
      [M("m_soma_pct", "Soma dos percentuais sobre o preço", "%", "={despesas_pct}+{tributos_pct}+{comissao_pct}+{margem_pct}", "pct", "Se ≥ 100%, não há preço possível."),
       M("m_fator", "Fator aplicável ao custo", "x", '=IF({m_soma_pct}>=1,"",1/(1-{m_soma_pct}))', "qty", "1 ÷ (1 − soma dos percentuais).")],
      '=IF({deducoes}>=1,"A soma de despesas, tributos, comissão e margem é igual ou superior a 100% do preço: não existe preço de venda capaz de cobrir todos os percentuais.","Preço sugerido: R$ "&ROUND({preco},2)&" (markup de "&ROUND({markup}*100,2)&"%). O lucro desejado representa R$ "&ROUND({lucro},2)&" por unidade.")',
      "Custo R$ 100,00, despesas 10%, tributos 8%, comissão 5% e margem 20%: deduções 43% e preço de R$ 175,44.",
      ["Percentuais incidentes sobre o preço (por dentro) exigem divisão por (1 − soma). Não use markup simples nesse caso.",
       "Alíquotas e despesas são premissas do usuário; valide a carga tributária com profissional habilitado."]),

    C("C06", "C06_PRECO_MINIMO", "Preço mínimo", "Comercial e precificação",
      "Determina o preço mínimo que cobre custo, despesas variáveis, tributos, comissão e a margem mínima aceitável.",
      [I("custo", "Custo unitário", "R$", 100.0, "money", "Custo de aquisição/produção."),
       I("desp_var", "Despesas variáveis unitárias", "R$", 5.0, "money", "Frete, embalagem e outras despesas por unidade."),
       I("tributos_pct", "Tributos sobre a venda", "%", 0.08, "pct", "Percentual estimado sobre o preço.", max=0.99),
       I("comissao_pct", "Comissão", "%", 0.05, "pct", "Percentual sobre o preço.", max=0.99),
       I("margem_min", "Margem mínima aceitável", "%", 0.10, "pct", "Margem mínima sobre o preço.", max=0.99),
       I("preco_tabela", "Preço de tabela praticado", "R$", 150.0, "money", "Preço cheio de venda para calcular o desconto máximo.")],
      [O("soma_pct", "Total de percentuais sobre o preço", "%", "={tributos_pct}+{comissao_pct}+{margem_min}", "pct", "Soma dos percentuais.", "Soma % = Tributos + Comissão + Margem mínima", bold=True),
       O("preco_min", "Preço mínimo", "R$", '=IF({soma_pct}>=1,"",({custo}+{desp_var})/(1-{soma_pct}))', "money", "(Custo + despesas variáveis) ÷ (1 − soma %).", "Preço mínimo = (Custo + Desp. variáveis) ÷ (1 − Soma %)"),
       O("margem_valor", "Margem mínima em valor", "R$", '=IF(ISNUMBER({preco_min}),{preco_min}*{margem_min},"")', "money", "Preço mínimo × margem mínima.", "Margem (R$) = Preço mínimo × Margem mínima"),
       O("desconto_max", "Desconto máximo sobre o preço de tabela", "%", '=IF(OR(NOT(ISNUMBER({preco_min})),{preco_tabela}<=0),"",MAX(0,1-{preco_min}/{preco_tabela}))', "pct", "Quanto o preço de tabela pode cair antes de atingir o preço mínimo.", "Desconto máx. = 1 − (Preço mínimo ÷ Preço de tabela)")],
      [M("m_base", "Base de custo a cobrir", "R$", "={custo}+{desp_var}", "money", "Custo + despesas variáveis."),
       M("m_disponivel", "Fração do preço disponível", "%", "=1-{soma_pct}", "pct", "Parte do preço que sobra para cobrir custo e despesas.")],
      '=IF({soma_pct}>=1,"A soma de tributos, comissão e margem mínima atinge ou supera 100%: preço mínimo inviável.","O preço mínimo é R$ "&ROUND({preco_min},2)&". Abaixo disso a operação não cobre custos, despesas variáveis e a margem mínima. Sobre um preço de tabela de R$ "&ROUND({preco_tabela},2)&", o desconto máximo é de "&ROUND(IF(ISNUMBER({desconto_max}),{desconto_max}*100,0),2)&"%.")',
      "Custo R$ 100,00, despesas variáveis R$ 5,00, tributos 8%, comissão 5%, margem mínima 10% e preço de tabela R$ 150,00: preço mínimo de R$ 136,36 e desconto máximo de 9,09%.",
      ["O preço mínimo é um piso gerencial; descontos comerciais nunca devem levá-lo abaixo desse valor sem decisão explícita.",
       "A margem mínima é premissa da empresa, não uma regra contábil."]),

    C("C07", "C07_PRECO_SUGERIDO", "Preço de venda sugerido (com frete)", "Comercial e precificação",
      "Sugere o preço de venda a partir do custo, frete unitário, percentuais incidentes sobre o preço e lucro desejado.",
      [I("custo", "Custo unitário", "R$", 80.0, "money", "Custo do produto/serviço."),
       I("frete", "Frete/despesa direta unitária", "R$", 5.0, "money", "Frete ou despesa diretamente atribuível à unidade."),
       I("despesas_pct", "Despesas (% do preço)", "%", 0.08, "pct", "Despesas operacionais rateadas.", max=0.95),
       I("tributos_pct", "Tributos (% do preço)", "%", 0.08, "pct", "Tributos sobre a venda.", max=0.95),
       I("comissao_pct", "Comissão (% do preço)", "%", 0.05, "pct", "Comissão de vendas.", max=0.95),
       I("lucro_pct", "Lucro desejado (% do preço)", "%", 0.15, "pct", "Margem de lucro desejada.", max=0.95)],
      [O("total_pct", "Total de percentuais", "%", "={despesas_pct}+{tributos_pct}+{comissao_pct}+{lucro_pct}", "pct", "Soma dos percentuais sobre o preço.", "Total % = Despesas + Tributos + Comissão + Lucro", bold=True),
       O("preco", "Preço de venda sugerido", "R$", '=IF({total_pct}>=1,"",({custo}+{frete})/(1-{total_pct}))', "money", "(Custo + frete) ÷ (1 − total %).", "Preço = (Custo + Frete) ÷ (1 − Total %)"),
       O("lucro_valor", "Lucro por unidade", "R$", '=IF(ISNUMBER({preco}),{preco}*{lucro_pct},"")', "money", "Preço × lucro %.", "Lucro = Preço × Lucro %"),
       O("markup", "Markup sobre o custo", "%", '=IF(OR(NOT(ISNUMBER({preco})),{custo}<=0),"",({preco}-{custo})/{custo})', "pct", "Lucro/preço vs custo.", "Markup = (Preço − Custo) ÷ Custo")],
      [M("m_custo_total", "Custo + frete", "R$", "={custo}+{frete}", "money", "Base a recuperar."),
       M("m_disponivel", "Fração do preço para cobrir custo e frete", "%", "=1-{total_pct}", "pct", "1 − total %.")],
      '=IF({total_pct}>=1,"Os percentuais somam 100% ou mais: preço inviável.","Preço sugerido: R$ "&ROUND({preco},2)&", com lucro de R$ "&ROUND({lucro_valor},2)&" por unidade ("&ROUND({lucro_pct}*100,2)&"% do preço).")',
      "Custo R$ 80,00, frete R$ 5,00, despesas 8%, tributos 8%, comissão 5% e lucro 15%: total 36% e preço de R$ 132,81.",
      ["Despesas e tributos percentuais são premissas; ajuste conforme o regime e o contrato.",
       "Se o mercado não aceitar o preço sugerido, revise custos, despesas ou margem — não reduzir silenciosamente a premissa."]),

    C("C08", "C08_DESCONTOS", "Descontos e impacto no lucro", "Comercial e precificação",
      "Calcula o valor do desconto, o preço final e o impacto no lucro em relação à venda sem desconto.",
      [I("valor", "Valor de venda sem desconto", "R$", 1000.0, "money", "Preço de tabela total."),
       I("desconto_pct", "Desconto concedido", "%", 0.10, "pct", "Percentual de desconto sobre o valor.", max=0.99),
       I("custo", "Custo total da venda", "R$", 600.0, "money", "Custo dos itens vendidos.")],
      [O("desconto_valor", "Valor do desconto", "R$", "={valor}*{desconto_pct}", "money", "Valor × desconto %.", "Desconto = Valor × Desconto %", bold=True),
       O("valor_final", "Valor final com desconto", "R$", "={valor}-{desconto_valor}", "money", "Valor − desconto.", "Valor final = Valor − Desconto"),
       O("lucro_antes", "Lucro antes do desconto", "R$", "={valor}-{custo}", "money", "Valor − custo.", "Lucro antes = Valor − Custo"),
       O("lucro_depois", "Lucro após o desconto", "R$", "={valor_final}-{custo}", "money", "Valor final − custo.", "Lucro depois = Valor final − Custo"),
       O("queda_lucro", "Queda no lucro", "%", "=IF({lucro_antes}<=0,0,({lucro_antes}-{lucro_depois})/{lucro_antes})", "pct", "Quanto do lucro foi consumido pelo desconto.", "Queda = (Lucro antes − Lucro depois) ÷ Lucro antes"),
       O("margem_depois", "Margem após desconto", "%", "=IF({valor_final}<=0,0,{lucro_depois}/{valor_final})", "pct", "Lucro depois ÷ valor final.", "Margem = Lucro depois ÷ Valor final")],
      [M("m_perda_receita", "Receita sacrificada", "R$", "={desconto_valor}", "money", "Valor que deixou de entrar.")],
      '=IF({lucro_depois}<0,"O desconto torna a venda prejuízo: lucro de R$ "&ROUND({lucro_depois},2)&".","O desconto de "&ROUND({desconto_pct}*100,2)&"% reduz o lucro em "&ROUND({queda_lucro}*100,2)&"%. Lucro após o desconto: R$ "&ROUND({lucro_depois},2)&".")',
      "Venda de R$ 1.000,00 com custo de R$ 600,00 e desconto de 10%: valor final R$ 900,00 e lucro de R$ 300,00 (queda de 25% no lucro).",
      ["Descontos percentuais têm efeito ampliado sobre o lucro; avalie sempre o impacto em reais e a margem resultante.",
       "Descontos acima de CFG_DESCONTO_MAXIMO (parâmetro gerencial) devem ter aprovação."]),

    C("C09", "C09_ACRESCIMOS", "Acréscimos e juros", "Comercial e precificação",
      "Calcula acréscimos percentuais e fixos sobre um valor, valor final e percentual efetivo.",
      [I("valor", "Valor original", "R$", 500.0, "money", "Valor base."),
       I("acrescimo_pct", "Acréscimo percentual", "%", 0.10, "pct", "Percentual de acréscimo.", max=None),
       I("acrescimo_fixo", "Acréscimo fixo", "R$", 20.0, "money", "Valor fixo adicionado (juros, multa, tarifa).")],
      [O("acrescimo_perc_valor", "Acréscimo percentual (R$)", "R$", "={valor}*{acrescimo_pct}", "money", "Valor × percentual.", "Acréscimo % = Valor × Percentual", bold=True),
       O("acrescimo_total", "Acréscimo total (R$)", "R$", "={acrescimo_perc_valor}+{acrescimo_fixo}", "money", "Percentual + fixo.", "Acréscimo total = Acréscimo % + Fixo"),
       O("valor_final", "Valor final", "R$", "={valor}+{acrescimo_total}", "money", "Valor original + acréscimos.", "Valor final = Valor + Acréscimo total"),
       O("pct_efetivo", "Percentual efetivo de acréscimo", "%", "=IF({valor}<=0,0,{acrescimo_total}/{valor})", "pct", "Acréscimo total ÷ valor original.", "Percentual efetivo = Acréscimo total ÷ Valor")],
      [M("m_base", "Valor base", "R$", "={valor}", "money", "Valor de referência.")],
      '="O valor final é R$ "&ROUND({valor_final},2)&", equivalente a um acréscimo efetivo de "&ROUND({pct_efetivo}*100,2)&"% sobre o valor original."',
      "Valor R$ 500,00 com acréscimo de 10% e R$ 20,00 fixos: acréscimo total R$ 70,00, valor final R$ 570,00 (14% efetivos).",
      ["Encargos por atraso devem observar o contrato e a legislação aplicável; esta calculadora é apenas aritmética."]),

    C("C10", "C10_COMISSOES", "Comissões", "Comercial e precificação",
      "Calcula comissão sobre vendas, valor líquido para a empresa e participação percentual.",
      [I("valor", "Valor da venda", "R$", 10000.0, "money", "Base de cálculo da comissão."),
       I("comissao_pct", "Percentual de comissão", "%", 0.05, "pct", "Percentual devido ao vendedor.", max=0.5),
       I("vendas", "Quantidade de vendas", "un", 1.0, "qty", "Número de vendas para totalizar.", min=1)],
      [O("comissao_un", "Comissão por venda", "R$", "={valor}*{comissao_pct}", "money", "Valor × percentual.", "Comissão = Valor × Percentual", bold=True),
       O("comissao_total", "Comissão total", "R$", "={comissao_un}*{vendas}", "money", "Comissão por venda × quantidade.", "Comissão total = Comissão × Vendas"),
       O("liquido", "Valor líquido para a empresa (por venda)", "R$", "={valor}-{comissao_un}", "money", "Venda − comissão.", "Líquido = Venda − Comissão")],
      [M("m_base_total", "Base total de vendas", "R$", "={valor}*{vendas}", "money", "Valor × quantidade."),
       M("m_pct_liquido", "Percentual líquido", "%", "=1-{comissao_pct}", "pct", "1 − comissão %.")],
      '="Comissão de R$ "&ROUND({comissao_total},2)&" sobre "&{vendas}&" venda(s), representando "&ROUND({comissao_pct}*100,2)&"% da base. A empresa retém R$ "&ROUND({liquido},2)&" por venda antes de custos e tributos."',
      "Venda de R$ 10.000,00 com comissão de 5%: comissão de R$ 500,00 e líquido de R$ 9.500,00.",
      ["A base de comissão deve estar definida em contrato ou política comercial (venda bruta, receita líquida ou recebimento).",
       "Comissão não é despesa dedutível automaticamente; trate os aspectos tributários com contador."]),

    C("C11", "C11_TAXAS_PAGTO", "Taxas de meios de pagamento", "Comercial e precificação",
      "Apura a taxa total, o valor líquido recebido e o custo de antecipação de uma transação.",
      [I("valor", "Valor da transação", "R$", 1000.0, "money", "Valor bruto cobrado do cliente."),
       I("taxa_pct", "Taxa percentual", "%", 0.03, "pct", "Taxa da adquirente/meio de pagamento.", max=0.5),
       I("taxa_fixa", "Taxa fixa por transação", "R$", 1.0, "money", "Tarifa fixa."),
       I("prazo_dias", "Prazo de recebimento (dias)", "dias", 30.0, "int", "Prazo para liquidação.", max=365),
       I("antecip_pct_mes", "Taxa de antecipação (% ao mês)", "%", 0.015, "pct", "Taxa mensal para antecipar.", max=0.5)],
      [O("taxa_total", "Taxa total (R$)", "R$", "={valor}*{taxa_pct}+{taxa_fixa}", "money", "Valor × taxa % + taxa fixa.", "Taxa total = Valor × Taxa % + Fixa", bold=True),
       O("liquido", "Valor líquido sem antecipação", "R$", "={valor}-{taxa_total}", "money", "Valor − taxa total.", "Líquido = Valor − Taxa total"),
       O("taxa_efetiva", "Taxa efetiva", "%", "=IF({valor}<=0,0,{taxa_total}/{valor})", "pct", "Taxa total ÷ valor.", "Taxa efetiva = Taxa total ÷ Valor"),
       O("custo_antecip", "Custo de antecipação (R$)", "R$", '={liquido}*{antecip_pct_mes}*({prazo_dias}/30)', "money", "Líquido × taxa mensal × prazo em meses.", "Custo antecip. = Líquido × Taxa mensal × (Dias ÷ 30)"),
       O("liquido_antecip", "Valor líquido com antecipação", "R$", "={liquido}-{custo_antecip}", "money", "Líquido − custo de antecipação.", "Líquido antecipado = Líquido − Custo antecip."),
       O("taxa_total_antecip", "Custo total sobre a transação (com antecipação)", "%", "=IF({valor}<=0,0,({valor}-{liquido_antecip})/{valor})", "pct", "Quanto a transação custa no total.", "(Valor − Líquido antecipado) ÷ Valor")],
      [M("m_recebido", "Recebível líquido", "R$", "={liquido}", "money", "Valor após taxas."),
       M("m_prazo_meses", "Prazo em meses", "meses", "={prazo_dias}/30", "qty", "Prazo convertido em meses de 30 dias.")],
      '="Taxa total de R$ "&ROUND({taxa_total},2)&" ("&ROUND({taxa_efetiva}*100,2)&"%). O líquido é R$ "&ROUND({liquido},2)&"; com antecipação, R$ "&ROUND({liquido_antecip},2)&"."',
      "Transação de R$ 1.000,00, taxa de 3% + R$ 1,00, prazo de 30 dias e antecipação de 1,5% ao mês: taxa total R$ 31,00, líquido R$ 969,00 e líquido antecipado R$ 954,47.",
      ["Confirme as taxas reais no contrato da adquirente; valores aqui são configuráveis.",
       "A antecipação é calculada de forma linear (taxa mensal × prazo/30); instituições podem usar outro critério."]),

    C("C12", "C12_COMPARA_PRECOS", "Comparação de preços de fornecedores", "Comercial e precificação",
      "Compara duas propostas considerando preço, frete e prazo, trazendo os valores a valor presente.",
      [I("preco_a", "Preço unitário — Fornecedor A", "R$", 1000.0, "money", "Preço do produto/serviço A."),
       I("frete_a", "Frete — A", "R$", 50.0, "money", "Frete/despesas A."),
       I("prazo_a", "Prazo de entrega — A (dias)", "dias", 30.0, "int", "Prazo em dias.", max=3650),
       I("preco_b", "Preço unitário — Fornecedor B", "R$", 980.0, "money", "Preço do produto/serviço B."),
       I("frete_b", "Frete — B", "R$", 80.0, "money", "Frete/despesas B."),
       I("prazo_b", "Prazo de entrega — B (dias)", "dias", 60.0, "int", "Prazo em dias.", max=3650),
       I("taxa_vp", "Taxa de desconto mensal", "%", 0.01, "pct", "Custo do dinheiro no tempo.", max=0.5)],
      [O("total_a", "Custo total — A (R$)", "R$", "={preco_a}+{frete_a}", "money", "Preço + frete.", "Total = Preço + Frete", bold=True),
       O("total_b", "Custo total — B (R$)", "R$", "={preco_b}+{frete_b}", "money", "Preço + frete.", "Total = Preço + Frete"),
       O("vp_a", "Valor presente — A (R$)", "R$", "={total_a}/(1+{taxa_vp})^({prazo_a}/30)", "money", "Total ÷ (1 + taxa)^(prazo/30).", "VP = Total ÷ (1 + Taxa)^(Prazo ÷ 30)"),
       O("vp_b", "Valor presente — B (R$)", "R$", "={total_b}/(1+{taxa_vp})^({prazo_b}/30)", "money", "Total ÷ (1 + taxa)^(prazo/30).", "VP = Total ÷ (1 + Taxa)^(Prazo ÷ 30)"),
       O("melhor", "Melhor opção a valor presente", "texto", '=IF({vp_a}<={vp_b},"Fornecedor A","Fornecedor B")', "text", "Menor valor presente.", "Melhor = menor VP"),
       O("economia_vp", "Economia da melhor opção (R$)", "R$", "=ABS({vp_a}-{vp_b})", "money", "Diferença absoluta entre os VPs.", "Economia = |VP A − VP B|")],
      [M("m_dif_nominal", "Diferença nominal (A − B)", "R$", "={total_a}-{total_b}", "money", "Comparação sem valor do dinheiro no tempo."),
       M("m_dif_prazo", "Diferença de prazo (dias)", "dias", "={prazo_b}-{prazo_a}", "int", "B − A. Positivo significa que B entrega depois.")],
      '="A melhor opção a valor presente é o "&{melhor}&", com economia estimada de R$ "&ROUND({economia_vp},2)&" em relação à outra proposta. Custo nominal: A R$ "&ROUND({total_a},2)&" e B R$ "&ROUND({total_b},2)&"."',
      "A: R$ 1.000,00 + R$ 50,00 em 30 dias; B: R$ 980,00 + R$ 80,00 em 60 dias; taxa 1% ao mês. VP A = R$ 1.039,60 e VP B = R$ 1.039,11 → B é ligeiramente melhor (economia de R$ 0,49).",
      ["A comparação usa taxa de desconto informada; mudanças na taxa podem inverter o resultado.",
       "Não considera qualidade, risco de atraso, garantia ou condições de pagamento — avalie esses critérios qualitativamente."]),

    C("C13", "C13_RENT_PRODUTO", "Rentabilidade por produto", "Comercial e precificação",
      "Apura receita, custo, lucro, margem, lucro por unidade e ROI de um produto.",
      [I("preco", "Preço de venda unitário", "R$", 80.0, "money", "Preço líquido por unidade."),
       I("custo", "Custo unitário", "R$", 50.0, "money", "Custo de aquisição/produção."),
       I("qtd", "Quantidade vendida", "un", 200.0, "qty", "Quantidade no período."),
       I("despesas", "Despesas variáveis totais", "R$", 0.0, "money", "Despesas adicionais do período (opcional).")],
      [O("receita", "Receita total", "R$", "={preco}*{qtd}", "money", "Preço × quantidade.", "Receita = Preço × Quantidade", bold=True),
       O("custo_total", "Custo total", "R$", "={custo}*{qtd}", "money", "Custo × quantidade.", "Custo total = Custo × Quantidade"),
       O("lucro", "Lucro total", "R$", "={receita}-{custo_total}-{despesas}", "money", "Receita − custo total − despesas.", "Lucro = Receita − Custo total − Despesas"),
       O("margem", "Margem", "%", "=IF({receita}<=0,0,{lucro}/{receita})", "pct", "Lucro ÷ receita.", "Margem = Lucro ÷ Receita"),
       O("lucro_unit", "Lucro por unidade", "R$", "=IF({qtd}<=0,0,{lucro}/{qtd})", "money", "Lucro ÷ quantidade.", "Lucro unit. = Lucro ÷ Quantidade"),
       O("roi", "ROI sobre o custo", "%", "=IF({custo_total}<=0,0,{lucro}/{custo_total})", "pct", "Lucro ÷ custo total.", "ROI = Lucro ÷ Custo total")],
      [M("m_custo_unit_desp", "Despesas por unidade", "R$", "=IF({qtd}>0,{despesas}/{qtd},0)", "money", "Despesas totais ÷ quantidade.")],
      '=IF({lucro}>=0,"O produto gera lucro de R$ "&ROUND({lucro},2)&" no período ("&ROUND({margem}*100,2)&"% de margem e ROI de "&ROUND({roi}*100,2)&"% sobre o custo).","O produto gera prejuízo de R$ "&ROUND(ABS({lucro}),2)&" no período.")',
      "Preço R$ 80,00, custo R$ 50,00 e 200 unidades: receita R$ 16.000,00, custo R$ 10.000,00, lucro R$ 6.000,00, margem 37,5% e ROI 60%.",
      ["Despesas fixas rateadas devem ser informadas em 'despesas variáveis totais' se você quiser avaliar o lucro após rateio.",
       "Preço e custo devem estar na mesma unidade (por unidade vendida)."]),

    C("C14", "C14_RENT_SERVICO", "Rentabilidade por serviço", "Comercial e precificação",
      "Calcula custo, lucro, margem e lucro por hora de um serviço, considerando horas, materiais e deslocamento.",
      [I("preco", "Preço cobrado do cliente", "R$", 5000.0, "money", "Receita total do serviço."),
       I("horas", "Horas trabalhadas", "h", 40.0, "hours", "Horas dedicadas ao serviço.", min=0.1),
       I("custo_hora", "Custo por hora", "R$", 60.0, "money", "Custo hora da equipe."),
       I("materiais", "Materiais", "R$", 800.0, "money", "Custo de materiais."),
       I("deslocamento", "Deslocamento e outros custos", "R$", 200.0, "money", "Custos diretos adicionais.")],
      [O("custo_total", "Custo total", "R$", "={horas}*{custo_hora}+{materiais}+{deslocamento}", "money", "Horas × custo hora + materiais + deslocamento.", "Custo total = Horas × Custo/hora + Materiais + Deslocamento", bold=True),
       O("lucro", "Lucro", "R$", "={preco}-{custo_total}", "money", "Preço − custo total.", "Lucro = Preço − Custo total"),
       O("margem", "Margem", "%", "=IF({preco}<=0,0,{lucro}/{preco})", "pct", "Lucro ÷ preço.", "Margem = Lucro ÷ Preço"),
       O("lucro_hora", "Lucro por hora", "R$", "={lucro}/{horas}", "money", "Lucro ÷ horas.", "Lucro/hora = Lucro ÷ Horas"),
       O("preco_hora", "Preço por hora efetivo", "R$", "={preco}/{horas}", "money", "Preço ÷ horas.", "Preço/hora = Preço ÷ Horas"),
       O("custo_hora_total", "Custo por hora total", "R$", "={custo_total}/{horas}", "money", "Custo total ÷ horas.", "Custo/hora total = Custo total ÷ Horas")],
      [M("m_custo_horas", "Custo da mão de obra", "R$", "={horas}*{custo_hora}", "money", "Horas × custo hora.")],
      '=IF({lucro}>=0,"O serviço gera lucro de R$ "&ROUND({lucro},2)&" (margem de "&ROUND({margem}*100,2)&"%) e lucro de R$ "&ROUND({lucro_hora},2)&" por hora trabalhada.","O serviço gera prejuízo de R$ "&ROUND(ABS({lucro}),2)&" — revise preço, horas ou custos.")',
      "Preço R$ 5.000,00, 40 horas, custo hora R$ 60,00, materiais R$ 800,00 e deslocamento R$ 200,00: custo total R$ 3.400,00, lucro R$ 1.600,00, margem 32% e lucro/hora R$ 40,00.",
      ["Se o serviço consumir mais horas do que o estimado, o lucro por hora cai rapidamente.",
       "Materiais e deslocamento devem ser custos reais, sem impostos recuperáveis incluídos."]),

    # =====================================================================
    # FINANCEIRAS (16)
    # =====================================================================
    C("F01", "F01_JUROS_SIMPLES", "Juros simples", "Financeiras",
      "Calcula juros simples, montante e fator de juros para um capital, taxa mensal e prazo em meses.",
      [I("capital", "Capital inicial", "R$", 10000.0, "money", "Valor principal."),
       I("taxa", "Taxa de juros mensal", "%", 0.015, "pct", "Taxa ao mês.", max=1),
       I("prazo", "Prazo (meses)", "meses", 12.0, "qty", "Prazo em meses.")],
      [O("juros", "Juros", "R$", "={capital}*{taxa}*{prazo}", "money", "Capital × taxa × prazo.", "Juros = Capital × Taxa × Prazo", bold=True),
       O("montante", "Montante final", "R$", "={capital}+{juros}", "money", "Capital + juros.", "Montante = Capital + Juros"),
       O("fator", "Fator de juros", "x", "=IF({capital}<=0,0,{montante}/{capital})", "qty", "Montante ÷ capital.", "Fator = Montante ÷ Capital"),
       O("juros_mes", "Juros por mês", "R$", "={capital}*{taxa}", "money", "Juros de um mês.", "Juros/mês = Capital × Taxa")],
      [M("m_taxa_periodo", "Taxa total do período", "%", "={taxa}*{prazo}", "pct", "Taxa mensal × prazo (linear).")],
      '="Juros simples de R$ "&ROUND({juros},2)&" em "&{prazo}&" meses, gerando montante de R$ "&ROUND({montante},2)&" (fator de "&ROUND({fator},4)&")."',
      "Capital R$ 10.000,00, taxa 1,5% ao mês e prazo de 12 meses: juros de R$ 1.800,00 e montante de R$ 11.800,00.",
      ["Juros simples incidem sempre sobre o capital inicial; não há capitalização.",
       "A taxa e o prazo devem estar na mesma unidade (mensal)."]),

    C("F02", "F02_JUROS_COMPOSTOS", "Juros compostos", "Financeiras",
      "Calcula montante e juros compostos com capital inicial e aportes mensais opcionais.",
      [I("capital", "Capital inicial", "R$", 10000.0, "money", "Valor aplicado no início."),
       I("taxa", "Taxa de juros mensal", "%", 0.01, "pct", "Taxa ao mês.", max=1),
       I("prazo", "Prazo (meses)", "meses", 12.0, "int", "Número de meses.", min=0, max=600),
       I("aporte", "Aporte mensal", "R$", 0.0, "money", "Valor aplicado ao final de cada mês (opcional).")],
      [O("saldo_aporte", "Total de aportes", "R$", "={aporte}*{prazo}", "money", "Aporte mensal × prazo.", "Aportes = Aporte × Prazo", bold=True),
       O("montante", "Montante final", "R$", "={capital}*(1+{taxa})^{prazo}+IF({taxa}=0,{aporte}*{prazo},{aporte}*(((1+{taxa})^{prazo}-1)/{taxa}))", "money", "Capital capitalizado + valor futuro dos aportes.", "M = C×(1+i)^n + A×[((1+i)^n − 1) ÷ i]"),
       O("juros", "Juros ganhos", "R$", "={montante}-{capital}-{saldo_aporte}", "money", "Montante − capital − aportes.", "Juros = Montante − Capital − Aportes"),
       O("total_investido", "Total investido", "R$", "={capital}+{saldo_aporte}", "money", "Capital + aportes.", "Total investido = Capital + Aportes")],
      [M("m_fator", "Fator de capitalização", "x", "=(1+{taxa})^{prazo}", "qty", "(1 + taxa)^prazo."),
       M("m_juros_capital", "Juros do capital inicial", "R$", "={capital}*((1+{taxa})^{prazo}-1)", "money", "Capital × ((1+i)^n − 1).")],
      '="Montante de R$ "&ROUND({montante},2)&" após "&{prazo}&" meses, sendo R$ "&ROUND({juros},2)&" de juros sobre R$ "&ROUND({total_investido},2)&" investidos."',
      "Capital R$ 10.000,00, 1% ao mês, 12 meses e sem aportes: montante de R$ 11.268,25 e juros de R$ 1.268,25.",
      ["A calculadora considera aportes ao final de cada mês e taxa constante.",
       "Taxas variáveis ou aportes em datas diferentes exigem fluxo de caixa detalhado."]),

    C("F03", "F03_DESCONTO_SIMPLES", "Desconto simples", "Financeiras",
      "Calcula desconto comercial simples ('por fora'), valor presente e taxa efetiva do período.",
      [I("valor", "Valor nominal (valor de face)", "R$", 10000.0, "money", "Valor a receber no vencimento."),
       I("taxa", "Taxa de desconto mensal", "%", 0.02, "pct", "Taxa de desconto ao mês.", max=1),
       I("prazo", "Prazo (meses)", "meses", 3.0, "qty", "Antecedência do recebimento.")],
      [O("desconto", "Desconto", "R$", "={valor}*{taxa}*{prazo}", "money", "Valor nominal × taxa × prazo.", "Desconto = Valor × Taxa × Prazo", bold=True),
       O("presente", "Valor presente (líquido)", "R$", "={valor}-{desconto}", "money", "Valor nominal − desconto.", "Valor presente = Valor nominal − Desconto"),
       O("taxa_efetiva", "Taxa efetiva do período", "%", "=IF({presente}<=0,0,{desconto}/{presente})", "pct", "Desconto ÷ valor presente.", "Taxa efetiva = Desconto ÷ Valor presente"),
       O("taxa_mensal_efetiva", "Taxa efetiva mensal", "%", "=IF(OR({presente}<=0,{prazo}<=0),0,(1+{taxa_efetiva})^(1/{prazo})-1)", "pct", "Taxa mensal composta equivalente.", "(1 + Taxa efetiva)^(1/prazo) − 1")],
      [M("m_fator_desconto", "Fator de desconto", "x", "=1-{taxa}*{prazo}", "qty", "1 − taxa × prazo.")],
      '="Desconto de R$ "&ROUND({desconto},2)&"; valor presente de R$ "&ROUND({presente},2)&". A taxa efetiva do período é "&ROUND({taxa_efetiva}*100,2)&"%, equivalente a "&ROUND({taxa_mensal_efetiva}*100,2)&"% ao mês."',
      "Título de R$ 10.000,00 descontado 3 meses antes a 2% ao mês: desconto R$ 600,00, valor presente R$ 9.400,00 e taxa efetiva de 6,38% no período (2,09% ao mês).",
      ["Desconto comercial simples ('por fora') difere do desconto racional ('por dentro'); a taxa efetiva é maior que a taxa informada.",
       "Bancos podem cobrar IOF e tarifas adicionais, não incluídos aqui."]),

    C("F04", "F04_PARCELAMENTOS", "Parcelamentos", "Financeiras",
      "Calcula parcelas de um parcelamento com entrada, juros compostos e sistema de prestações iguais (Tabela Price).",
      [I("valor", "Valor total da compra", "R$", 10000.0, "money", "Valor à vista."),
       I("entrada", "Entrada", "R$", 1000.0, "money", "Valor pago no ato."),
       I("parcelas", "Número de parcelas", "n", 12.0, "int", "Quantidade de parcelas mensais.", min=1, max=360),
       I("taxa", "Juros mensais", "%", 0.015, "pct", "Taxa de juros ao mês.", max=1)],
      [O("financiado", "Valor financiado", "R$", "=MAX(0,{valor}-{entrada})", "money", "Valor total − entrada.", "Financiado = Valor − Entrada", bold=True),
       O("parcela", "Valor da parcela", "R$", '=IF({parcelas}<=0,0,IF({taxa}=0,{financiado}/{parcelas},{financiado}*{taxa}/(1-(1+{taxa})^(-{parcelas}))))', "money", "Prestação pela Tabela Price.", "Parcela = Financiado × i ÷ [1 − (1+i)^−n]"),
       O("total_pago", "Total pago (entrada + parcelas)", "R$", "={entrada}+{parcela}*{parcelas}", "money", "Entrada + parcela × n.", "Total pago = Entrada + Parcela × n"),
       O("juros_total", "Juros totais", "R$", "={total_pago}-{valor}", "money", "Total pago − valor total.", "Juros = Total pago − Valor"),
       O("custo_total_pct", "Custo total sobre o valor", "%", "=IF({valor}<=0,0,{juros_total}/{valor})", "pct", "Juros ÷ valor total.", "Custo % = Juros ÷ Valor")],
      [M("m_saldo", "Saldo financiado", "R$", "={financiado}", "money", "Valor a parcelar."),
       M("m_juros_primeira", "Juros embutidos na 1ª parcela", "R$", "={financiado}*{taxa}", "money", "Saldo × taxa.")],
      '=IF({parcela}<=0,"Verifique os dados: parcela inválida.","Parcela de R$ "&ROUND({parcela},2)&" em "&{parcelas}&" vezes, totalizando R$ "&ROUND({total_pago},2)&" (juros de R$ "&ROUND({juros_total},2)&").")',
      "Compra de R$ 10.000,00 com entrada de R$ 1.000,00 em 12 parcelas a 1,5% ao mês: parcela de R$ 824,93, total pago de R$ 10.899,17 e juros de R$ 899,17.",
      ["Prestações iguais com juros compostos (Price). O valor da última parcela pode variar centavos por arredondamento no contrato.",
       "Não considera IOF, seguros, tarifas ou carência."]),

    C("F05", "F05_FINANCIAMENTOS", "Financiamentos", "Financeiras",
      "Simula financiamento sem entrada, com prestação fixa, total pago, juros e composição da primeira parcela.",
      [I("valor", "Valor financiado", "R$", 50000.0, "money", "Valor liberado/financiado."),
       I("taxa", "Juros mensais", "%", 0.01, "pct", "Taxa ao mês.", max=1),
       I("prazo", "Prazo (meses)", "meses", 60.0, "int", "Número de prestações.", min=1, max=600)],
      [O("parcela", "Prestação mensal", "R$", '=IF({taxa}=0,{valor}/{prazo},{valor}*{taxa}/(1-(1+{taxa})^(-{prazo})))', "money", "Prestação pela Tabela Price.", "Prestação = VF × i ÷ [1 − (1+i)^−n]", bold=True),
       O("total_pago", "Total pago", "R$", "={parcela}*{prazo}", "money", "Prestação × prazo.", "Total pago = Prestação × Prazo"),
       O("juros_total", "Juros totais", "R$", "={total_pago}-{valor}", "money", "Total pago − valor financiado.", "Juros = Total pago − Valor financiado"),
       O("juros_1a", "Juros na 1ª parcela", "R$", "={valor}*{taxa}", "money", "Saldo × taxa.", "Juros 1ª = Valor × Taxa"),
       O("amort_1a", "Amortização na 1ª parcela", "R$", "={parcela}-{juros_1a}", "money", "Prestação − juros.", "Amortização 1ª = Prestação − Juros")],
      [M("m_custo_total", "Juros por real financiado", "R$", "=IF({valor}>0,{juros_total}/{valor},0)", "money", "Juros totais ÷ valor financiado.")],
      '="Prestação de R$ "&ROUND({parcela},2)&" em "&{prazo}&" meses. Total pago de R$ "&ROUND({total_pago},2)&", com juros de R$ "&ROUND({juros_total},2)&" ("&ROUND(IF({valor}>0,{juros_total}/{valor},0)*100,2)&"% do valor financiado."',
      "Financiamento de R$ 50.000,00 em 60 meses a 1% ao mês: prestação de R$ 1.112,22, total pago de R$ 66.733,34 e juros de R$ 16.733,34.",
      ["Sistema Price (prestações iguais). Sistemas SAC/SAM exigem cálculo próprio.",
       "Custos acessórios (seguro, tarifa de cadastro, IOF) não estão incluídos."]),

    C("F06", "F06_VALOR_PRESENTE", "Valor presente", "Financeiras",
      "Traz um valor futuro a valor presente usando uma taxa de desconto mensal e um prazo.",
      [I("vf", "Valor futuro", "R$", 10000.0, "money", "Valor a receber no futuro."),
       I("taxa", "Taxa de desconto mensal", "%", 0.01, "pct", "Custo de oportunidade ao mês.", max=1),
       I("prazo", "Prazo (meses)", "meses", 12.0, "qty", "Tempo até o recebimento.")],
      [O("vp", "Valor presente", "R$", "={vf}/(1+{taxa})^{prazo}", "money", "VF ÷ (1 + taxa)^prazo.", "VP = VF ÷ (1 + i)^n", bold=True),
       O("desconto", "Desconto (valor do dinheiro no tempo)", "R$", "={vf}-{vp}", "money", "VF − VP.", "Desconto = VF − VP"),
       O("desconto_pct", "Desconto percentual", "%", "=IF({vf}<=0,0,{desconto}/{vf})", "pct", "Desconto ÷ VF.", "Desconto % = Desconto ÷ VF")],
      [M("m_fator", "Fator de desconto", "x", "=1/(1+{taxa})^{prazo}", "qty", "1 ÷ (1 + taxa)^prazo.")],
      '="R$ "&ROUND({vf},2)&" daqui a "&{prazo}&" meses equivalem a R$ "&ROUND({vp},2)&" hoje, considerando "&ROUND({taxa}*100,2)&"% ao mês (desconto de R$ "&ROUND({desconto},2)&")."',
      "Valor futuro de R$ 10.000,00 em 12 meses, taxa de 1% ao mês: valor presente de R$ 8.874,49 e desconto de R$ 1.125,51.",
      ["A taxa de desconto deve refletir o custo de oportunidade ou o custo de captação da empresa.",
       "Não considera risco de crédito ou inflação específica."]),

    C("F07", "F07_VALOR_FUTURO", "Valor futuro", "Financeiras",
      "Projeta o valor futuro de um capital aplicado a juros compostos por um prazo em meses.",
      [I("vp", "Valor presente (capital)", "R$", 10000.0, "money", "Valor aplicado hoje."),
       I("taxa", "Taxa mensal", "%", 0.01, "pct", "Rendimento mensal.", max=1),
       I("prazo", "Prazo (meses)", "meses", 12.0, "qty", "Tempo da aplicação.")],
      [O("vf", "Valor futuro", "R$", "={vp}*(1+{taxa})^{prazo}", "money", "VP × (1 + taxa)^prazo.", "VF = VP × (1 + i)^n", bold=True),
       O("juros", "Juros acumulados", "R$", "={vf}-{vp}", "money", "VF − VP.", "Juros = VF − VP"),
       O("rentab_pct", "Rentabilidade total", "%", "=IF({vp}<=0,0,{juros}/{vp})", "pct", "Juros ÷ VP.", "Rentabilidade = Juros ÷ VP"),
       O("rentab_mes", "Rentabilidade mensal", "%", "={taxa}", "pct", "Taxa mensal informada.", "Rentabilidade mensal = Taxa")],
      [M("m_fator", "Fator de capitalização", "x", "=(1+{taxa})^{prazo}", "qty", "(1 + taxa)^prazo.")],
      '="R$ "&ROUND({vp},2)&" a "&ROUND({taxa}*100,2)&"% ao mês por "&{prazo}&" meses resultam em R$ "&ROUND({vf},2)&" (juros de R$ "&ROUND({juros},2)&")."',
      "R$ 10.000,00 a 1% ao mês por 12 meses: valor futuro de R$ 11.268,25 e juros de R$ 1.268,25.",
      ["Considera taxa constante e capitalização mensal, sem impostos ou taxas de administração."]),

    C("F08", "F08_RENTABILIDADE", "Rentabilidade", "Financeiras",
      "Calcula o lucro, a rentabilidade total e a rentabilidade mensal equivalente de um investimento ou projeto.",
      [I("investimento", "Investimento inicial", "R$", 50000.0, "money", "Capital investido."),
       I("receitas", "Receitas totais", "R$", 80000.0, "money", "Entradas geradas no período."),
       I("custos", "Custos totais", "R$", 60000.0, "money", "Custos e despesas do projeto."),
       I("prazo", "Prazo (meses)", "meses", 12.0, "qty", "Duração do investimento.", min=0.1)],
      [O("lucro", "Lucro líquido", "R$", "={receitas}-{custos}", "money", "Receitas − custos.", "Lucro = Receitas − Custos", bold=True),
       O("rent_total", "Rentabilidade total sobre o investimento", "%", "=IF({investimento}<=0,0,{lucro}/{investimento})", "pct", "Lucro ÷ investimento.", "Rentabilidade = Lucro ÷ Investimento"),
       O("rent_mensal", "Rentabilidade mensal equivalente", "%", "=IF(OR({investimento}<=0,{prazo}<=0,1+{rent_total}<=0),0,(1+{rent_total})^(1/{prazo})-1)", "pct", "(1 + rentabilidade total)^(1/prazo) − 1.", "(1 + Rentabilidade total)^(1/prazo) − 1"),
       O("margem", "Margem sobre receitas", "%", "=IF({receitas}<=0,0,{lucro}/{receitas})", "pct", "Lucro ÷ receitas.", "Margem = Lucro ÷ Receitas")],
      [M("m_retorno_invest", "Retorno sobre o investimento (ROI)", "%", "={rent_total}", "pct", "Equivalente ao ROI simples.")],
      '=IF({lucro}>=0,"Rentabilidade total de "&ROUND({rent_total}*100,2)&"% no período ("&ROUND({rent_mensal}*100,2)&"% ao mês) e margem de "&ROUND({margem}*100,2)&"% sobre as receitas.","O projeto apresenta prejuízo de R$ "&ROUND(ABS({lucro}),2)&" no período.")',
      "Investimento R$ 50.000,00, receitas R$ 80.000,00, custos R$ 60.000,00 e 12 meses: lucro R$ 20.000,00, rentabilidade total 40% e mensal 2,84%.",
      ["A rentabilidade mensal é a taxa composta equivalente; não é simples divisão por meses.",
       "Fluxos de caixa intermediários não são considerados; para projetos com entradas ao longo do tempo use VPL/TIR."]),

    C("F09", "F09_ROI", "ROI — Retorno sobre investimento", "Financeiras",
      "Calcula o ROI, o lucro e o múltiplo de retorno de um investimento.",
      [I("investimento", "Valor investido", "R$", 20000.0, "money", "Capital aplicado."),
       I("retorno", "Retorno total obtido", "R$", 27500.0, "money", "Valor recebido (inclui capital e ganho).")],
      [O("lucro", "Ganho líquido", "R$", "={retorno}-{investimento}", "money", "Retorno − investimento.", "Ganho = Retorno − Investimento", bold=True),
       O("roi", "ROI", "%", "=IF({investimento}<=0,0,{lucro}/{investimento})", "pct", "Ganho ÷ investimento.", "ROI = Ganho ÷ Investimento"),
       O("multiplo", "Múltiplo de retorno", "x", "=IF({investimento}<=0,0,{retorno}/{investimento})", "qty", "Retorno ÷ investimento.", "Múltiplo = Retorno ÷ Investimento")],
      [M("m_ganho_pct", "Ganho percentual", "%", "={roi}", "pct", "Mesmo que ROI.")],
      '="ROI de "&ROUND({roi}*100,2)&"%: cada R$ 1,00 investido retornou R$ "&ROUND({multiplo},2)&" (ganho líquido de R$ "&ROUND({lucro},2)&")."',
      "Investimento de R$ 20.000,00 e retorno de R$ 27.500,00: ganho de R$ 7.500,00, ROI de 37,5% e múltiplo de 1,375.",
      ["ROI simples não considera o prazo. Para comparação temporal, use F10 (payback), F08 (rentabilidade mensal) ou VPL/TIR.",
       "Defina claramente se o retorno inclui a recuperação do capital investido."]),

    C("F10", "F10_PAYBACK", "Payback", "Financeiras",
      "Calcula o tempo de retorno do investimento (payback simples) a partir do investimento e do fluxo de caixa mensal.",
      [I("investimento", "Investimento inicial", "R$", 60000.0, "money", "Valor investido."),
       I("fluxo", "Fluxo de caixa líquido mensal", "R$", 5000.0, "money", "Entradas − saídas por mês.")],
      [O("payback_meses", "Payback (meses)", "meses", '=IF({fluxo}<=0,"",{investimento}/{fluxo})', "qty", "Investimento ÷ fluxo mensal.", "Payback (meses) = Investimento ÷ Fluxo mensal", bold=True),
       O("payback_anos", "Payback (anos)", "anos", '=IF(ISNUMBER({payback_meses}),{payback_meses}/12,"")', "qty", "Payback em meses ÷ 12.", "Payback (anos) = Payback (meses) ÷ 12"),
       O("retorno_12m", "Retorno em 12 meses", "%", "=IF({investimento}<=0,0,{fluxo}*12/{investimento})", "pct", "Fluxo anual ÷ investimento.", "Retorno 12m = Fluxo × 12 ÷ Investimento")],
      [M("m_fluxo_anual", "Fluxo de caixa anual", "R$", "={fluxo}*12", "money", "Fluxo mensal × 12.")],
      '=IF({fluxo}<=0,"O fluxo de caixa mensal é zero ou negativo: o investimento não se paga com esse fluxo.","O investimento se paga em aproximadamente "&ROUND({payback_meses},1)&" meses ("&ROUND({payback_anos},2)&" anos), mantendo-se o fluxo mensal constante.")',
      "Investimento de R$ 60.000,00 e fluxo mensal de R$ 5.000,00: payback de 12 meses (1 ano) e retorno de 100% em 12 meses.",
      ["Payback simples ignora o valor do dinheiro no tempo e fluxos após o período de retorno.",
       "Para análise mais rigorosa, desconte os fluxos de caixa a valor presente (payback descontado)."]),

    C("F11", "F11_FLUXO_PROJETADO", "Fluxo de caixa projetado", "Financeiras",
      "Projeta o saldo final de caixa a partir do saldo inicial, do resultado mensal e de uma taxa de rendimento sobre o saldo.",
      [I("saldo_inicial", "Saldo inicial", "R$", 10000.0, "money", "Caixa disponível no início.", min=None),
       I("entradas", "Entradas mensais", "R$", 8000.0, "money", "Recebimentos previstos por mês."),
       I("saidas", "Saídas mensais", "R$", 6000.0, "money", "Pagamentos previstos por mês."),
       I("meses", "Horizonte (meses)", "meses", 12.0, "int", "Número de meses projetados.", min=1, max=360),
       I("taxa", "Rendimento mensal do saldo", "%", 0.005, "pct", "Rendimento sobre o saldo (0 se não houver).", max=0.5)],
      [O("resultado_mes", "Resultado mensal (entradas − saídas)", "R$", "={entradas}-{saidas}", "money", "Entradas − saídas.", "Resultado mensal = Entradas − Saídas", bold=True),
       O("saldo_final", "Saldo final projetado", "R$", "={saldo_inicial}*(1+{taxa})^{meses}+IF({taxa}=0,({entradas}-{saidas})*{meses},({entradas}-{saidas})*(((1+{taxa})^{meses}-1)/{taxa}))", "money", "Saldo inicial capitalizado + valor futuro do fluxo mensal.", "VF = Saldo inicial × (1+i)^n + Resultado × [((1+i)^n − 1) ÷ i]"),
       O("total_entradas", "Total de entradas", "R$", "={entradas}*{meses}", "money", "Entradas × meses.", "Total entradas = Entradas × Meses"),
       O("total_saidas", "Total de saídas", "R$", "={saidas}*{meses}", "money", "Saídas × meses.", "Total saídas = Saídas × Meses"),
       O("juros_estimados", "Rendimento estimado", "R$", "={saldo_final}-{saldo_inicial}-({entradas}-{saidas})*{meses}", "money", "Saldo final − saldo inicial − resultado acumulado.", "Rendimento = Saldo final − Saldo inicial − Resultado × Meses")],
      [M("m_resultado_total", "Resultado acumulado sem rendimento", "R$", "=({entradas}-{saidas})*{meses}", "money", "Fluxo líquido × meses."),
       M("m_fator", "Fator de capitalização", "x", "=(1+{taxa})^{meses}", "qty", "(1 + i)^n.")],
      '="Saldo final projetado de R$ "&ROUND({saldo_final},2)&" em "&{meses}&" meses, com resultado mensal de R$ "&ROUND({resultado_mes},2)&" e rendimento estimado de R$ "&ROUND({juros_estimados},2)&"."',
      "Saldo inicial R$ 10.000,00, entradas R$ 8.000,00/mês, saídas R$ 6.000,00/mês, 12 meses e rendimento de 0,5% ao mês: saldo final projetado de R$ 35.287,90 (rendimento estimado de R$ 1.287,90).",
      ["Entradas e saídas são consideradas constantes e ocorrem ao final de cada mês; o rendimento incide sobre o saldo acumulado.",
       "Projeção gerencial: choques de caixa, sazonalidade e atrasos não estão modelados."]),

    C("F12", "F12_CAPITAL_GIRO", "Capital de giro", "Financeiras",
      "Calcula o capital de giro líquido e o índice de liquidez corrente a partir do ativo e passivo circulantes.",
      [I("ativo_circ", "Ativo circulante", "R$", 150000.0, "money", "Caixa, recebíveis, estoques etc."),
       I("passivo_circ", "Passivo circulante", "R$", 90000.0, "money", "Fornecedores, empréstimos e obrigações de curto prazo.")],
      [O("cgl", "Capital de giro líquido", "R$", "={ativo_circ}-{passivo_circ}", "money", "Ativo circulante − passivo circulante.", "CGL = Ativo circulante − Passivo circulante", bold=True),
       O("liquidez", "Índice de liquidez corrente", "x", "=IF({passivo_circ}<=0,0,{ativo_circ}/{passivo_circ})", "qty", "Ativo circulante ÷ passivo circulante.", "Liquidez corrente = Ativo circulante ÷ Passivo circulante"),
       O("folga_pct", "Folga sobre o passivo circulante", "%", "=IF({passivo_circ}<=0,0,{cgl}/{passivo_circ})", "pct", "CGL ÷ passivo circulante.", "Folga % = CGL ÷ Passivo circulante")],
      [M("m_abs", "Capital de giro líquido absoluto", "R$", "={cgl}", "money", "Valor absoluto.")],
      '=IF({cgl}>=0,"Capital de giro líquido positivo de R$ "&ROUND({cgl},2)&" e liquidez corrente de "&ROUND({liquidez},2)&". A empresa tem folga para honrar o passivo circulante.","Capital de giro líquido negativo de R$ "&ROUND(ABS({cgl}),2)&" e liquidez corrente de "&ROUND({liquidez},2)&": atenção à capacidade de pagamento de curto prazo.")',
      "Ativo circulante R$ 150.000,00 e passivo circulante R$ 90.000,00: capital de giro líquido de R$ 60.000,00 e liquidez corrente de 1,67.",
      ["Índices devem ser interpretados no contexto do setor e da sazonalidade.",
       "Ativos de baixa liquidez (estoques obsoletos, recebíveis vencidos) podem superestimar a liquidez."]),

    C("F13", "F13_NECESSIDADE_CAPITAL", "Necessidade de capital de giro", "Financeiras",
      "Estima a necessidade líquida de capital de giro e a folga ou déficit em relação ao caixa disponível.",
      [I("receber", "Contas a receber", "R$", 80000.0, "money", "Valores a receber de clientes."),
       I("estoque", "Estoques", "R$", 60000.0, "money", "Estoque avaliado."),
       I("caixa_min", "Caixa mínimo operacional", "R$", 15000.0, "money", "Reserva mínima desejada."),
       I("fornecedores", "Fornecedores a pagar", "R$", 40000.0, "money", "Obrigações com fornecedores."),
       I("obrigacoes", "Obrigações trabalhistas e tributárias", "R$", 25000.0, "money", "Obrigações de curto prazo."),
       I("outras", "Outras contas a pagar", "R$", 10000.0, "money", "Demais obrigações."),
       I("disponivel", "Caixa e equivalentes disponíveis", "R$", 20000.0, "money", "Disponível hoje.")],
      [O("aplicacoes", "Necessidade operacional de recursos", "R$", "={receber}+{estoque}+{caixa_min}", "money", "Recebíveis + estoque + caixa mínimo.", "Necessidade bruta = Receber + Estoque + Caixa mínimo", bold=True),
       O("fontes", "Fontes operacionais (prazos de pagamento)", "R$", "={fornecedores}+{obrigacoes}+{outras}", "money", "Fornecedores + obrigações + outras.", "Fontes = Fornecedores + Obrigações + Outras"),
       O("necessidade", "Necessidade líquida de capital de giro", "R$", "={aplicacoes}-{fontes}", "money", "Necessidade bruta − fontes.", "Necessidade = Necessidade bruta − Fontes"),
       O("folga", "Folga / (déficit) de caixa", "R$", "={disponivel}-{necessidade}", "money", "Disponível − necessidade.", "Folga = Disponível − Necessidade"),
       O("cobertura", "Disponível cobre a necessidade?", "texto", '=IF({folga}>=0,"Sim","Não")', "text", "Sim quando a folga é positiva.", "Cobertura = Disponível ≥ Necessidade")],
      [M("m_ncg_pct", "Necessidade sobre as aplicações", "%", "=IF({aplicacoes}<=0,0,{necessidade}/{aplicacoes})", "pct", "Necessidade ÷ necessidade bruta.")],
      '=IF({folga}>=0,"A necessidade líquida de capital de giro é R$ "&ROUND({necessidade},2)&" e o caixa disponível de R$ "&ROUND({disponivel},2)&" cobre essa necessidade, com folga de R$ "&ROUND({folga},2)&".","A necessidade líquida é R$ "&ROUND({necessidade},2)&", mas o disponível é R$ "&ROUND({disponivel},2)&": déficit de R$ "&ROUND(ABS({folga}),2)&" a financiar.")',
      "Recebíveis R$ 80.000, estoque R$ 60.000, caixa mínimo R$ 15.000, fornecedores R$ 40.000, obrigações R$ 25.000, outras R$ 10.000 e disponível R$ 20.000: necessidade R$ 80.000 e déficit de R$ 60.000.",
      ["O caixa mínimo operacional é uma decisão de política financeira da empresa.",
       "Necessidade de capital de giro não é o mesmo que capital de giro líquido contábil."]),

    C("F14", "F14_PONTO_EQUILIBRIO", "Ponto de equilíbrio", "Financeiras",
      "Calcula o ponto de equilíbrio em unidades e em valor, além da margem de segurança em relação às vendas atuais.",
      [I("custos_fixos", "Custos e despesas fixos", "R$", 30000.0, "money", "Custos fixos do período."),
       I("preco", "Preço de venda unitário", "R$", 50.0, "money", "Preço por unidade."),
       I("custo_var", "Custo e despesa variáveis unitários", "R$", 30.0, "money", "Custo variável por unidade."),
       I("vendas_atuais", "Vendas atuais (unidades)", "un", 2000.0, "qty", "Volume atual de vendas.")],
      [O("mc_unit", "Margem de contribuição unitária", "R$", "={preco}-{custo_var}", "money", "Preço − custo variável.", "MC unit. = Preço − Custo variável", bold=True),
       O("pe_un", "Ponto de equilíbrio (unidades)", "un", '=IF({mc_unit}<=0,"",ROUNDUP({custos_fixos}/{mc_unit},0))', "qty", "Custos fixos ÷ MC unitária.", "PE (un.) = Custos fixos ÷ MC unit."),
       O("pe_valor", "Ponto de equilíbrio (R$)", "R$", '=IF(ISNUMBER({pe_un}),{pe_un}*{preco},"")', "money", "PE em unidades × preço.", "PE (R$) = PE (un.) × Preço"),
       O("margem_seguranca", "Margem de segurança", "%", '=IF(OR({vendas_atuais}<=0,NOT(ISNUMBER({pe_un}))),"",({vendas_atuais}-{pe_un})/{vendas_atuais})', "pct", "(Vendas atuais − PE) ÷ vendas atuais.", "Margem de segurança = (Vendas − PE) ÷ Vendas"),
       O("resultado_atual", "Resultado atual estimado", "R$", "=({preco}-{custo_var})*{vendas_atuais}-{custos_fixos}", "money", "MC unitária × vendas − custos fixos.", "Resultado = MC unit. × Vendas − Custos fixos")],
      [M("m_receita_atuais", "Receita atual", "R$", "={preco}*{vendas_atuais}", "money", "Preço × vendas atuais."),
       M("m_mc_total", "Margem de contribuição total atual", "R$", "={mc_unit}*{vendas_atuais}", "money", "MC unitária × vendas atuais.")],
      '=IF({mc_unit}<=0,"A margem de contribuição é negativa ou nula: o ponto de equilíbrio não é alcançável.",IF(ISNUMBER({pe_un}),"Ponto de equilíbrio de "&{pe_un}&" unidades (R$ "&ROUND({pe_valor},2)&"). As vendas atuais superam o ponto de equilíbrio em "&ROUND(IF(ISNUMBER({margem_seguranca}),{margem_seguranca}*100,0),2)&"% (margem de segurança).",""))'
      ,
      "Custos fixos R$ 30.000,00, preço R$ 50,00, custo variável R$ 30,00 e vendas atuais de 2.000 unidades: ponto de equilíbrio de 1.500 unidades (R$ 75.000,00) e margem de segurança de 25%.",
      ["O ponto de equilíbrio considera mix constante e custos fixos/unitários inalterados.",
       "Se houver mais de um produto, use margem de contribuição média ponderada."]),

    C("F15", "F15_ORCAMENTO", "Acompanhamento orçamentário", "Financeiras",
      "Compara o orçamento anual com o realizado até o mês, calcula o orçamento proporcional, a execução e a projeção anual.",
      [I("orcamento", "Orçamento anual", "R$", 1200000.0, "money", "Valor previsto para o ano."),
       I("realizado", "Realizado até o mês", "R$", 620000.0, "money", "Valor efetivamente realizado no período."),
       I("meses", "Meses decorridos", "meses", 6.0, "int", "Quantidade de meses já transcorridos.", min=1, max=12)],
      [O("orc_prop", "Orçamento proporcional ao período", "R$", "={orcamento}*{meses}/12", "money", "Orçamento anual × meses ÷ 12.", "Orçamento proporcional = Orçamento anual × Meses ÷ 12", bold=True),
       O("variacao", "Variação (realizado − proporcional)", "R$", "={realizado}-{orc_prop}", "money", "Realizado − orçamento proporcional.", "Variação = Realizado − Orçamento proporcional"),
       O("execucao", "Execução do orçamento proporcional", "%", "=IF({orc_prop}<=0,0,{realizado}/{orc_prop})", "pct", "Realizado ÷ orçamento proporcional.", "Execução = Realizado ÷ Orçamento proporcional"),
       O("restante", "Saldo do orçamento anual", "R$", "={orcamento}-{realizado}", "money", "Orçamento anual − realizado.", "Restante = Orçamento anual − Realizado"),
       O("projecao", "Projeção anual (linear)", "R$", "=IF({meses}<=0,0,{realizado}/{meses}*12)", "money", "Realizado ÷ meses × 12.", "Projeção = Realizado ÷ Meses × 12"),
       O("status", "Situação", "texto", '=IF({realizado}<={orc_prop},"Dentro do orçamento proporcional","Acima do orçamento proporcional")', "text", "Comparação com o orçamento proporcional.", "Status = Realizado ≤ Orçamento proporcional")],
      [M("m_restante_meses", "Meses restantes", "meses", "=12-{meses}", "int", "Meses até o fim do ano."),
       M("m_necessario_mes", "Realizado médio mensal necessário", "R$", "=IF({meses}>=12,0,({orcamento}-{realizado})/(12-{meses}))", "money", "Saldo ÷ meses restantes.")],
      '="Execução de "&ROUND({execucao}*100,2)&"% do orçamento proporcional ("&{status}&"). Projeção anual linear: R$ "&ROUND({projecao},2)&"."',
      "Orçamento anual R$ 1.200.000,00, realizado R$ 620.000,00 em 6 meses: orçamento proporcional R$ 600.000,00, variação +R$ 20.000,00, execução 103,33% e projeção anual R$ 1.240.000,00.",
      ["A projeção linear ignora sazonalidade; substitua por projeção mensal quando houver dados suficientes.",
       "O orçamento proporcional divide o ano em 12 partes iguais; orçamentos sazonais exigem comparação mensal detalhada (FIN_ORCAMENTO)."]),

    C("F16", "F16_CENARIOS", "Comparação de cenários", "Financeiras",
      "Simula cenários pessimista, base e otimista variando receita e custo em sentidos opostos.",
      [I("receita", "Receita do cenário base", "R$", 100000.0, "money", "Receita esperada no cenário base."),
       I("custo", "Custo do cenário base", "R$", 70000.0, "money", "Custo esperado no cenário base."),
       I("sens_receita", "Sensibilidade da receita", "%", 0.10, "pct", "Variação da receita: − no pessimista, + no otimista.", max=0.9),
       I("sens_custo", "Sensibilidade do custo", "%", 0.05, "pct", "Variação do custo: + no pessimista, − no otimista.", max=0.9)],
      [O("rec_pess", "Receita — pessimista", "R$", "={receita}*(1-{sens_receita})", "money", "Receita × (1 − sensibilidade).", "Receita pessimista = Receita × (1 − Sens. receita)"),
       O("custo_pess", "Custo — pessimista", "R$", "={custo}*(1+{sens_custo})", "money", "Custo × (1 + sensibilidade).", "Custo pessimista = Custo × (1 + Sens. custo)"),
       O("lucro_pess", "Lucro — pessimista", "R$", "={rec_pess}-{custo_pess}", "money", "Receita − custo (pessimista).", "Lucro pessimista = Receita − Custo", bold=True),
       O("lucro_base", "Lucro — base", "R$", "={receita}-{custo}", "money", "Receita − custo (base).", "Lucro base = Receita − Custo"),
       O("rec_otim", "Receita — otimista", "R$", "={receita}*(1+{sens_receita})", "money", "Receita × (1 + sensibilidade).", "Receita otimista = Receita × (1 + Sens. receita)"),
       O("custo_otim", "Custo — otimista", "R$", "={custo}*(1-{sens_custo})", "money", "Custo × (1 − sensibilidade).", "Custo otimista = Custo × (1 − Sens. custo)"),
       O("lucro_otim", "Lucro — otimista", "R$", "={rec_otim}-{custo_otim}", "money", "Receita − custo (otimista).", "Lucro otimista = Receita − Custo"),
       O("amplitude", "Amplitude do lucro (otimista − pessimista)", "R$", "={lucro_otim}-{lucro_pess}", "money", "Diferença entre extremos.", "Amplitude = Lucro otimista − Lucro pessimista")],
      [M("m_margem_pess", "Margem pessimista", "%", "=IF({rec_pess}<=0,0,{lucro_pess}/{rec_pess})", "pct", "Lucro pessimista ÷ receita pessimista."),
       M("m_margem_otim", "Margem otimista", "%", "=IF({rec_otim}<=0,0,{lucro_otim}/{rec_otim})", "pct", "Lucro otimista ÷ receita otimista.")],
      '="Lucro varia de R$ "&ROUND({lucro_pess},2)&" (pessimista) a R$ "&ROUND({lucro_otim},2)&" (otimista), contra R$ "&ROUND({lucro_base},2)&" no cenário base. Amplitude de R$ "&ROUND({amplitude},2)&"."',
      "Receita R$ 100.000,00, custo R$ 70.000,00, sensibilidade de receita 10% e de custo 5%: lucro pessimista R$ 16.500,00, base R$ 30.000,00 e otimista R$ 43.500,00.",
      ["Cenários são exercícios de sensibilidade, não previsões.",
       "Ajuste as sensibilidades conforme histórico e riscos específicos do negócio."]),

    # =====================================================================
    # ESTOQUE (10)
    # =====================================================================
    C("E01", "E01_CUSTO_MEDIO", "Custo médio ponderado", "Estoque",
      "Calcula o custo médio ponderado unitário após a entrada de compras, a partir do saldo inicial e das compras.",
      [I("qtd_ini", "Quantidade inicial em estoque", "un", 100.0, "qty", "Saldo inicial em unidades."),
       I("valor_ini", "Valor do estoque inicial", "R$", 1000.0, "money", "Custo total do saldo inicial."),
       I("qtd_compra", "Quantidade comprada", "un", 50.0, "qty", "Quantidade adquirida."),
       I("valor_compra", "Valor total da compra", "R$", 600.0, "money", "Custo total da compra, incluindo frete e despesas.")],
      [O("qtd_total", "Quantidade total", "un", "={qtd_ini}+{qtd_compra}", "qty", "Saldo inicial + compras.", "Qtd total = Qtd inicial + Qtd comprada"),
       O("valor_total", "Valor total do estoque", "R$", "={valor_ini}+{valor_compra}", "money", "Valor inicial + valor da compra.", "Valor total = Valor inicial + Valor da compra", bold=True),
       O("custo_medio", "Custo médio ponderado unitário", "R$", '=IF({qtd_total}<=0,"",{valor_total}/{qtd_total})', "money", "Valor total ÷ quantidade total.", "Custo médio = Valor total ÷ Qtd total"),
       O("valor_compra_unit", "Custo unitário da compra", "R$", '=IF({qtd_compra}<=0,"",{valor_compra}/{qtd_compra})', "money", "Valor da compra ÷ quantidade comprada.", "Custo unit. compra = Valor compra ÷ Qtd comprada")],
      [M("m_variacao", "Variação do custo unitário da compra vs. médio anterior", "%", '=IF(OR({qtd_ini}<=0,{qtd_compra}<=0),"",(({valor_compra}/{qtd_compra})-({valor_ini}/{qtd_ini}))/({valor_ini}/{qtd_ini}))', "pct", "Compara o custo unitário da compra com o custo médio anterior.")],
      '=IF(NOT(ISNUMBER({custo_medio})),"Quantidade total zero: não é possível calcular o custo médio.","O custo médio ponderado é R$ "&ROUND({custo_medio},4)&" por unidade, para "&ROUND({qtd_total},2)&" unidades e valor total de R$ "&ROUND({valor_total},2)&".")',
      "Saldo inicial de 100 unidades por R$ 1.000,00 e compra de 50 unidades por R$ 600,00: custo médio ponderado de R$ 10,6667 por unidade.",
      ["Inclua frete e despesas acessórias no valor da compra, conforme critério contábil adotado.",
       "O custo médio é recalculado a cada entrada; saídas não alteram o custo médio unitário."]),

    C("E02", "E02_GIRO_ESTOQUE", "Giro de estoque", "Estoque",
      "Calcula o giro de estoque do período e os dias de estoque disponíveis (cobertura).",
      [I("cmv", "Custo das vendas do período (CMV)", "R$", 600000.0, "money", "Custo dos produtos vendidos no período."),
       I("estoque_medio", "Estoque médio do período", "R$", 100000.0, "money", "Média do valor do estoque."),
       I("dias", "Dias do período", "dias", 365.0, "int", "Dias considerados (365 para ano).", min=1)],
      [O("giro", "Giro de estoque", "vezes", '=IF({estoque_medio}<=0,"",{cmv}/{estoque_medio})', "qty", "CMV ÷ estoque médio.", "Giro = CMV ÷ Estoque médio", bold=True),
       O("dias_estoque", "Dias de estoque (cobertura)", "dias", '=IF(OR(NOT(ISNUMBER({giro})),{giro}<=0),"",{dias}/{giro})', "qty", "Dias do período ÷ giro.", "Dias de estoque = Dias do período ÷ Giro"),
       O("giro_mes", "Giro médio mensal", "vezes", '=IF({dias}<=0,0,{giro}/({dias}/30))', "qty", "Giro ajustado para 30 dias.", "Giro mensal = Giro ÷ (Dias ÷ 30)")],
      [M("m_vendas_dia", "Custo das vendas por dia", "R$", "=IF({dias}>0,{cmv}/{dias},0)", "money", "CMV ÷ dias.")],
      '=IF(NOT(ISNUMBER({giro})),"Estoque médio inválido.","O estoque gira "&ROUND({giro},2)&" vezes no período, o que corresponde a "&ROUND({dias_estoque},1)&" dias de cobertura.")',
      "CMV de R$ 600.000,00, estoque médio de R$ 100.000,00 e 365 dias: giro de 6,0 vezes e cobertura de 60,8 dias.",
      ["Giro alto nem sempre é melhor: pode indicar falta de estoque; giro baixo pode indicar excesso ou obsolescência.",
       "Use o custo das vendas (não a receita) para manter consistência com o estoque avaliado a custo."]),

    C("E03", "E03_ESTOQUE_MINIMO", "Estoque mínimo", "Estoque",
      "Calcula o estoque mínimo para cobrir a demanda média durante o prazo de reposição, mais o estoque de segurança.",
      [I("venda_dia", "Venda média diária", "un/dia", 20.0, "qty", "Média de unidades vendidas por dia."),
       I("prazo", "Prazo de reposição (dias)", "dias", 7.0, "int", "Tempo entre o pedido e a entrega.", max=365),
       I("seguranca", "Estoque de segurança", "un", 50.0, "qty", "Reserva mínima adicional.")],
      [O("consumo_prazo", "Consumo durante o prazo de reposição", "un", "={venda_dia}*{prazo}", "qty", "Venda média diária × prazo.", "Consumo no prazo = Venda diária × Prazo"),
       O("estoque_min", "Estoque mínimo", "un", "={consumo_prazo}+{seguranca}", "qty", "Consumo no prazo + estoque de segurança.", "Estoque mínimo = Consumo no prazo + Segurança", bold=True),
       O("dias_cobertura_min", "Cobertura do estoque mínimo", "dias", '=IF({venda_dia}<=0,"",{estoque_min}/{venda_dia})', "qty", "Estoque mínimo ÷ venda diária.", "Cobertura = Estoque mínimo ÷ Venda diária")],
      [M("m_consumo", "Consumo no lead time", "un", "={consumo_prazo}", "qty", "Demanda durante o prazo de entrega.")],
      '="Estoque mínimo de "&ROUND({estoque_min},0)&" unidades, cobrindo "&ROUND({dias_cobertura_min},1)&" dias de venda média."',
      "Venda média de 20 unidades/dia, prazo de reposição de 7 dias e estoque de segurança de 50 unidades: estoque mínimo de 190 unidades.",
      ["O estoque mínimo não considera variação da demanda; para isso use também o estoque de segurança estatístico (E06).",
       "Arredonde para cima na operação quando as unidades forem indivisíveis."]),

    C("E04", "E04_ESTOQUE_MAXIMO", "Estoque máximo", "Estoque",
      "Calcula o estoque máximo considerando intervalo entre pedidos, prazo de entrega e estoque de segurança.",
      [I("venda_dia", "Venda média diária", "un/dia", 20.0, "qty", "Média de vendas por dia."),
       I("intervalo", "Intervalo entre pedidos (dias)", "dias", 15.0, "int", "Frequência de reposição.", max=365),
       I("prazo", "Prazo de entrega (dias)", "dias", 7.0, "int", "Lead time do fornecedor.", max=365),
       I("seguranca", "Estoque de segurança", "un", 50.0, "qty", "Reserva mínima.")],
      [O("estoque_max", "Estoque máximo", "un", "={venda_dia}*({intervalo}+{prazo})+{seguranca}", "qty", "Venda diária × (intervalo + prazo) + segurança.", "Máximo = Venda diária × (Intervalo + Prazo) + Segurança", bold=True),
       O("ponto_pedido", "Ponto de pedido", "un", "={venda_dia}*{prazo}+{seguranca}", "qty", "Venda diária × prazo + segurança.", "Ponto de pedido = Venda diária × Prazo + Segurança"),
       O("lote_compra", "Lote de compra sugerido", "un", "={estoque_max}-{ponto_pedido}", "qty", "Máximo − ponto de pedido.", "Lote sugerido = Máximo − Ponto de pedido"),
       O("cobertura_max", "Cobertura do estoque máximo", "dias", '=IF({venda_dia}<=0,"",{estoque_max}/{venda_dia})', "qty", "Máximo ÷ venda diária.", "Cobertura = Máximo ÷ Venda diária")],
      [M("m_ciclo", "Ciclo de reposição", "dias", "={intervalo}+{prazo}", "dias", "Intervalo + prazo.")],
      '="Estoque máximo de "&ROUND({estoque_max},0)&" unidades, ponto de pedido de "&ROUND({ponto_pedido},0)&" e lote sugerido de "&ROUND({lote_compra},0)&" unidades."',
      "Venda diária de 20 unidades, intervalo de 15 dias, prazo de 7 dias e segurança de 50 unidades: estoque máximo de 490 unidades, ponto de pedido de 190 e lote de 300.",
      ["O estoque máximo é referência de política de compras; capacidade física do armazém e lote mínimo do fornecedor devem ser considerados.",
       "Produtos perecíveis ou com validade curta podem exigir máximos menores."]),

    C("E05", "E05_PONTO_REPOSICAO", "Ponto de reposição", "Estoque",
      "Calcula o ponto de reposição e verifica se o estoque atual já acionou o alerta de compra.",
      [I("venda_dia", "Venda média diária", "un/dia", 20.0, "qty", "Média de vendas por dia."),
       I("prazo", "Prazo de entrega (dias)", "dias", 7.0, "int", "Tempo até o recebimento.", max=365),
       I("seguranca", "Estoque de segurança", "un", 50.0, "qty", "Reserva mínima."),
       I("estoque_atual", "Estoque atual", "un", 150.0, "qty", "Saldo disponível hoje.")],
      [O("ponto", "Ponto de reposição", "un", "={venda_dia}*{prazo}+{seguranca}", "qty", "Venda diária × prazo + segurança.", "Ponto de reposição = Venda diária × Prazo + Segurança", bold=True),
       O("dias_ate_ponto", "Dias até atingir o ponto", "dias", '=IF({venda_dia}<=0,"",({estoque_atual}-{ponto})/{venda_dia})', "qty", "Diferença entre atual e ponto ÷ venda diária.", "(Estoque atual − Ponto) ÷ Venda diária"),
       O("dias_cobertura", "Dias de cobertura atuais", "dias", '=IF({venda_dia}<=0,"",{estoque_atual}/{venda_dia})', "qty", "Estoque atual ÷ venda diária.", "Cobertura = Estoque atual ÷ Venda diária"),
       O("alerta", "Alerta de reposição", "texto", '=IF({estoque_atual}<={ponto},"REPOR AGORA","Monitorar")', "text", "Repor quando o estoque atual estiver no ponto ou abaixo.", "Alerta = Estoque atual ≤ Ponto de reposição")],
      [M("m_demanda_prazo", "Demanda durante o prazo", "un", "={venda_dia}*{prazo}", "qty", "Consumo no lead time.")],
      '=IF({estoque_atual}<={ponto},"Estoque atual ("&ROUND({estoque_atual},0)&") está no ponto de reposição ou abaixo dele ("&ROUND({ponto},0)&"): REPOR AGORA.","Estoque atual de "&ROUND({estoque_atual},0)&" unidades acima do ponto de reposição ("&ROUND({ponto},0)&"): restam aproximadamente "&ROUND({dias_ate_ponto},1)&" dias de venda até o ponto.")',
      "Venda diária de 20, prazo de 7 dias, segurança de 50 e estoque atual de 150: ponto de reposição de 190 unidades → alerta REPOR AGORA.",
      ["Ponto de reposição é o gatilho de compra; não confunda com estoque mínimo operacional.",
       "Se o prazo de entrega variar, use o maior prazo provável."]),

    C("E06", "E06_ESTOQUE_SEGURANCA", "Estoque de segurança", "Estoque",
      "Estima o estoque de segurança com base na variabilidade da demanda, no prazo de entrega e no nível de serviço desejado.",
      [I("demanda_dia", "Demanda média diária", "un/dia", 20.0, "qty", "Média de vendas por dia."),
       I("desvio", "Desvio-padrão da demanda diária", "un/dia", 5.0, "qty", "Medida de variabilidade da demanda."),
       I("prazo", "Prazo de entrega (dias)", "dias", 7.0, "int", "Lead time do fornecedor.", max=365),
       I("z", "Fator de nível de serviço (z)", "x", 1.65, "qty", "1,28 ≈ 90%; 1,65 ≈ 95%; 2,33 ≈ 99%.", min=0, max=4)],
      [O("demanda_prazo", "Demanda média no prazo de entrega", "un", "={demanda_dia}*{prazo}", "qty", "Demanda diária × prazo.", "Demanda no prazo = Demanda diária × Prazo"),
       O("seguranca_un", "Estoque de segurança", "un", "=ROUNDUP({z}*{desvio}*SQRT({prazo}),0)", "qty", "z × desvio × √prazo, arredondado para cima.", "Segurança = z × Desvio × √Prazo", bold=True),
       O("ponto", "Ponto de reposição resultante", "un", "={demanda_prazo}+{seguranca_un}", "qty", "Demanda no prazo + estoque de segurança.", "Ponto = Demanda no prazo + Segurança"),
       O("cobertura_seg", "Cobertura adicional de segurança", "dias", '=IF({demanda_dia}<=0,"",{seguranca_un}/{demanda_dia})', "qty", "Segurança ÷ demanda diária.", "Cobertura = Segurança ÷ Demanda diária")],
      [M("m_raiz", "Raiz do prazo", "x", "=SQRT({prazo})", "qty", "√prazo."),
       M("m_vol_prazo", "Desvio-padrão no prazo", "un", "={desvio}*SQRT({prazo})", "qty", "Desvio diário × √prazo.")],
      '="Estoque de segurança de "&{seguranca_un}&" unidades ("&ROUND({cobertura_seg},1)&" dias de demanda média), resultando em ponto de reposição de "&{ponto}&" unidades."',
      "Demanda média de 20/dia, desvio-padrão de 5, prazo de 7 dias e z = 1,65: estoque de segurança de 22 unidades e ponto de reposição de 162 unidades.",
      ["Fórmula simplificada: assume demanda normalmente distribuída e prazo constante. Se o prazo também variar, o cálculo deve incluir a variabilidade do lead time.",
       "O fator z corresponde ao nível de serviço desejado; valores maiores aumentam o estoque e reduzem rupturas."]),

    C("E07", "E07_CLASSIFICACAO_ABC", "Classificação ABC (item)", "Estoque",
      "Classifica um item em A, B ou C conforme sua participação e o percentual acumulado do valor do estoque.",
      [I("valor_total", "Valor total do estoque", "R$", 100000.0, "money", "Soma do valor de todos os itens."),
       I("valor_item", "Valor do item analisado", "R$", 15000.0, "money", "Valor imobilizado do item."),
       I("acumulado_ant", "Valor acumulado anterior (itens maiores)", "R$", 60000.0, "money", "Soma dos itens com valor maior, já ordenados."),
       I("lim_a", "Limite da classe A", "%", 0.80, "pct", "Percentual acumulado até o qual o item é A.", max=1),
       I("lim_b", "Limite da classe B", "%", 0.95, "pct", "Percentual acumulado até o qual o item é B.", max=1)],
      [O("participacao", "Participação do item", "%", "=IF({valor_total}<=0,0,{valor_item}/{valor_total})", "pct", "Valor do item ÷ valor total.", "Participação = Valor do item ÷ Valor total"),
       O("acumulado", "Percentual acumulado", "%", "=IF({valor_total}<=0,0,({acumulado_ant}+{valor_item})/{valor_total})", "pct", "(Acumulado anterior + valor do item) ÷ valor total.", "Acumulado = (Anterior + Item) ÷ Total", bold=True),
       O("classe", "Classe ABC", "texto", '=IF({valor_total}<=0,"",IF({acumulado_ant}/{valor_total}<CFG_ABC_A,"A",IF({acumulado_ant}/{valor_total}<CFG_ABC_B,"B","C")))', "text", "A se o acumulado anterior < limite A; B se < limite B; senão C (o item que cruza o limite fecha a classe).", "Classe = A se Acumulado anterior < Limite A; B se < Limite B; senão C")],
      [M("m_lim_a", "Limite A vigente (config)", "%", "=CFG_ABC_A", "pct", "Parâmetro CFG_ABC_A."),
       M("m_lim_b", "Limite B vigente (config)", "%", "=CFG_ABC_B", "pct", "Parâmetro CFG_ABC_B."),
       M("m_falta", "Distância até o próximo limite", "%", '=IF({acumulado}<=CFG_ABC_A,CFG_ABC_A-{acumulado},IF({acumulado}<=CFG_ABC_B,CFG_ABC_B-{acumulado},0))', "pct", "Quanto falta para atingir o limite seguinte.")],
      '="O item representa "&ROUND({participacao}*100,2)&"% do estoque e, acumulado, "&ROUND({acumulado}*100,2)&"%. Classe "&{classe}&" (limites vigentes: A até "&ROUND(CFG_ABC_A*100,0)&"%, B até "&ROUND(CFG_ABC_B*100,0)&"%)."',
      "Valor total R$ 100.000,00, item R$ 15.000,00 e acumulado anterior R$ 60.000,00: participação 15%, acumulado 75% → classe A (limite A 80%).",
      ["A classificação pressupõe que os itens estejam ordenados do maior para o menor valor; informe corretamente o acumulado anterior.",
       "A classe ABC orienta prioridade de gestão, não é uma regra contábil."]),

    C("E08", "E08_COBERTURA_ESTOQUE", "Cobertura de estoque", "Estoque",
      "Calcula quantos dias e meses o estoque atual cobre, considerando a demanda média diária, e classifica a cobertura.",
      [I("estoque", "Estoque atual", "un", 600.0, "qty", "Saldo disponível."),
       I("venda_dia", "Venda média diária", "un/dia", 20.0, "qty", "Média de vendas por dia.")],
      [O("dias", "Dias de cobertura", "dias", '=IF({venda_dia}<=0,"",{estoque}/{venda_dia})', "qty", "Estoque ÷ venda diária.", "Cobertura (dias) = Estoque ÷ Venda diária", bold=True),
       O("meses", "Meses de cobertura", "meses", '=IF(ISNUMBER({dias}),{dias}/30,"")', "qty", "Dias ÷ 30.", "Cobertura (meses) = Dias ÷ 30"),
       O("status", "Status da cobertura", "texto", '=IF(NOT(ISNUMBER({dias})),"",IF({dias}<15,"Baixa (risco de ruptura)",IF({dias}>60,"Alta (risco de excesso)","Adequada")))', "text", "Baixa < 15 dias; Alta > 60 dias; caso contrário, Adequada.", "Status = Baixa se <15; Alta se >60; senão Adequada")],
      [M("m_consumo_mes", "Consumo mensal estimado", "un", "={venda_dia}*30", "qty", "Venda diária × 30.")],
      '=IF(NOT(ISNUMBER({dias})),"Venda média diária inválida.","O estoque cobre "&ROUND({dias},1)&" dias ("&ROUND({meses},1)&" meses). Status: "&{status}&".")',
      "Estoque de 600 unidades e venda média de 20/dia: 30 dias de cobertura (1 mês), status Adequada.",
      ["A cobertura usa a demanda média histórica; picos sazonais podem reduzir a cobertura real.",
       "Os limites de 15 e 60 dias são referências; ajuste à realidade do negócio."]),

    C("E09", "E09_VALOR_IMOBILIZADO", "Valor imobilizado em estoque", "Estoque",
      "Calcula o valor do estoque a custo, o valor potencial de venda e a margem potencial.",
      [I("qtd", "Quantidade em estoque", "un", 500.0, "qty", "Unidades disponíveis."),
       I("custo_unit", "Custo médio unitário", "R$", 12.0, "money", "Custo médio por unidade."),
       I("preco_venda", "Preço de venda unitário", "R$", 20.0, "money", "Preço de venda previsto.")],
      [O("valor_custo", "Valor imobilizado a custo", "R$", "={qtd}*{custo_unit}", "money", "Quantidade × custo médio.", "Valor a custo = Quantidade × Custo médio", bold=True),
       O("valor_venda", "Valor potencial de venda", "R$", "={qtd}*{preco_venda}", "money", "Quantidade × preço de venda.", "Valor de venda = Quantidade × Preço"),
       O("margem_potencial", "Margem potencial bruta", "R$", "={valor_venda}-{valor_custo}", "money", "Valor de venda − valor a custo.", "Margem potencial = Valor de venda − Valor a custo"),
       O("margem_pct", "Margem potencial", "%", "=IF({valor_venda}<=0,0,{margem_potencial}/{valor_venda})", "pct", "Margem potencial ÷ valor de venda.", "Margem % = Margem potencial ÷ Valor de venda"),
       O("participacao", "Participação do item no estoque", "%", '=IF(SUM({rng:EST_SALDOS.VALOR_ESTOQUE})<=0,"",{valor_custo}/SUM({rng:EST_SALDOS.VALOR_ESTOQUE}))', "pct", "Valor a custo ÷ valor total em EST_SALDOS.", "Participação = Valor do item ÷ Valor total do estoque")],
      [M("m_lucro_unit", "Margem potencial por unidade", "R$", "={preco_venda}-{custo_unit}", "money", "Preço − custo.")],
      '="O estoque de "&ROUND({qtd},0)&" unidades está imobilizado em R$ "&ROUND({valor_custo},2)&" e pode gerar R$ "&ROUND({valor_venda},2)&" em vendas, com margem potencial de R$ "&ROUND({margem_potencial},2)&" ("&ROUND({margem_pct}*100,2)&"%)."',
      "500 unidades, custo médio de R$ 12,00 e preço de venda de R$ 20,00: valor imobilizado de R$ 6.000,00, valor potencial de R$ 10.000,00 e margem potencial de R$ 4.000,00 (40%).",
      ["O valor potencial de venda não é garantia de realização; considere perdas, obsolescência e descontos.",
       "A participação usa o total de valor imobilizado calculado em EST_SALDOS."]),

    C("E10", "E10_RENT_ESTOQUE", "Rentabilidade do estoque", "Estoque",
      "Relaciona lucro bruto, custo das vendas e estoque médio para apurar giro, margem e retorno sobre o estoque.",
      [I("lucro_bruto", "Lucro bruto do período", "R$", 120000.0, "money", "Receita − custo das vendas."),
       I("custo_vendas", "Custo das vendas do período", "R$", 600000.0, "money", "CMV do período."),
       I("estoque_medio", "Estoque médio", "R$", 100000.0, "money", "Média do valor do estoque.")],
      [O("giro", "Giro do estoque", "vezes", '=IF({estoque_medio}<=0,"",{custo_vendas}/{estoque_medio})', "qty", "Custo das vendas ÷ estoque médio.", "Giro = Custo das vendas ÷ Estoque médio", bold=True),
       O("margem", "Margem sobre o custo das vendas", "%", "=IF({custo_vendas}<=0,0,{lucro_bruto}/{custo_vendas})", "pct", "Lucro bruto ÷ custo das vendas.", "Margem = Lucro bruto ÷ Custo das vendas"),
       O("rent_estoque", "Rentabilidade sobre o estoque médio", "%", "=IF({estoque_medio}<=0,0,{lucro_bruto}/{estoque_medio})", "pct", "Lucro bruto ÷ estoque médio.", "Rentabilidade = Lucro bruto ÷ Estoque médio"),
       O("retorno_anual", "Retorno anualizado estimado", "%", "=IF({estoque_medio}<=0,0,({rent_estoque})*(365/365))", "pct", "Rentabilidade do período (referência anual se o período for anual).", "Retorno anualizado = Rentabilidade × (365 ÷ dias do período)")],
      [M("m_combinado", "Margem × giro", "x", "={margem}*{giro}", "qty", "Relação entre margem e giro.")],
      '="O estoque gira "&ROUND({giro},2)&" vezes no período e gera rentabilidade de "&ROUND({rent_estoque}*100,2)&"% sobre o estoque médio (margem de "&ROUND({margem}*100,2)&"% sobre o custo das vendas)."',
      "Lucro bruto R$ 120.000,00, custo das vendas R$ 600.000,00 e estoque médio R$ 100.000,00: giro de 6,0, margem de 20% e rentabilidade de 120% sobre o estoque médio.",
      ["O período de referência deve ser consistente (mês, trimestre ou ano); o retorno anualizado só é válido se o lucro e o custo forem do mesmo período.",
       "Estoque médio deve considerar sazonalidade para não distorcer o indicador."]),

    # =====================================================================
    # TRIBUTÁRIAS E EMPRESARIAIS (5)
    # =====================================================================
    C("T01", "T01_SIMULACAO_TRIBUTOS", "Simulação de tributos configuráveis", "Tributárias e empresariais",
      "Estima a carga tributária sobre o faturamento com alíquotas configuráveis e apura o lucro após tributos.",
      [I("faturamento", "Faturamento mensal", "R$", 100000.0, "money", "Receita bruta mensal."),
       I("aliquota_principal", "Alíquota principal estimada", "%", 0.06, "pct", "Alíquota configurável (ex.: Simples Nacional). Não é alíquota legal universal.", max=1),
       I("outras_aliquotas", "Outras alíquotas estimadas", "%", 0.0, "pct", "Tributos adicionais incidentes sobre o faturamento.", max=1),
       I("margem_operacional", "Margem operacional antes de tributos", "%", 0.20, "pct", "Lucro antes dos tributos sobre o faturamento.", max=1)],
      [O("trib_principal", "Tributo principal estimado", "R$", "={faturamento}*{aliquota_principal}", "money", "Faturamento × alíquota principal.", "Tributo principal = Faturamento × Alíquota principal", bold=True),
       O("outros_trib", "Outros tributos estimados", "R$", "={faturamento}*{outras_aliquotas}", "money", "Faturamento × outras alíquotas.", "Outros tributos = Faturamento × Outras alíquotas"),
       O("total_trib", "Total de tributos estimados", "R$", "={trib_principal}+{outros_trib}", "money", "Tributo principal + outros.", "Total = Principal + Outros"),
       O("carga_pct", "Carga tributária efetiva", "%", "=IF({faturamento}<=0,0,{total_trib}/{faturamento})", "pct", "Total de tributos ÷ faturamento.", "Carga efetiva = Total ÷ Faturamento"),
       O("lucro_antes", "Lucro antes dos tributos", "R$", "={faturamento}*{margem_operacional}", "money", "Faturamento × margem operacional.", "Lucro antes = Faturamento × Margem"),
       O("lucro_depois", "Lucro após tributos estimados", "R$", "={lucro_antes}-{total_trib}", "money", "Lucro antes − tributos.", "Lucro depois = Lucro antes − Tributos")],
      [M("m_carga", "Carga sobre o lucro antes de tributos", "%", '=IF({lucro_antes}<=0,"",{total_trib}/{lucro_antes})', "pct", "Total de tributos ÷ lucro antes.")],
      '="Carga tributária estimada de R$ "&ROUND({total_trib},2)&" ("&ROUND({carga_pct}*100,2)&"% do faturamento). O lucro após tributos é R$ "&ROUND({lucro_depois},2)&" (margem de "&ROUND(IF({faturamento}>0,{lucro_depois}/{faturamento},0)*100,2)&"%)."',
      "Faturamento R$ 100.000,00, alíquota principal 6%, outras 0% e margem operacional 20%: tributos R$ 6.000,00, lucro antes R$ 20.000,00 e lucro após R$ 14.000,00.",
      ["Simulação gerencial com alíquotas configuráveis. Não constitui cálculo fiscal oficial nem dispensa contador.",
       "Regimes como Simples Nacional possuem faixas, anexos e fatores R; Lucro Presumido/Real têm bases próprias. Valide sempre com profissional habilitado."]),

    C("T02", "T02_CENARIOS_TRIBUTARIOS", "Comparação de cenários tributários", "Tributárias e empresariais",
      "Compara três regimes tributários simplificados a partir de alíquotas efetivas configuráveis e aponta o de menor custo estimado.",
      [I("faturamento", "Faturamento anual", "R$", 1200000.0, "money", "Receita bruta anual."),
       I("aliquota_simples", "Alíquota efetiva — Simples Nacional", "%", 0.06, "pct", "Alíquota efetiva estimada configurável.", max=1),
       I("aliquota_presumido", "Alíquota efetiva — Lucro Presumido", "%", 0.133, "pct", "Alíquota efetiva estimada configurável.", max=1),
       I("aliquota_real", "Alíquota efetiva — Lucro Real", "%", 0.24, "pct", "Alíquota efetiva estimada configurável.", max=1)],
      [O("trib_simples", "Tributos estimados — Simples Nacional", "R$", "={faturamento}*{aliquota_simples}", "money", "Faturamento × alíquota.", "Simples = Faturamento × Alíquota Simples"),
       O("trib_presumido", "Tributos estimados — Lucro Presumido", "R$", "={faturamento}*{aliquota_presumido}", "money", "Faturamento × alíquota.", "Presumido = Faturamento × Alíquota Presumido"),
       O("trib_real", "Tributos estimados — Lucro Real", "R$", "={faturamento}*{aliquota_real}", "money", "Faturamento × alíquota.", "Real = Faturamento × Alíquota Real"),
       O("menor", "Menor custo tributário estimado", "R$", "=MIN({trib_simples},{trib_presumido},{trib_real})", "money", "Mínimo entre os três regimes.", "Menor = MÍNIMO(Simples; Presumido; Real)", bold=True),
       O("melhor", "Regime com menor custo estimado", "texto", '=IF({trib_simples}={menor},"Simples Nacional",IF({trib_presumido}={menor},"Lucro Presumido","Lucro Real"))', "text", "Regime de menor tributo estimado.", "Melhor = regime associado ao menor valor"),
       O("economia", "Economia vs. maior custo estimado", "R$", "=MAX({trib_simples},{trib_presumido},{trib_real})-{menor}", "money", "Maior custo − menor custo.", "Economia = MÁXIMO − MÍNIMO")],
      [M("m_dif_simples_pres", "Diferença Simples x Presumido", "R$", "={trib_simples}-{trib_presumido}", "money", "Positivo indica Simples mais caro."),
       M("m_dif_pres_real", "Diferença Presumido x Real", "R$", "={trib_presumido}-{trib_real}", "money", "Positivo indica Presumido mais caro.")],
      '="Pelo critério de menor custo estimado, o regime indicado é "&{melhor}&" (R$ "&ROUND({menor},2)&" de tributos anuais). A diferença para o regime mais caro é de R$ "&ROUND({economia},2)&" por ano."',
      "Faturamento R$ 1.200.000,00 e alíquotas efetivas de 6% (Simples), 13,3% (Presumido) e 24% (Real): tributos de R$ 72.000,00, R$ 159.600,00 e R$ 288.000,00 → Simples Nacional.",
      ["Comparação simplificada por alíquota efetiva única: não considera faixas, créditos, substituição tributária, distribuição de lucros, folha ou obrigações acessórias.",
       "As alíquotas são premissas do usuário. Decisão de regime tributário exige análise de contador."]),

    C("T03", "T03_SIMULACAO_CUSTOS", "Simulação de custos", "Tributárias e empresariais",
      "Apura custo total, custo unitário e a composição entre custos fixos e variáveis.",
      [I("custo_fixo", "Custo fixo mensal", "R$", 20000.0, "money", "Custos que não variam com a produção."),
       I("custo_var_unit", "Custo variável unitário", "R$", 15.0, "money", "Custo por unidade produzida."),
       I("quantidade", "Quantidade produzida", "un", 2000.0, "qty", "Volume produzido no período.", min=0.0001)],
      [O("custo_var_total", "Custo variável total", "R$", "={custo_var_unit}*{quantidade}", "money", "Custo variável unitário × quantidade.", "Custo variável total = Custo variável unit. × Quantidade"),
       O("custo_total", "Custo total", "R$", "={custo_fixo}+{custo_var_total}", "money", "Custo fixo + custo variável total.", "Custo total = Custo fixo + Custo variável total", bold=True),
       O("custo_unit_total", "Custo unitário total", "R$", "={custo_total}/{quantidade}", "money", "Custo total ÷ quantidade.", "Custo unit. total = Custo total ÷ Quantidade"),
       O("custo_fixo_unit", "Custo fixo por unidade", "R$", "={custo_fixo}/{quantidade}", "money", "Custo fixo ÷ quantidade.", "Custo fixo unit. = Custo fixo ÷ Quantidade"),
       O("participacao_fixo", "Participação do custo fixo", "%", "=IF({custo_total}<=0,0,{custo_fixo}/{custo_total})", "pct", "Custo fixo ÷ custo total.", "Participação = Custo fixo ÷ Custo total"),
       O("custo_marginal", "Custo marginal por unidade adicional", "R$", "={custo_var_unit}", "money", "Custo variável unitário.", "Custo marginal = Custo variável unitário")],
      [M("m_custo_fixo_unit", "Custo fixo absorvido por unidade", "R$", "={custo_fixo_unit}", "money", "Diluição do custo fixo."),
       M("m_escala", "Efeito de escala: +10% na quantidade", "R$", '=({custo_fixo}+{custo_var_unit}*{quantidade}*1.1)/({quantidade}*1.1)', "money", "Custo unitário com 10% mais volume, mantendo o custo fixo.")],
      '="Custo total de R$ "&ROUND({custo_total},2)&" para "&ROUND({quantidade},0)&" unidades (custo unitário de R$ "&ROUND({custo_unit_total},2)&"). Os custos fixos representam "&ROUND({participacao_fixo}*100,2)&"% do total."',
      "Custo fixo R$ 20.000,00, custo variável unitário R$ 15,00 e 2.000 unidades: custo total R$ 50.000,00, custo unitário R$ 25,00 e custo fixo unitário R$ 10,00.",
      ["Custo fixo unitário cai com o aumento de volume; o custo variável unitário é tratado como constante.",
       "Simulação gerencial de curto prazo; não inclui depreciação, impostos ou custos financeiros se não informados."]),

    C("T04", "T04_SIMULACAO_DESPESAS", "Simulação de despesas", "Tributárias e empresariais",
      "Projeta despesas fixas e variáveis sobre o faturamento e o resultado após despesas a partir do lucro bruto.",
      [I("despesas_fixas", "Despesas fixas mensais", "R$", 30000.0, "money", "Despesas que não variam com o faturamento."),
       I("despesas_var_pct", "Despesas variáveis", "%", 0.05, "pct", "Percentual sobre o faturamento.", max=1),
       I("faturamento", "Faturamento previsto", "R$", 200000.0, "money", "Receita mensal prevista."),
       I("lucro_bruto", "Lucro bruto previsto", "R$", 80000.0, "money", "Receita líquida − custos.")],
      [O("desp_var_valor", "Despesas variáveis (R$)", "R$", "={faturamento}*{despesas_var_pct}", "money", "Faturamento × percentual.", "Despesas variáveis = Faturamento × %"),
       O("despesas_total", "Despesas totais", "R$", "={despesas_fixas}+{desp_var_valor}", "money", "Fixas + variáveis.", "Despesas totais = Fixas + Variáveis", bold=True),
       O("desp_pct", "Despesas totais sobre o faturamento", "%", "=IF({faturamento}<=0,0,{despesas_total}/{faturamento})", "pct", "Despesas totais ÷ faturamento.", "Despesas % = Despesas totais ÷ Faturamento"),
       O("resultado", "Resultado antes de tributos sobre o lucro", "R$", "={lucro_bruto}-{despesas_total}", "money", "Lucro bruto − despesas totais.", "Resultado = Lucro bruto − Despesas totais"),
       O("margem_resultado", "Margem do resultado", "%", "=IF({faturamento}<=0,0,{resultado}/{faturamento})", "pct", "Resultado ÷ faturamento.", "Margem = Resultado ÷ Faturamento")],
      [M("m_ponto_desp", "Faturamento de cobertura das despesas fixas", "R$", '=IF({despesas_var_pct}>=1,"",{despesas_fixas}/(1-{despesas_var_pct}))', "money", "Fixas ÷ (1 − % variável), antes de custos.")],
      '=IF({resultado}>=0,"As despesas totais somam R$ "&ROUND({despesas_total},2)&" ("&ROUND({desp_pct}*100,2)&"% do faturamento) e o resultado antes de tributos sobre o lucro é R$ "&ROUND({resultado},2)&".","As despesas totais de R$ "&ROUND({despesas_total},2)&" superam o lucro bruto: prejuízo de R$ "&ROUND(ABS({resultado}),2)&".")',
      "Despesas fixas R$ 30.000, variáveis 5%, faturamento R$ 200.000 e lucro bruto R$ 80.000: despesas totais R$ 40.000, 20% do faturamento, resultado R$ 40.000 (20%).",
      ["Resultado antes de tributos sobre o lucro; não inclui IRPJ/CSLL, depreciação ou resultado financeiro.",
       "O lucro bruto deve ser coerente com o faturamento informado."]),

    C("T05", "T05_ORCAMENTO_EMPRESARIAL", "Formação de orçamento empresarial", "Tributárias e empresariais",
      "Monta um orçamento anual simplificado com receita, custos variáveis, despesas fixas, tributos e investimentos, apurando resultado e fluxo após investimentos.",
      [I("receita", "Receita anual prevista", "R$", 1200000.0, "money", "Faturamento anual previsto."),
       I("custos_var_pct", "Custos variáveis (% da receita)", "%", 0.40, "pct", "CMV e custos variáveis.", max=1),
       I("despesas_fixas_mes", "Despesas fixas mensais", "R$", 25000.0, "money", "Despesas fixas por mês."),
       I("tributos_pct", "Tributos sobre a receita", "%", 0.08, "pct", "Alíquota estimada configurável.", max=1),
       I("investimentos", "Investimentos no ano", "R$", 60000.0, "money", "Aquisições de ativos e projetos.")],
      [O("custos_var", "Custos variáveis anuais", "R$", "={receita}*{custos_var_pct}", "money", "Receita × percentual.", "Custos variáveis = Receita × %"),
       O("despesas_fixas_ano", "Despesas fixas anuais", "R$", "={despesas_fixas_mes}*12", "money", "Despesas fixas mensais × 12.", "Despesas fixas anuais = Mensal × 12"),
       O("tributos", "Tributos estimados", "R$", "={receita}*{tributos_pct}", "money", "Receita × alíquota.", "Tributos = Receita × %"),
       O("resultado", "Resultado operacional projetado", "R$", "={receita}-{custos_var}-{despesas_fixas_ano}-{tributos}", "money", "Receita − custos − despesas − tributos.", "Resultado = Receita − Custos variáveis − Despesas fixas − Tributos", bold=True),
       O("margem", "Margem operacional projetada", "%", "=IF({receita}<=0,0,{resultado}/{receita})", "pct", "Resultado ÷ receita.", "Margem = Resultado ÷ Receita"),
       O("fluxo_pos_invest", "Fluxo após investimentos", "R$", "={resultado}-{investimentos}", "money", "Resultado − investimentos.", "Fluxo após investimentos = Resultado − Investimentos")],
      [M("m_custo_total", "Total de custos, despesas e tributos", "R$", "={custos_var}+{despesas_fixas_ano}+{tributos}", "money", "Somatório das saídas operacionais."),
       M("m_ponto_eq", "Receita de equilíbrio", "R$", '=IF((1-{custos_var_pct}-{tributos_pct})<=0,"",{despesas_fixas_ano}/(1-{custos_var_pct}-{tributos_pct}))', "money", "Despesas fixas ÷ margem de contribuição percentual.")],
      '="Resultado operacional projetado de R$ "&ROUND({resultado},2)&" (margem de "&ROUND({margem}*100,2)&"%). Após R$ "&ROUND({investimentos},2)&" em investimentos, o fluxo projetado é R$ "&ROUND({fluxo_pos_invest},2)&"."',
      "Receita R$ 1.200.000,00, custos variáveis 40%, despesas fixas R$ 25.000,00/mês, tributos 8% e investimentos R$ 60.000,00: resultado operacional R$ 324.000,00 (27%) e fluxo após investimentos R$ 264.000,00.",
      ["Orçamento gerencial simplificado; não substitui o orçamento contábil-financeiro completo nem o planejamento tributário.",
       "Tributos são estimativa configurável; valide com contador. Investimentos não são despesa operacional, por isso aparecem após o resultado."]),
]

# valida que códigos e abas são únicos
assert len(CALCS) == 45, len(CALCS)
assert len({c["code"] for c in CALCS}) == 45
assert len({c["sheet"] for c in CALCS}) == 45
for _c in CALCS:
    assert len(_c["sheet"]) <= 31, _c["sheet"]


def build_calculator(wb, calc: dict, layout: Layout):
    ws = new_custom(wb, calc["sheet"], f"{calc['code']} · {calc['title'].upper()}", calc["objective"],
                    [40, 22, 12, 66], S.C["silver200"], nav_target="CALCULADORAS", zoom=95)
    ws.page_setup.orientation = "portrait"
    ws.print_title_rows = "1:3"
    last = 4
    tokens: dict[str, str] = {k: v for k, v in layout.tokens_for("00_CONFIG").items() if k.startswith(("rng:", "cell:"))}
    map_cells = {"sheet": calc["sheet"], "code": calc["code"], "title": calc["title"], "inputs": {}, "outputs": {}, "memory": {}}

    def header_row(r, headers):
        for j, h in enumerate(headers, start=1):
            c = ws.cell(r, j, h)
            c.font = S.HEADER_FONT
            c.fill = S.FILL["graphite800"]
            c.border = S.THIN_HEADER
            c.alignment = S.ALIGNMENTS["header"]
        ws.row_dimensions[r].height = 24

    def write_inputs(r):
        for inp in calc["inputs"]:
            tokens[inp["key"]] = f"$B${r}"
            map_cells["inputs"][inp["key"]] = f"B{r}"
            a = ws.cell(r, 1, inp["label"]); a.font = S.BOLD_FONT; a.fill = S.FILL["chrome"]; a.border = S.THIN_FORMULA; a.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            b = ws.cell(r, 2, inp["default"]); b.font = Font(name=S.FONT_NAME, size=11, bold=True, color=S.INK); b.fill = S.FILL["white"]; b.border = S.THIN_INPUT; b.protection = S.UNLOCKED; b.alignment = Alignment(horizontal="right", vertical="center")
            if inp["fmt"] in S.FMT:
                b.number_format = S.FMT[inp["fmt"]]
            unit = ws.cell(r, 3, inp["unit"]); unit.font = S.SMALL_FONT; unit.fill = S.FILL["chrome"]; unit.border = S.THIN_FORMULA; unit.alignment = Alignment(horizontal="center", vertical="center")
            desc = ws.cell(r, 4, inp["desc"]); desc.font = S.SMALL_FONT; desc.fill = S.FILL["chrome"]; desc.border = S.THIN_FORMULA; desc.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            # validação
            if inp.get("options"):
                val = Validation(type="list", formula1='"' + ",".join(inp["options"]) + '"', allow_blank=False,
                                 error_title="Valor inválido", error="Selecione uma opção da lista.")
            elif inp["fmt"] in ("money", "qty", "hours", "int", "pct"):
                if inp["fmt"] == "int":
                    val = vnum(inp.get("min"), inp.get("max"), integer=True)
                else:
                    val = vnum(inp.get("min"), inp.get("max"))
            else:
                val = None
            if val is not None:
                from .builder import add_validation
                add_validation(ws, f"B{r}", val)
            ws.row_dimensions[r].height = 22
            r += 1
        return r, map_cells

    def write_outputs(r, map_cells):
        for out in calc["outputs"]:
            formula = _fmt(out["formula"], tokens)
            tokens[out["key"]] = f"$B${r}"
            map_cells["outputs"][out["key"]] = f"B{r}"
            a = ws.cell(r, 1, out["label"]); a.font = Font(name=S.FONT_NAME, size=10, bold=True, color=S.INK); a.fill = S.FILL["chrome"]; a.border = S.THIN_FORMULA; a.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            b = ws.cell(r, 2, formula); b.font = Font(name=S.FONT_NAME, size=11, bold=True, color=S.INK); b.fill = S.FILL["infoLight"]; b.border = S.LEFT_ACCENT; b.protection = S.LOCKED; b.alignment = Alignment(horizontal="right", vertical="center")
            if out["fmt"] in S.FMT:
                b.number_format = S.FMT[out["fmt"]]
            unit = ws.cell(r, 3, out["unit"]); unit.font = S.SMALL_FONT; unit.fill = S.FILL["chrome"]; unit.border = S.THIN_FORMULA; unit.alignment = Alignment(horizontal="center", vertical="center")
            desc = ws.cell(r, 4, out["desc"]); desc.font = S.SMALL_FONT; desc.fill = S.FILL["chrome"]; desc.border = S.THIN_FORMULA; desc.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            ws.row_dimensions[r].height = 23
            r += 1
        return r

    def write_memory(r, map_cells):
        for mem in calc["memory"]:
            formula = _fmt(mem["formula"], tokens)
            tokens[mem["key"]] = f"$B${r}"
            map_cells["memory"][mem["key"]] = f"B{r}"
            a = ws.cell(r, 1, mem["label"]); a.font = S.SMALL_FONT; a.fill = S.FILL["chrome"]; a.border = S.THIN_FORMULA; a.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            b = ws.cell(r, 2, formula); b.font = S.BASE_FONT; b.fill = S.FILL["silver100"]; b.border = S.THIN_FORMULA; b.protection = S.LOCKED; b.alignment = Alignment(horizontal="right", vertical="center")
            if mem["fmt"] in S.FMT:
                b.number_format = S.FMT[mem["fmt"]]
            unit = ws.cell(r, 3, mem["unit"]); unit.font = S.SMALL_FONT; unit.fill = S.FILL["chrome"]; unit.border = S.THIN_FORMULA; unit.alignment = Alignment(horizontal="center", vertical="center")
            desc = ws.cell(r, 4, mem["desc"]); desc.font = S.SMALL_FONT; desc.fill = S.FILL["chrome"]; desc.border = S.THIN_FORMULA; desc.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            ws.row_dimensions[r].height = 20
            r += 1
        return r

    def block_title(r, title, subtitle=None):
        section_bar(ws, r, last, title)
        return r + 1

    r = 4
    r = block_title(r, "1. DADOS DE ENTRADA")
    header_row(r, ["Parâmetro", "Valor", "Unidade", "Explicação"]); r += 1
    r, _ = write_inputs(r)
    ws.row_dimensions[r].height = 8; r += 1

    r = block_title(r, "2. RESULTADOS")
    header_row(r, ["Indicador", "Valor", "Unidade", "Interpretação / observação"]); r += 1
    r = write_outputs(r, map_cells)
    ws.row_dimensions[r].height = 8; r += 1

    r = block_title(r, "3. MEMÓRIA DE CÁLCULO")
    header_row(r, ["Etapa", "Valor", "Unidade", "Descrição"]); r += 1
    r = write_memory(r, map_cells)
    ws.row_dimensions[r].height = 8; r += 1

    r = block_title(r, "4. INTERPRETAÇÃO")
    interp = _fmt(calc["interpretation"], tokens)
    merge_set(ws, f"A{r}:D{r}", interp, Font(name=S.FONT_NAME, size=10, color=S.INK), S.FILL["infoLight"],
              Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1), border=S.THIN_FORMULA)
    ws.row_dimensions[r].height = 46
    r += 2

    r = block_title(r, "5. EXEMPLO")
    merge_set(ws, f"A{r}:D{r}", calc["example"], S.SMALL_FONT, S.FILL["chrome"],
              Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1), border=S.THIN_FORMULA)
    ws.row_dimensions[r].height = 40
    r += 2

    r = block_title(r, "6. AVISOS E PREMISSAS")
    for w in calc["warnings"]:
        merge_set(ws, f"A{r}:D{r}", "•  " + w, S.SMALL_FONT, S.FILL["alert"],
                  Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
        ws.row_dimensions[r].height = 28
        r += 1
    r += 1

    r = block_title(r, "7. FÓRMULAS UTILIZADAS")
    for out in calc["outputs"]:
        merge_set(ws, f"A{r}:D{r}", f"{out['label']}:  {out['formula_text']}", S.SMALL_FONT, S.FILL["chrome"],
                  Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1), border=S.THIN_FORMULA)
        ws.row_dimensions[r].height = 20
        r += 1
    r += 1
    merge_set(ws, f"A{r}:D{r}", "KORVETLIA SUITE · Calculadora gerencial independente. As fórmulas ficam protegidas contra edição acidental; os campos brancos são editáveis. "
              "Confira premissas e unidades antes de usar o resultado em decisões. PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.",
              S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[r].height = 30
    protect(ws)
    return map_cells


def _hub_hdr(ws, r, headers):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(r, j, h)
        c.font = S.HEADER_FONT
        c.fill = S.FILL["graphite800"]
        c.border = S.THIN_HEADER
        c.alignment = S.ALIGNMENTS["header"]
    ws.row_dimensions[r].height = 24


def build_calc_hub(wb, layout: Layout) -> None:
    ws = new_custom(wb, "CALCULADORAS", "CENTRAL DE CALCULADORAS EMPRESARIAIS",
                    "45 calculadoras independentes, com dados de entrada, resultados, memória de cálculo, interpretação, exemplo e avisos.",
                    [8, 34, 26, 72, 12], S.C["accent"], nav_target="00_INICIO", zoom=95)
    ws.page_setup.orientation = "portrait"
    section_bar(ws, 4, 5, "CALCULADORAS COMERCIAIS E DE PRECIFICAÇÃO")
    r = 5
    _hub_hdr(ws, r, ["Código", "Calculadora", "Categoria", "Objetivo", "Abrir"]); r += 1
    cats = ["Comercial e precificação", "Financeiras", "Estoque", "Tributárias e empresariais"]
    first = True
    for cat in cats:
        for calc in [c for c in CALCS if c["category"] == cat]:
            if not first and calc is [c for c in CALCS if c["category"] == cat][0]:
                r += 1
                section_bar(ws, r, 5, f"CALCULADORAS — {cat.upper()}")
                r += 1
                _hub_hdr(ws, r, ["Código", "Calculadora", "Categoria", "Objetivo", "Abrir"]); r += 1
            first = False
            c1 = ws.cell(r, 1, calc["code"]); c1.font = S.BOLD_FONT; c1.fill = S.FILL["chrome"]; c1.border = S.THIN_FORMULA; c1.alignment = Alignment(horizontal="center", vertical="center")
            c1.hyperlink = Hyperlink(ref=c1.coordinate, location=f"'{calc['sheet']}'!A1", display=calc["code"])
            c2 = ws.cell(r, 2, calc["title"]); c2.font = S.BOLD_FONT; c2.fill = S.FILL["chrome"]; c2.border = S.THIN_FORMULA; c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            c2.hyperlink = Hyperlink(ref=c2.coordinate, location=f"'{calc['sheet']}'!A1", display=calc["title"])
            c3 = ws.cell(r, 3, calc["category"]); c3.font = S.SMALL_FONT; c3.fill = S.FILL["chrome"]; c3.border = S.THIN_FORMULA; c3.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            c4 = ws.cell(r, 4, calc["objective"]); c4.font = S.SMALL_FONT; c4.fill = S.FILL["chrome"]; c4.border = S.THIN_FORMULA; c4.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            c5 = ws.cell(r, 5, "Abrir ▸"); c5.font = S.LINK_FONT; c5.fill = S.FILL["infoLight"]; c5.border = S.THIN_FORMULA; c5.alignment = Alignment(horizontal="center", vertical="center")
            c5.hyperlink = Hyperlink(ref=c5.coordinate, location=f"'{calc['sheet']}'!A1", display="Abrir ▸")
            ws.row_dimensions[r].height = 26
            r += 1
    r += 1
    merge_set(ws, f"A{r}:E{r}", "Todas as calculadoras usam fórmulas de planilha compatíveis com Excel e LibreOffice, sem macros. "
              "Os resultados são estimativas gerenciais e não substituem análises contábeis, jurídicas ou tributárias profissionais.",
              S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[r].height = 32
    protect(ws)
