/** 任务请求，依赖 request，由任务列表和详情页调用。 */
import request from './request'

/** 查询当前页任务。 */
export function listTasks(project, params) {
  return request.get('/projects/' + project + '/tasks', { params })
}

/** 创建新任务。 */
export function createTask(project, data) {
  return request.post('/projects/' + project + '/tasks', data)
}

/** 查询详情。 */
export function getTask(id) {
  return request.get('/tasks/' + id)
}

/** 提交已编辑的字段。 */
export function editTask(id, data) {
  return request.patch('/tasks/' + id, data)
}

/** 删除任务。 */
export function deleteTask(id) {
  return request.delete('/tasks/' + id)
}

/** 获取任务历史。 */
export function getLogs(id) {
  return request.get('/tasks/' + id + '/logs')
}
