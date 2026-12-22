/** Axios 公共实例，供各 api 文件使用。错误交给 Element Plus 消息条展示。 */
import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({ baseURL: '/api', timeout: 12000 })

/** 将响应内容交给页面，省去重复取 data。 */
function unpack(response) {
  return response.data
}

/** 统一显示错误，登录状态探测失败时保持安静。 */
function report(error) {
  if (error.config?.silent && error.response?.status === 401) return null
  const detail = error.response?.data?.detail
  const message = Array.isArray(detail) ? '请检查输入内容的长度和格式' : detail
  ElMessage.error(message || '请求失败，请检查后端服务')
  if (error.response?.status === 401 && location.pathname !== '/login') location.assign('/login')
  return Promise.reject(error)
}

request.interceptors.response.use(unpack, report)
export default request
