<!-- 登录页，由路由加载。依赖认证接口、Pinia 和公共表单布局。 -->
<script setup>
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { login } from '../api/auth'
import { useUser } from '../stores/user'
import AuthFrame from '../components/AuthFrame.vue'

const router = useRouter()
const store = useUser()
const busy = ref(false)
const form = reactive({ username: useRoute().query.account || '', password: '' })

/** 保存公开资料，浏览器自动保管 Cookie。 */
async function submit() {
  busy.value = true
  try {
    store.user = await login(form)
    await router.replace('/')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <AuthFrame>
    <form class="stack" @submit.prevent="submit">
      <small>TaskFlow / 工作空间</small>
      <h1>欢迎回来</h1>
      <label>用户名<input v-model.trim="form.username" required autocomplete="username" placeholder="输入用户名"></label>
      <label>密码<input v-model="form.password" required type="password" autocomplete="current-password" placeholder="输入密码"></label>
      <button class="primary" :disabled="busy">{{ busy ? '登录中…' : '登录' }}</button>
      <p>还没有账号？ <RouterLink to="/register">创建账号</RouterLink></p>
    </form>
  </AuthFrame>
</template>
