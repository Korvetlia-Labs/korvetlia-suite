import { useEffect, useRef } from 'react';
import * as echarts from 'echarts/core';
import { BarChart, LineChart, PieChart } from 'echarts/charts';
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import type { EChartsOption } from 'echarts';

echarts.use([BarChart, LineChart, PieChart, GridComponent, LegendComponent, TooltipComponent, CanvasRenderer]);

export function EChart({ option, height = 280, ariaLabel }: { option: EChartsOption; height?: number; ariaLabel?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const chart = echarts.init(el, undefined, { renderer: 'canvas' });
    chart.setOption(option, { notMerge: true });
    const ro = new ResizeObserver(() => chart.resize());
    ro.observe(el);
    return () => {
      ro.disconnect();
      chart.dispose();
    };
  }, [option]);
  return <div ref={ref} className="echart" style={{ height }} role="img" aria-label={ariaLabel ?? 'Gráfico'} />;
}

/** Paleta e estilos compartilhados dos gráficos (tema grafite/prata Korvetlia). */
export const chartTheme = {
  text: '#C3CBD6',
  muted: '#7A8594',
  grid: '#242933',
  colors: ['#C8D0DA', '#6B93B8', '#4E9F6E', '#C9A14A', '#C95C5C', '#9AA4B2', '#8C7BB5', '#4FA3A5'],
};

export function baseTooltip(): EChartsOption['tooltip'] {
  return {
    trigger: 'axis',
    backgroundColor: '#171A20',
    borderColor: '#2A2F39',
    textStyle: { color: '#E2E7EE', fontSize: 12 },
    axisPointer: { type: 'shadow', shadowStyle: { color: 'rgba(200,208,218,0.06)' } },
  };
}

export function baseAxisLabel() {
  return { color: chartTheme.text, fontSize: 11 };
}
