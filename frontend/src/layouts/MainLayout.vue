<!-- 工作区外壳，由路由加载，依赖项目资料、账号状态和 Element Plus 弹窗。 -->
<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElDialog } from 'element-plus'
import { Folders, LayoutDashboard, ListChecks, ChartPie, LogOut, PencilLine } from 'lucide-vue-next'
import { useUser } from '../stores/user'
import { logout, rename } from '../api/auth'
import { getProject } from '../api/projects'

const route = useRoute()
const router = useRouter()
const store = useUser()
const project = ref(null)
const editing = ref(false)
const nickname = ref(store.user.nickname)

/** 路由参数决定左侧导航使用哪个项目。 */
function currentProject() {
  return route.params.id
}

/** 切换项目或修改资料时重新加载。 */
async function loadProject() {
  project.value = null
  if (route.params.id) project.value = await getProject(route.params.id)
}

/** 同步更新侧栏昵称。 */
async function save() {
  store.user = await rename(nickname.value)
  editing.value = false
}

/** 清除服务端会话和前端状态。 */
async function exit() {
  await logout()
  store.user = null
  router.replace('/login')
}

watch(currentProject, loadProject, { immediate: true })
</script>

<template>
  <div v-if="store.user" class="workspace">
    <aside>
      <RouterLink class="brand" to="/"><img src="/mark.svg" alt="">TaskFlow</RouterLink>
      <nav>
        <RouterLink to="/"><Folders/>我的项目</RouterLink>
        <template v-if="project">
          <small>{{ project.name }}</small>
          <RouterLink :to="'/projects/'+project.id"><LayoutDashboard/>项目概览</RouterLink>
          <RouterLink :to="'/projects/'+project.id+'/tasks'" :class="{ active: route.params.task }"><ListChecks/>任务列表</RouterLink>
          <RouterLink :to="'/projects/'+project.id+'/statistics'"><ChartPie/>数据统计</RouterLink>
        </template>
      </nav>
      <div class="identity">
        <button class="plain" @click="editing=true"><b class="avatar">{{ store.user.nickname[0] }}</b>{{ store.user.nickname }}<PencilLine :size="14"/></button>
        <button class="plain" aria-label="退出登录" title="退出登录" @click="exit"><LogOut/></button>
      </div>
    </aside>
    <main class="content">
      <RouterView v-if="!route.params.id || project" :key="route.path" :project="project" @refresh="loadProject"/>
      <p v-else>正在读取项目…</p>
    </main>
    <ElDialog v-model="editing" title="个人资料" width="400px">
      <form class="stack" @submit.prevent="save">
        <label>昵称<input v-model.trim="nickname" required maxlength="40"></label>
        <button class="primary">保存</button>
      </form>
    </ElDialog>
  </div>
</template>
