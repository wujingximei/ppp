<!-- 项目概览中的成员管理，依赖项目接口和 Element Plus 确认框。 -->
<script setup>
import { ref, onMounted } from 'vue'
import { ElMessageBox } from 'element-plus'
import { UserPlus } from 'lucide-vue-next'
import { getMembers, addMember, removeMember } from '../api/projects'

const props = defineProps({ project: Object })
const members = ref([])
const username = ref('')

/** 读取成员和各自角色。 */
async function load() {
  members.value = await getMembers(props.project.id)
}

/** 输入已注册用户的账号进行邀请。 */
async function add() {
  await addMember(props.project.id, username.value)
  username.value = ''
  await load()
}

/** 确认后将成员移出项目。 */
async function remove(person) {
  try {
    await ElMessageBox.confirm('确认移除 ' + person.nickname + ' 吗？', '移除成员', { confirmButtonText: '移除', cancelButtonText: '取消' })
  } catch { return }
  await removeMember(props.project.id, person.id)
  await load()
}

onMounted(load)
</script>
<template>
  <section class="panel">
    <div class="row">
      <h2>项目成员 · {{ members.length }}</h2>
      <form v-if="project.role==='owner'" class="inline" @submit.prevent="add">
        <input v-model.trim="username" required placeholder="输入已注册的用户名">
        <button><UserPlus/>添加成员</button>
      </form>
    </div>
    <div v-for="person in members" :key="person.id" class="row line">
      <div class="inline"><b class="avatar">{{ person.nickname[0] }}</b>{{ person.nickname }} <span>@{{ person.username }}</span></div>
      <span v-if="person.role==='owner'" class="tag">项目负责人</span>
      <button v-else-if="project.role==='owner'" class="plain danger" @click="remove(person)">移除</button>
      <span v-else>成员</span>
    </div>
  </section>
</template>
