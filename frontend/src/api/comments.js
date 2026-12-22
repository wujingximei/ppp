/** 评论请求，依赖 request，由 CommentList 调用。 */
import request from './request'

/** 查询评论及作者。 */
export function listComments(task) {
  return request.get('/tasks/' + task + '/comments')
}

/** 提交评论。 */
export function postComment(task, content) {
  return request.post('/tasks/' + task + '/comments', { content })
}

/** 删除本人评论。 */
export function removeComment(id) {
  return request.delete('/comments/' + id)
}
