import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import type { EChartsOption } from 'echarts';
import {
  AlertTriangle, ArrowUpRight, Banknote, Boxes, CalendarDays, ClipboardList, Landmark, PiggyBank, ReceiptText, TrendingUp, Users, Wallet,
} from 'lucide-react';
import { api, errorMessage, qs } from '../api';
import type { DashboardData } from '../types';
import { brl, monthLabel, num, pct, todayISO } from '../lib/format';
import { Badge, Card, ErrorBox, ProgressBar, Spinner, StatCard, statusTone } from '../components/ui';
import { EChart, baseAxisLabel, baseTooltip, chartTheme } from '../components/EChart';

const moneyK = (v: number) => (Math.abs(v) >= 1000 ? `${num(v / 1000, 2)} mil` : num(v, 2));

export function DashboardPage() {
  const [refDate, setRefDate] = useState(todayISO());
  const query = useQuery({
    queryKey: ['dashboard', refDate],
    queryFn: () => api<DashboardData>(`/dashboard${qs({ date: refDate })}`),
  });

  const d = query.data;

  const vendasOption = useMemo<EChartsOption>(() => {
    const s = d?.series.vendas_mensais ?? [];
    return {
      color: [chartTheme.colors[0], chartTheme.colors[4], chartTheme.colors[2]],
      tooltip: { ...baseTooltip(), valueFormatter: (v) => brl(v) },
      legend: { textStyle: { color: chartTheme.text }, top: 0, icon: 'roundRect', itemWidth: 12, itemHeight: 8 },
      grid: { left: 8, right: 12, top: 36, bottom: 4, containLabel: true },
      xAxis: { type: 'category', data: s.map((x) => monthLabel(x.mes)), axisLabel: baseAxisLabel(), axisLine: { lineStyle: { color: chartTheme.grid } }, axisTick: { show: false } },
      yAxis: { type: 'value', axisLabel: { ...baseAxisLabel(), formatter: (v: number) => moneyK(v) }, splitLine: { lineStyle: { color: chartTheme.grid } } },
      series: [
        { name: 'Receita líquida', type: 'bar', data: s.map((x) => x.receita), barMaxWidth: 22, itemStyle: { borderRadius: [4, 4, 0, 0] } },
        { name: 'Custos', type: 'bar', data: s.map((x) => x.custos), barMaxWidth: 22, itemStyle: { borderRadius: [4, 4, 0, 0] } },
        { name: 'Lucro bruto', type: 'line', data: s.map((x) => x.lucro), smooth: true, symbolSize: 6, lineStyle: { width: 2.5 } },
      ],
    };
  }, [d]);

  const financeiroOption = useMemo<EChartsOption>(() => {
    const s = d?.series.financeiro_mensal ?? [];
    return {
      color: [chartTheme.colors[2], '#8FC7A8', chartTheme.colors[4], '#DB9A9A'],
      tooltip: { ...baseTooltip(), valueFormatter: (v) => brl(v) },
      legend: { textStyle: { color: chartTheme.text }, top: 0, icon: 'roundRect', itemWidth: 12, itemHeight: 8, type: 'scroll' },
      grid: { left: 8, right: 12, top: 36, bottom: 4, containLabel: true },
      xAxis: { type: 'category', data: s.map((x) => monthLabel(x.mes)), axisLabel: baseAxisLabel(), axisLine: { lineStyle: { color: chartTheme.grid } }, axisTick: { show: false } },
      yAxis: { type: 'value', axisLabel: { ...baseAxisLabel(), formatter: (v: number) => moneyK(v) }, splitLine: { lineStyle: { color: chartTheme.grid } } },
      series: [
        { name: 'Receber previsto', type: 'bar', data: s.map((x) => x.receber_previsto), barMaxWidth: 14, itemStyle: { borderRadius: [3, 3, 0, 0] } },
        { name: 'Receber realizado', type: 'bar', data: s.map((x) => x.receber_realizado), barMaxWidth: 14, itemStyle: { borderRadius: [3, 3, 0, 0] } },
        { name: 'Pagar previsto', type: 'bar', data: s.map((x) => x.pagar_previsto), barMaxWidth: 14, itemStyle: { borderRadius: [3, 3, 0, 0] } },
        { name: 'Pagar realizado', type: 'bar', data: s.map((x) => x.pagar_realizado), barMaxWidth: 14, itemStyle: { borderRadius: [3, 3, 0, 0] } },
      ],
    };
  }, [d]);

  const funilOption = useMemo<EChartsOption>(() => {
    const s = [...(d?.series.funil_crm ?? [])].reverse();
    return {
      color: [chartTheme.colors[0], chartTheme.colors[1]],
      tooltip: {
        ...baseTooltip(),
        formatter: (params: unknown) => {
          const arr = params as { dataIndex: number }[];
          const idx = arr[0]?.dataIndex ?? 0;
          const row = s[idx];
          if (!row) return '';
          return `<strong>${row.estagio}</strong><br/>Leads: ${row.qtd}<br/>Potencial: ${brl(row.valor_potencial)}<br/>Ponderado: ${brl(row.valor_ponderado)}`;
        },
      },
      legend: { textStyle: { color: chartTheme.text }, top: 0, icon: 'roundRect', itemWidth: 12, itemHeight: 8 },
      grid: { left: 8, right: 20, top: 34, bottom: 4, containLabel: true },
      xAxis: { type: 'value', axisLabel: { ...baseAxisLabel(), formatter: (v: number) => moneyK(v) }, splitLine: { lineStyle: { color: chartTheme.grid } } },
      yAxis: { type: 'category', data: s.map((x) => `${x.estagio} (${x.qtd})`), axisLabel: baseAxisLabel(), axisLine: { lineStyle: { color: chartTheme.grid } }, axisTick: { show: false } },
      series: [
        { name: 'Valor potencial', type: 'bar', data: s.map((x) => x.valor_potencial), barMaxWidth: 13, itemStyle: { borderRadius: [0, 3, 3, 0] } },
        { name: 'Valor ponderado', type: 'bar', data: s.map((x) => x.valor_ponderado), barMaxWidth: 13, itemStyle: { borderRadius: [0, 3, 3, 0] } },
      ],
    };
  }, [d]);

  const topOption = useMemo<EChartsOption>(() => {
    const s = [...(d?.series.top_produtos ?? [])].reverse();
    return {
      color: [chartTheme.colors[1]],
      tooltip: { ...baseTooltip(), valueFormatter: (v) => brl(v) },
      grid: { left: 8, right: 86, top: 12, bottom: 4, containLabel: true },
      xAxis: { type: 'value', axisLabel: { ...baseAxisLabel(), formatter: (v: number) => moneyK(v) }, splitLine: { lineStyle: { color: chartTheme.grid } } },
      yAxis: { type: 'category', data: s.map((x) => (x.descricao.length > 26 ? `${x.descricao.slice(0, 25)}…` : x.descricao)), axisLabel: baseAxisLabel(), axisLine: { lineStyle: { color: chartTheme.grid } }, axisTick: { show: false } },
      series: [{ name: 'Receita líquida', type: 'bar', data: s.map((x) => x.receita), barMaxWidth: 18, itemStyle: { borderRadius: [0, 4, 4, 0] }, label: { show: true, position: 'right', color: chartTheme.text, fontSize: 11, formatter: (p: { value?: unknown }) => brl(p.value) } }],
    };
  }, [d]);

  const despesasOption = useMemo<EChartsOption>(() => {
    const s = d?.series.despesas_categoria ?? [];
    return {
      color: chartTheme.colors,
      tooltip: { trigger: 'item', backgroundColor: '#171A20', borderColor: '#2A2F39', textStyle: { color: '#E2E7EE' }, formatter: (p: unknown) => {
        const it = p as { name: string; value: number; percent: number };
        return `${it.name}<br/>${brl(it.value)} (${num(it.percent, 2)}%)`;
      } },
      legend: { textStyle: { color: chartTheme.text }, bottom: 0, icon: 'circle', itemWidth: 9, itemHeight: 9 },
      series: [{ type: 'pie', radius: ['48%', '72%'], center: ['50%', '44%'], avoidLabelOverlap: true, itemStyle: { borderColor: '#111318', borderWidth: 2 }, label: { color: chartTheme.text, formatter: '{b}\n{d}%', fontSize: 11 }, data: s.map((x) => ({ name: x.grupo, value: x.valor })) }],
    };
  }, [d]);

  if (query.isLoading && !d) return <Spinner label="Carregando indicadores…" />;
  if (query.isError && !d) return <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />;
  if (!d) return null;

  const k = d.kpis;
  const isEmpty = k.vendas.pedidos === 0 && k.receber.total === 0 && k.pagar.total === 0 && k.crm.total_leads === 0 && k.estoque.itens === 0;
  const alertCount = d.alertas.titulos_vencidos + d.alertas.estoque_baixo + d.alertas.tarefas_atrasadas + d.alertas.os_atrasadas + d.alertas.documentos_vencidos;
  const hasFin = d.series.financeiro_mensal.some((m) => m.receber_previsto || m.pagar_previsto || m.receber_realizado || m.pagar_realizado);

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Visão executiva do negócio</h2>
          <p>
            Indicadores calculados em tempo real a partir do banco SQLite local (data de referência <strong>{refDate.split('-').reverse().join('/')}</strong>). Nada é mockado: pedidos, títulos, estoque e CRM vêm dos seus registros.
          </p>
        </div>
        <div className="page-intro-actions">
          <label className="inline-field">
            <CalendarDays size={15} />
            <span>Data de referência</span>
            <input type="date" value={refDate} onChange={(e) => setRefDate(e.target.value || todayISO())} />
          </label>
        </div>
      </div>

      {isEmpty && (
        <Card className="welcome-card">
          <div className="welcome">
            <div>
              <h3>Comece por aqui</h3>
              <p>Seu banco local está pronto, ainda sem movimentações. Cadastre clientes, produtos e pedidos em <strong>Dados</strong> — ou, para avaliar a aplicação com dados fictícios, execute uma vez o comando abaixo e reinicie o app:</p>
              <pre className="code-block">korvetlia-suite-dashboard demo-data</pre>
            </div>
            <div className="welcome-actions">
              <Link className="btn btn-primary" to="/dados/clients">Cadastrar clientes</Link>
              <Link className="btn" to="/dados/products">Cadastrar produtos</Link>
              <Link className="btn" to="/calculadoras">Abrir calculadoras</Link>
            </div>
          </div>
        </Card>
      )}

      <div className="stat-grid">
        <StatCard label="Receita líquida (pedidos faturados/entregues)" value={brl(k.vendas.receita_liquida)} hint={`${k.vendas.pedidos} pedido(s) · ticket médio ${brl(k.vendas.ticket_medio)}`} tone="accent" icon={<TrendingUp size={18} />} />
        <StatCard label="Lucro bruto" value={brl(k.vendas.lucro_bruto)} hint={`Margem ${pct(k.vendas.margem_bruta)} · custos ${brl(k.vendas.custo_total)}`} tone={k.vendas.lucro_bruto >= 0 ? 'success' : 'danger'} icon={<Banknote size={18} />} />
        <StatCard label="Saldo em caixa e bancos" value={brl(k.caixa.saldo_atual)} hint={`${k.caixa.contas.length} conta(s) · saldo inicial ${brl(k.caixa.saldo_inicial)}`} tone="info" icon={<Wallet size={18} />} />
        <StatCard
          label="A receber em aberto"
          value={brl(k.receber.em_aberto)}
          hint={
            <>
              Vencido {brl(k.receber.vencido)} · inadimplência <strong className={k.receber.vencido > 0 ? 'text-warning' : ''}>{pct(k.receber.inadimplencia_pct)}</strong>
            </>
          }
          tone={k.receber.vencido > 0 ? 'warning' : 'neutral'}
          icon={<ReceiptText size={18} />}
          footer={<ProgressBar value={k.receber.em_aberto > 0 ? k.receber.vencido / k.receber.em_aberto : 0} tone="warning" />}
        />
        <StatCard label="A pagar em aberto" value={brl(k.pagar.em_aberto)} hint={`Vencido ${brl(k.pagar.vencido)} · liquidado ${brl(k.pagar.liquidado)}`} tone={k.pagar.vencido > 0 ? 'warning' : 'neutral'} icon={<Landmark size={18} />} />
        <StatCard label="Estoque (valor a custo)" value={brl(k.estoque.valor_custo)} hint={`${k.estoque.itens} item(ns) · ${k.estoque.abaixo_minimo} abaixo do mínimo`} tone={k.estoque.abaixo_minimo > 0 ? 'warning' : 'neutral'} icon={<Boxes size={18} />} />
        <StatCard label="Pipeline comercial ponderado" value={brl(k.crm.pipeline_ponderado)} hint={`Potencial ${brl(k.crm.pipeline_potencial)} · ${k.crm.leads_abertos} lead(s) aberto(s) · conversão ${pct(k.crm.taxa_conversao)}`} tone="info" icon={<Users size={18} />} />
        <StatCard label="Operações em andamento" value={`${k.operacoes.os_abertas} OS · ${k.operacoes.projetos_ativos} projeto(s)`} hint={`${k.operacoes.os_atrasadas} OS atrasada(s) · ${k.operacoes.tarefas_atrasadas} tarefa(s) atrasada(s)`} tone={k.operacoes.os_atrasadas + k.operacoes.tarefas_atrasadas > 0 ? 'warning' : 'neutral'} icon={<ClipboardList size={18} />} />
      </div>

      {alertCount > 0 && (
        <div className="alert-strip" role="status">
          <span className="alert-title"><AlertTriangle size={16} /> Alertas</span>
          {d.alertas.titulos_vencidos > 0 && <Link className="alert-chip alert-danger" to="/dados/finance_titles">{d.alertas.titulos_vencidos} título(s) vencido(s) · {brl(d.alertas.titulos_vencidos_valor)}</Link>}
          {d.alertas.estoque_baixo > 0 && <Link className="alert-chip alert-warning" to="/dados/stock_balances">{d.alertas.estoque_baixo} item(ns) de estoque em falta/mínimo</Link>}
          {d.alertas.tarefas_atrasadas > 0 && <Link className="alert-chip alert-warning" to="/dados/tasks">{d.alertas.tarefas_atrasadas} tarefa(s) atrasada(s)</Link>}
          {d.alertas.os_atrasadas > 0 && <Link className="alert-chip alert-warning" to="/dados/service_orders">{d.alertas.os_atrasadas} OS fora do prazo</Link>}
          {d.alertas.documentos_vencidos > 0 && <Link className="alert-chip alert-danger" to="/dados/documents">{d.alertas.documentos_vencidos} documento(s) vencido(s)</Link>}
        </div>
      )}

      <div className="chart-grid">
        <Card title="Vendas nos últimos 6 meses" subtitle="Receita líquida, custos e lucro bruto por mês do pedido" actions={<Badge tone="neutral">Pedidos faturados/entregues</Badge>}>
          <EChart option={vendasOption} height={290} ariaLabel="Gráfico de vendas mensais" />
        </Card>
        <Card title="Fluxo financeiro mensal" subtitle="Previsto (por vencimento) x realizado (por data de liquidação)" actions={<Badge tone="neutral">Últimos 6 meses</Badge>}>
          {hasFin ? <EChart option={financeiroOption} height={290} ariaLabel="Gráfico de fluxo financeiro mensal" /> : <p className="muted pad">Sem títulos financeiros nos últimos 6 meses.</p>}
        </Card>
        <Card title="Funil comercial (CRM)" subtitle="Leads e valores por estágio do pipeline" actions={<Link className="btn btn-sm" to="/dados/leads">Ver leads <ArrowUpRight size={13} /></Link>}>
          <EChart option={funilOption} height={290} ariaLabel="Gráfico do funil comercial" />
        </Card>
        <Card title="Top produtos e serviços" subtitle="Receita líquida dos itens de pedidos faturados/entregues" actions={<Link className="btn btn-sm" to="/dados/order_items">Ver itens <ArrowUpRight size={13} /></Link>}>
          {d.series.top_produtos.length > 0 ? <EChart option={topOption} height={290} ariaLabel="Gráfico dos produtos mais vendidos" /> : <p className="muted pad">Nenhum item vendido ainda.</p>}
        </Card>
        <Card title="Despesas por grupo financeiro" subtitle="Títulos a pagar (não cancelados) por grupo da categoria" actions={<Badge tone="neutral">DRE gerencial</Badge>}>
          {d.series.despesas_categoria.length > 0 ? <EChart option={despesasOption} height={280} ariaLabel="Gráfico de despesas por grupo" /> : <p className="muted pad">Sem títulos a pagar cadastrados.</p>}
        </Card>
        <Card title="Metas e resultado" subtitle="Parâmetros CFG_META_FAT e CFG_META_MARGEM">
          <div className="goal-list">
            <div className="goal">
              <div className="goal-head"><span>Meta de faturamento do ano</span><strong>{pct(k.metas.atingimento_faturamento)}</strong></div>
              <ProgressBar value={k.metas.atingimento_faturamento} tone={k.metas.atingimento_faturamento >= 1 ? 'success' : 'accent'} />
              <small>{brl(k.metas.receita_ano)} de {brl(k.metas.meta_faturamento_ano)} {k.metas.meta_faturamento_ano <= 0 && '(defina a meta em Parâmetros)'}</small>
            </div>
            <div className="goal">
              <div className="goal-head"><span>Margem bruta x meta</span><strong>{pct(k.metas.margem_atual)}</strong></div>
              <ProgressBar value={k.metas.meta_margem > 0 ? k.metas.margem_atual / k.metas.meta_margem : 0} tone={k.metas.margem_meta_atingida ? 'success' : 'warning'} />
              <small>Meta: {pct(k.metas.meta_margem)} · {k.metas.margem_meta_atingida ? 'meta atingida' : k.metas.meta_margem <= 0 ? 'sem meta configurada' : 'abaixo da meta'}</small>
            </div>
            <div className="goal mini-stats">
              <div><span>Marketing investido</span><strong>{brl(k.marketing.investimento)}</strong></div>
              <div><span>Receita atribuída</span><strong>{brl(k.marketing.receita_atribuida)}</strong></div>
              <div><span>ROI</span><strong>{pct(k.marketing.roi)}</strong></div>
              <div><span>Compras recebidas</span><strong>{brl(k.compras.valor_recebido)}</strong></div>
              <div><span>Clientes ativos</span><strong>{num(k.crm.clientes_ativos, 0)}</strong></div>
              <div><span>Campanhas de marketing</span><strong>{num(k.marketing.campanhas, 0)}</strong></div>
            </div>
          </div>
        </Card>
      </div>

      {(d.producao || d.administrativo) && (
        <div className="two-col">
          {d.producao && (
            <Card title="Dashboard de produção" subtitle="Ordens de produção, rendimento e custo real" actions={<Link className="btn btn-sm" to="/dados/production_orders">Abrir ordens <ArrowUpRight size={13} /></Link>}>
              <div className="goal mini-stats">
                <div><span>Ordens</span><strong>{num(d.producao.ordens, 0)}</strong></div>
                <div><span>Em aberto</span><strong>{num(d.producao.abertas, 0)}</strong></div>
                <div><span>Atrasadas</span><strong>{num(d.producao.atrasadas, 0)}</strong></div>
                <div><span>Rendimento</span><strong>{pct(d.producao.rendimento)}</strong></div>
                <div><span>Produzido</span><strong>{num(d.producao.produzida, 2)}</strong></div>
                <div><span>Custo total</span><strong>{brl(d.producao.custo_total)}</strong></div>
                <div><span>Fichas técnicas (BOM)</span><strong>{num(d.producao.boms, 0)}</strong></div>
                <div><span>Perdas</span><strong>{num(d.producao.perdas, 2)}</strong></div>
              </div>
              <div className="quick-links">
                <Link className="btn btn-sm" to="/dados/bom_items">Fichas técnicas</Link>
                <Link className="btn btn-sm" to="/dados/production_consumptions">Consumos</Link>
                <Link className="btn btn-sm" to="/dados/warehouses">Depósitos</Link>
              </div>
            </Card>
          )}
          {d.administrativo && (
            <Card title="Dashboard administrativo" subtitle="Pessoas, fiscal gerencial e orçamento" actions={<Link className="btn btn-sm" to="/dados/fiscal_obligations">Abrir obrigações <ArrowUpRight size={13} /></Link>}>
              <div className="goal mini-stats">
                <div><span>Funcionários ativos</span><strong>{num(d.administrativo.funcionarios_ativos, 0)}</strong></div>
                <div><span>Folha mensal</span><strong>{brl(d.administrativo.folha_mensal)}</strong></div>
                <div><span>Dias de ausência</span><strong>{num(d.administrativo.dias_ausencia, 0)}</strong></div>
                <div><span>Reembolsos pendentes</span><strong>{brl(d.administrativo.reembolsos_pendentes)}</strong></div>
                <div><span>Obrigações fiscais</span><strong>{num(d.administrativo.obrigacoes_fiscais, 0)}</strong></div>
                <div><span>Obrigações atrasadas</span><strong>{num(d.administrativo.obrigacoes_atrasadas, 0)}</strong></div>
                <div><span>Tributos em documentos</span><strong>{brl(d.administrativo.tributos_documentos)}</strong></div>
                <div><span>Orçamento realizado</span><strong>{pct(d.administrativo.orcamento_atingimento)}</strong></div>
              </div>
              <div className="quick-links">
                <Link className="btn btn-sm" to="/dados/employees">Equipe</Link>
                <Link className="btn btn-sm" to="/dados/fiscal_documents">Documentos fiscais</Link>
                <Link className="btn btn-sm" to="/dados/budgets">Orçamento</Link>
              </div>
            </Card>
          )}
        </div>
      )}

      <div className="two-col">
        <Card title="Últimos pedidos" subtitle="Com totais derivados dos itens" actions={<Link className="btn btn-sm" to="/dados/orders">Abrir pedidos <ArrowUpRight size={13} /></Link>}>
          {d.ultimos_pedidos.length === 0 ? (
            <p className="muted pad">Nenhum pedido cadastrado.</p>
          ) : (
            <div className="table-wrap">
              <table className="data-table compact">
                <thead>
                  <tr><th>Pedido</th><th>Cliente</th><th>Status</th><th className="num">Receita líquida</th><th className="num">Margem</th></tr>
                </thead>
                <tbody>
                  {d.ultimos_pedidos.map((o) => (
                    <tr key={o.id}>
                      <td className="mono">{o.id}<br /><small className="muted">{o.data?.split('-').reverse().join('/')}</small></td>
                      <td>{o.cliente ?? '—'}</td>
                      <td><Badge tone={statusTone(o.status)}>{o.status}</Badge></td>
                      <td className="num">{brl(o.receita_liquida)}</td>
                      <td className="num">{pct(o.margem_bruta)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
        <Card title="Contas e caixas" subtitle="Saldo inicial + liquidações registradas" actions={<Link className="btn btn-sm" to="/dados/finance_accounts">Gerir contas <ArrowUpRight size={13} /></Link>}>
          {d.contas.length === 0 ? (
            <p className="muted pad">Cadastre contas em Financeiro › Contas e caixas.</p>
          ) : (
            <div className="table-wrap">
              <table className="data-table compact">
                <thead><tr><th>Conta</th><th>Tipo</th><th className="num">Saldo inicial</th><th className="num">Saldo atual</th></tr></thead>
                <tbody>
                  {d.contas.map((c) => (
                    <tr key={c.id}>
                      <td>{c.nome}</td>
                      <td>{c.tipo}</td>
                      <td className="num">{brl(c.saldo_inicial)}</td>
                      <td className="num"><strong>{brl(c.saldo_atual)}</strong></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <div className="legend-note"><PiggyBank size={15} /> O saldo das contas considera apenas liquidações de títulos não cancelados.</div>
        </Card>
      </div>
    </div>
  );
}
