<template>
  <div class="chart-container">
    <div class="chart-title">{{ title }}</div>
    <v-chart
      ref="chartRef"
      class="chart"
      :option="chartOption"
      autoresize
      @click="onChartClick"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { LineChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkLineComponent,
  DataZoomComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { SeriesBatch } from '@/types'

use([
  LineChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkLineComponent,
  DataZoomComponent,
  CanvasRenderer,
])

const props = defineProps<{
  title: string
  seriesBatch: SeriesBatch
  timestamps: number[]
  currentTime: number
}>()

const emit = defineEmits<{ seek: [time: number] }>()

const COLORS = [
  '#60a5fa', '#34d399', '#fbbf24', '#f87171',
  '#a78bfa', '#f472b6', '#38bdf8', '#4ade80',
]

const chartRef = ref<InstanceType<typeof VChart>>()

// 데이터가 바뀔 때만 전체 옵션 재계산 (currentTime 제외)
const chartOption = computed(() => {
  const series = props.seriesBatch.names.map((name, i) => ({
    name,
    type: 'line' as const,
    data: props.timestamps.map((t, fi) => [t, props.seriesBatch.data[i]?.[fi] ?? 0]),
    symbol: 'none',
    lineStyle: { width: 1.5, color: COLORS[i % COLORS.length] },
    markLine: i === 0 ? {
      silent: false,
      symbol: 'none',
      lineStyle: { color: '#ff4444', width: 2, type: 'solid' },
      data: [{ xAxis: props.currentTime }],
      label: { show: false },
      animation: false,
    } : undefined,
  }))

  return {
    backgroundColor: 'transparent',
    grid: { left: 56, right: 16, top: 24, bottom: 40 },
    xAxis: {
      type: 'value',
      name: 'time (s)',
      nameLocation: 'end',
      nameTextStyle: { color: '#64748b', fontSize: 11 },
      axisLine: { lineStyle: { color: '#334155' } },
      axisLabel: { color: '#64748b', fontSize: 11 },
      splitLine: { lineStyle: { color: '#1e293b' } },
      min: props.timestamps[0] ?? 0,
      max: props.timestamps[props.timestamps.length - 1] ?? 1,
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#334155' } },
      axisLabel: { color: '#64748b', fontSize: 11 },
      splitLine: { lineStyle: { color: '#1e293b' } },
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1e293b',
      borderColor: '#334155',
      textStyle: { color: '#e2e8f0', fontSize: 12 },
    },
    legend: {
      textStyle: { color: '#94a3b8', fontSize: 11 },
      top: 2,
    },
    dataZoom: [{ type: 'inside', xAxisIndex: 0 }],
    series,
  }
})

// currentTime 변경 시 markLine만 부분 업데이트 (전체 재계산 방지)
watch(() => props.currentTime, (t) => {
  chartRef.value?.setOption({
    series: [{ markLine: { data: [{ xAxis: t }] } }],
  })
})

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function onChartClick(params: any) {
  const val = params?.value
  if (Array.isArray(val) && val.length >= 1 && typeof val[0] === 'number') {
    emit('seek', val[0])
  }
}
</script>

<style scoped>
.chart-container {
  display: flex;
  flex-direction: column;
  background: #0f172a;
}

.chart-title {
  padding: 8px 16px 0;
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.chart {
  height: 200px;
  width: 100%;
}
</style>
