<!-- 任务列表页，由路由加载。依赖任务、成员接口和分页、表单组件。 -->
<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElPagination } from 'element-plus'
import { Plus, Search } from 'lucide-vue-next'
import { listTasks, createTask } from '../api/tasks'
import { getMembers } from '../api/projects'
import { states, priorities } from '../labels'
import StatusTag from '../components/StatusTag.vue'
import TaskForm from '../components/TaskForm.vue'

const props = defineProps({ project: Object })
const members = ref([])
const result = ref({ items: [], total: 0 })
const loading = ref(true)
const open = ref(false)
const filters = reactive({ q: '', status: null, priority: null, assignee_id: null, page: 1 })

/** 查询指定页，空筛选值不会被 Axios 放入 URL。 */
async function load(page = 1) {
  loading.value = true
  filters.page = page
  try {
    result.value = await listTasks(props.project.id, filters)
  } finally {
    loading.value = false
  }
}

/** 将成员 ID 转为昵称。 */
function nameOf(id) {
  for (const member of members.value) {
    if (member.id === id) return member.nickname
  }
  return '未分配'
}

/** 创建后清除旧筛选条件，在第一页展示刚创建的任务。 */
async function handleCreateTask(data) {
  await createTask(props.project.id, data)
  open.value = false
  Object.assign(filters, { q: '', status: null, priority: null, assignee_id: null })
  await load()
}

/** 准备负责人选项和第一页数据。 */
async function init() {
  members.value = await getMembers(props.project.id)
  await load()
}

onMounted(init)
</script>

<template>
  <section>
    <header>
      <div><small>{{ project.name }}</small><h1>任务列表 <span>{{ result.total }}</span></h1></div>
      <button class="primary" @click="open=true"><Plus/>创建任务</button>
    </header>
    <form class="filters" @submit.prevent="load()">
      <input v-model.trim="filters.q" placeholder="搜索任务标题" type="search" aria-label="搜索任务标题">
      <select v-model="filters.status" aria-label="状态" @change="load()">
        <option :value="null">全部状态</option><option v-for="(v,k) in states" :key="k" :value="k">{{ v }}</option>
      </select>
      <select v-model="filters.priority" aria-label="优先级" @change="load()">
        <option :value="null">全部优先级</option><option v-for="(v,k) in priorities" :key="k" :value="k">{{ v }}</option>
      </select>
      <select v-model="filters.assignee_id" aria-label="负责人" @change="load()">
        <option :value="null">全部负责人</option><option v-for="m in members" :key="m.id" :value="m.id">{{ m.nickname }}</option>
      </select>
      <button><Search/>查询</button>
    </form>
    <div class="panel table">
      <table>
        <thead><tr><th>任务名称</th><th>负责人</th><th>状态</th><th>优先级</th><th>截止日期</th></tr></thead>
        <tbody>
          <tr v-for="t in result.items" :key="t.id">
            <td><RouterLink :to="'/projects/'+project.id+'/tasks/'+t.id">{{ t.title }}</RouterLink></td>
            <td>{{ nameOf(t.assignee_id) }}</td><td><StatusTag :status="t.status"/></td>
            <td><span :class="t.priority">● {{ priorities[t.priority] }}</span></td><td>{{ t.due_date || '—' }}</td>
          </tr>
        </tbody>
      </table>
      <p class="empty" v-if="loading">正在加载…</p>
      <p class="empty" v-else-if="!result.total">没有符合条件的任务</p>
    </div>
    <ElPagination v-if="result.total>10" layout="prev, pager, next" :total="result.total" :current-page="filters.page" @current-change="load"/>
    <TaskForm v-if="open" :members="members" @save="handleCreateTask" @close="open=false"/>
  </section>
</template>
