/** 注册页面与登录检查，依赖 Vue Router 和 Pinia，由 main.js 安装。 */
import { createRouter, createWebHistory } from 'vue-router'
import { useUser } from '../stores/user'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import MainLayout from '../layouts/MainLayout.vue'
import ProjectListView from '../views/ProjectListView.vue'
import ProjectDetailView from '../views/ProjectDetailView.vue'
import TaskListView from '../views/TaskListView.vue'
import TaskDetailView from '../views/TaskDetailView.vue'

/** 进入统计页时才加载图表依赖。 */
function loadStatistics() {
  return import('../views/StatisticsView.vue')
}

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: LoginView },
    { path: '/register', component: RegisterView },
    { path: '/', component: MainLayout, children: [
      { path: '', component: ProjectListView },
      { path: 'projects/:id', component: ProjectDetailView },
      { path: 'projects/:id/tasks', component: TaskListView },
      { path: 'projects/:id/tasks/:task', component: TaskDetailView },
      { path: 'projects/:id/statistics', component: loadStatistics },
    ] },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

/** 路由检查只改善体验，真正的权限由后端判断。 */
async function guard(to) {
  const store = useUser()
  await store.restore()
  const publicPage = ['/login', '/register'].includes(to.path)
  if (!store.user && !publicPage) return '/login'
  if (store.user && publicPage) return '/'
}

router.beforeEach(guard)
export default router
