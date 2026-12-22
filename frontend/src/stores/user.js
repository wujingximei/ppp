/** Pinia 共享身份，由路由和页面使用，账号信息来自 auth API。 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { me } from '../api/auth'

/** 创建用户状态，undefined 表示尚未检查，null 表示未登录。 */
function setupUser() {
  const user = ref()
  /** 首次导航时向服务器确认会话。 */
  async function restore() {
    if (user.value === undefined) user.value = await me()
  }
  return { user, restore }
}

export const useUser = defineStore('user', setupUser)
