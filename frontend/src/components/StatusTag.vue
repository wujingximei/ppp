<!-- 任务列表和详情共用的状态标签，依赖 labels 字典。 -->
<script setup>
import { states } from '../labels'
defineProps({ status: String })
</script>
<template><span class="tag" :class="status">{{ states[status] }}</span></template>
