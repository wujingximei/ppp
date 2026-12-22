<!-- 项目统计页，依赖统计接口和按需引入的 ECharts，由路由懒加载。 -->
<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts/core'
import { PieChart, BarChart } from 'echarts/charts'
import { TooltipComponent, GridComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { getStats } from '../api/statistics'
import { states } from '../labels'
import Metrics from '../components/Metrics.vue'

echarts.use([PieChart, BarChart, TooltipComponent, GridComponent, LegendComponent, CanvasRenderer])
const props = defineProps({ project: Object })
const stats = ref(null)
const pie = ref(null)
const bar = ref(null)
const charts = []

/** 在容器尺寸发生变化时重新布局。 */
function resize() {
  for (const chart of charts) chart.resize()
}

/** 等待 Vue 插入图表容器后再测量宽度。 */
async function render() {
  stats.value = await getStats(props.project.id)
  await nextTick()
  if (!pie.value) return
  charts.push(echarts.init(pie.value), echarts.init(bar.value))
  const slices = []
  for (const [key, count] of Object.entries(stats.value.states)) {
    slices.push({ name: states[key], value: count })
  }
  charts[0].setOption({
    tooltip: { trigger: 'item' }, legend: { bottom: 0 },
    color: ['#c6cce1', '#5857db', '#19aa86'],
    series: [{ type: 'pie', radius: ['49%', '72%'], label: { show: false }, data: slices }],
  })
  charts[1].setOption({
    tooltip: { trigger: 'axis', renderMode: 'richText' },
    grid: { left: 8, right: 30, bottom: 20, top: 20, containLabel: true },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: { type: 'category', inverse: true, axisLabel: { width: 110, overflow: 'truncate' } },
    series: [{ type: 'bar', encode: { x: 0, y: 1 }, data: bars(), barMaxWidth: 24,
      itemStyle: { color: '#5958de', borderRadius: 5 } }],
  })
  window.addEventListener('resize', resize)
}

/** 横轴表示数量，纵轴按成员名称分类。 */
function bars() {
  const data = []
  for (const person of stats.value.people) data.push([person.value, person.name])
  return data
}

/** 离开页面时释放画布。 */
function cleanup() {
  window.removeEventListener('resize', resize)
  for (const chart of charts) chart.dispose()
}

onMounted(render)
onBeforeUnmount(cleanup)
</script>

<template>
  <section>
    <header><div><small>{{ project.name }}</small><h1>数据统计</h1></div></header>
    <Metrics v-if="stats" :stats="stats"/>
    <div v-if="stats?.total" class="pair">
      <section class="panel"><h2>任务状态分布</h2><div class="chart" ref="pie"></div></section>
      <section class="panel"><h2>任务分配</h2><div class="chart" ref="bar" :style="{height: Math.max(310,stats.people.length*40)+'px'}"></div></section>
    </div>
    <p v-else>{{ stats ? '创建任务后即可查看图表。' : '正在汇总数据…' }}</p>
    <p>按北京时间统计。逾期指截止日期早于今天、尚未完成的任务。任务分配只展示有任务的成员及未分配项。</p>
  </section>
</template>
