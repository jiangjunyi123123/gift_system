import request from './request.js'

const categoriesAPI = {
  // 获取分类列表
  getCategories() {
    return request({
      url: '/api/categories/',
      method: 'get'
    })
  },

  // 获取分类树
  getCategoryTree() {
    return request({
      url: '/api/categories/tree/',
      method: 'get'
    })
  },

  // 获取分类详情
  getCategory(id) {
    return request({
      url: `/api/categories/${id}/`,
      method: 'get'
    })
  },

  // 创建分类
  createCategory(data) {
    return request({
      url: '/api/categories/',
      method: 'post',
      data: data
    })
  },

  // 更新分类
  updateCategory(id, data) {
    return request({
      url: `/api/categories/${id}/`,
      method: 'put',
      data: data
    })
  },

  // 部分更新分类
  partialUpdateCategory(id, data) {
    return request({
      url: `/api/categories/${id}/`,
      method: 'patch',
      data: data
    })
  },

  // 删除分类
  deleteCategory(id) {
    return request({
      url: `/api/categories/${id}/`,
      method: 'delete'
    })
  },

  // 获取分类下的商品
  getCategoryProducts(id, params = {}) {
    return request({
      url: `/api/categories/${id}/products/`,
      method: 'get',
      params: params
    })
  },

  // 获取分类统计
  getCategoryStatistics() {
    return request({
      url: '/api/categories/statistics/',
      method: 'get'
    })
  },

  // 批量操作分类
  batchUpdateCategories(ids, data) {
    return request({
      url: '/api/categories/batch_update/',
      method: 'post',
      data: {
        ids: ids,
        data: data
      }
    })
  }
}

export default categoriesAPI