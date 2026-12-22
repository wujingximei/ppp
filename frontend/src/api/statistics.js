/** 统计接口，依赖 request，供项目概览和统计页使用。 */
import request from './request'

/** 从后端读取汇总数据。 */
export function getStats(id) {
  return request.get('/projects/' + id + '/statistics')
}
