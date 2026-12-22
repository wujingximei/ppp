<!-- 项目入口，由工作区加载，依赖项目 API 和创建弹窗。 -->
<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElDialog } from 'element-plus'
import { ArrowUpRight, Plus, Layers } from 'lucide-vue-next'
import { useRouter } from 'vue-router'
import { listProjects, createProject } from '../api/projects'

const router = useRouter()
const projects = ref(null)
const open = ref(false)
const form = reactive({ name: '', description: '' })

/** 获取当前用户的所有项目。 */
async function load() {
  projects.value = await listProjects()
}

/** 创建成功后进入成员管理所在的概览页。 */
async function create() {
  const project = await createProject(form)
  router.push('/projects/' + project.id)
}

onMounted(load)
</script>

<template>
  <section>
    <header><div><small>工作空间</small><h1>我的项目</h1></div>
      <button class="primary" @click="open=true"><Plus/>新建项目</button>
    </header>
    <p v-if="!projects">正在加载项目…</p>
    <p v-else-if="!projects.length" class="panel empty">还没有项目。新建一个项目，然后邀请已注册的同学加入。</p>
    <div v-else class="cards">
      <RouterLink v-for="item in projects" :key="item.id" class="panel project" :to="'/projects/'+item.id">
        <div class="row"><span class="icon"><Layers/></span><ArrowUpRight/></div>
        <h2>{{ item.name }}</h2><p>{{ item.description || '暂未填写项目简介' }}</p>
        <span class="tag">{{ item.role==='owner' ? '项目负责人' : '项目成员' }}</span>
      </RouterLink>
    </div>
    <ElDialog v-model="open" title="新建项目" width="480px">
      <form class="stack" @submit.prevent="create">
        <label>项目名称<input v-model.trim="form.name" maxlength="80" required></label>
        <label>项目简介<textarea v-model="form.description" maxlength="500"></textarea></label>
        <button class="primary">创建项目</button>
      </form>
    </ElDialog>
  </section>
</template>
