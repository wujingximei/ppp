<!-- 概览和统计页共用的指标，接收后端汇总数据，无独立请求。 -->
<script setup>
defineProps({ stats: Object })
</script>
<template>
  <div class="metrics">
    <div><span>全部任务</span><strong>{{ stats.total }}</strong></div>
    <div><span>进行中</span><strong>{{ stats.states.doing }}</strong></div>
    <div><span>已完成</span><strong class="green">{{ stats.states.done }}</strong></div>
    <div><span>已逾期</span><strong class="danger">{{ stats.overdue }}</strong></div>
  </div>
</template>
