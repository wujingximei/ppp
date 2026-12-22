/** 账号接口，依赖 request，供用户状态、注册和个人资料使用。 */
import request from './request'

/** 注册账号。 */
export function register(data) {
  return request.post('/auth/register', data)
}

/** 换取会话 Cookie。 */
export function login(data) {
  return request.post('/auth/login', data)
}

/** 结束当前登录。 */
export function logout() {
  return request.post('/auth/logout', {})
}

/** 刷新后尝试恢复身份。 */
export function me() {
  return request.get('/users/me', { silent: true })
}

/** 修改昵称。 */
export function rename(nickname) {
  return request.patch('/users/me', { nickname })
}
