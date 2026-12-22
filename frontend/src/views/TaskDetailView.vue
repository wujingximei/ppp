<!-- 工作区任务详情。依赖成员、任务和历史接口，组合编辑弹窗及评论区。 -->
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { Pencil, Trash2 } from 'lucide-vue-next'
import { getMembers } from '../api/projects'
import { getTask, editTask, deleteTask, getLogs } from '../api/tasks'
import { useUser } from '../stores/user'
import { states, priorities } from '../labels'
import TaskForm from '../components/TaskForm.vue'
import CommentList from '../components/CommentList.vue'
import StatusTag from '../components/StatusTag.vue'

const props = defineProps({ project: Object })
const router = useRouter()
const id = useRoute().params.task
const uid = useUser().user.id
const task = ref(null)
const logs = ref([])
const members = ref([])
const open = ref(false)
const owner = props.project.role === 'owner'
const back = '/projects/' + props.project.id + '/tasks'

/** 先确认任务属于地址中的项目。 */
async function load() {
  const data = await getTask(id)
  if (data.project_id !== props.project.id) return router.replace('/')
  members.value = await getMembers(props.project.id)
  logs.value = await getLogs(id)
  task.value = data
}

/** 将历史中的字符串 ID 匹配到当前成员，保留已离开的成员编号。 */
function person(value) {
  if (!value) return '未分配'
  for (const m of members.value) {
    if (m.id === Number(value)) return m.nickname
  }
  return '原成员 #' + value
}

/** 把历史的字段名和值转换成一句说明。 */
function describe(log) {
  if (log.action === 'create') return '创建了任务'
  if (log.action === 'status') return '状态：' + states[log.old_value] + ' → ' + states[log.new_value]
  return '负责人：' + person(log.old_value) + ' → ' + person(log.new_value)
}

/** 保存修改并同步操作历史。 */
async function save(data) {
  await editTask(id, data)
  open.value = false
  await load()
}

/** 明确提示级联删除影响。 */
async function remove() {
  try {
    await ElMessageBox.confirm('任务、评论和历史都会永久删除。', '删除任务？', { confirmButtonText: '确认删除', cancelButtonText: '取消' })
  } catch { return }
  await deleteTask(id)
  router.replace(back)
}

onMounted(load)
</script>

<template>
  <section v-if="task">
    <header>
      <div><RouterLink :to="back">← 任务列表</RouterLink><h1>{{ task.title }}</h1></div>
      <div class="inline">
        <button class="danger" v-if="owner || task.creator_id===uid" @click="remove"><Trash2/>删除任务</button>
        <button class="primary" v-if="owner || [task.creator_id,task.assignee_id].includes(uid)" @click="open=true"><Pencil/>编辑任务</button>
      </div>
    </header>
    <div class="panel">
      <div class="row">
        <StatusTag :status="task.status"/>
        <span>负责人　{{ person(task.assignee_id) }}</span>
        <span>优先级　{{ priorities[task.priority] }}</span>
        <span>截止　{{ task.due_date || '未设置' }}</span>
      </div>
      <p class="prose">{{ task.description || '暂无任务描述' }}</p>
    </div>
    <div class="pair">
      <CommentList :task="task.id"/>
      <section class="panel">
        <h2>操作记录</h2>
        <article class="line" v-for="{ log, nickname } in logs" :key="log.id">
          <small>{{ log.created_at.replace('T',' ') }}</small>
          <p>{{ nickname }} · {{ describe(log) }}</p>
        </article>
      </section>
    </div>
    <TaskForm v-if="open" :task="task" :members="members" @close="open=false" @save="save"/>
  </section>
  <p v-else>正在加载任务…</p>
</template>
