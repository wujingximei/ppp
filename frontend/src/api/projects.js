/** 项目接口，依赖 request，由项目列表、布局和成员组件调用。 */
import request from './request'

/** 查询我的项目。 */
export function listProjects() {
  return request.get('/projects')
}

/** 查询项目和角色。 */
export function getProject(id) {
  return request.get('/projects/' + id)
}

/** 创建项目。 */
export function createProject(data) {
  return request.post('/projects', data)
}

/** 修改项目资料。 */
export function editProject(id, data) {
  return request.patch('/projects/' + id, data)
}

/** 获取成员列表。 */
export function getMembers(id) {
  return request.get('/projects/' + id + '/members')
}

/** 按账号加入项目。 */
export function addMember(id, username) {
  return request.post('/projects/' + id + '/members', { username })
}

/** 移出成员。 */
export function removeMember(id, uid) {
  return request.delete('/projects/' + id + '/members/' + uid)
}
