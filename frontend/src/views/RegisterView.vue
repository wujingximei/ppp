<!-- 注册页，由路由加载。使用公共布局和注册接口。 -->
<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '../api/auth'
import AuthFrame from '../components/AuthFrame.vue'

const router = useRouter()
const form = reactive({ username: '', nickname: '', password: '' })

/** 注册成功后预填登录用户名。 */
async function submit() {
  await register(form)
  router.replace({ path: '/login', query: { account: form.username } })
}
</script>

<template>
  <AuthFrame>
    <form class="stack" @submit.prevent="submit">
      <h1>创建账号</h1>
      <label>用户名<input v-model.trim="form.username" required pattern="[a-zA-Z0-9_]{3,32}" placeholder="3–32 位字母、数字或下划线"></label>
      <label>昵称<input v-model.trim="form.nickname" required maxlength="40" placeholder="团队中的显示名称"></label>
      <label>密码<input v-model="form.password" required minlength="8" maxlength="128" type="password" autocomplete="new-password" placeholder="至少 8 位"></label>
      <button class="primary">注册</button><RouterLink to="/login">返回登录</RouterLink>
    </form>
  </AuthFrame>
</template>
