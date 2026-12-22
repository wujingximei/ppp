<!-- 工作区概览，由布局传入项目，依赖统计接口及成员组件。 -->
<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ArrowRight, Pencil } from 'lucide-vue-next'
import { ElDialog } from 'element-plus'
import MemberList from '../components/MemberList.vue'
import Metrics from '../components/Metrics.vue'
import { editProject } from '../api/projects'
import { getStats } from '../api/statistics'

const props = defineProps({ project: Object })
const emit = defineEmits(['refresh'])
const form = reactive({ name: props.project.name, description: props.project.description })
const stats = ref(null)
const open = ref(false)

/** 加载项目统计。 */
async function load() {
  stats.value = await getStats(props.project.id)
}

/** 修改后要求外层布局同步侧栏信息。 */
async function save() {
  await editProject(props.project.id, form)
  emit('refresh')
}

onMounted(load)
</script>

<template>
  <section>
    <header>
      <div><small>项目概览</small><h1>{{ project.name }}</h1></div>
      <div class="inline">
        <button v-if="project.role==='owner'" @click="open=true"><Pencil/>编辑项目</button>
        <RouterLink class="primary" :to="'/projects/'+project.id+'/tasks'">查看任务<ArrowRight/></RouterLink>
      </div>
    </header>
    <p>{{ project.description }}</p>
    <Metrics v-if="stats" :stats="stats"/>
    <MemberList :project="project"/>
    <ElDialog v-model="open" title="编辑项目" width="480px">
      <form class="stack" @submit.prevent="save">
        <label>项目名称<input v-model.trim="form.name" maxlength="80" required></label>
        <label>项目简介<textarea v-model="form.description" maxlength="500"></textarea></label>
        <button class="primary">保存</button>
      </form>
    </ElDialog>
  </section>
</template>
