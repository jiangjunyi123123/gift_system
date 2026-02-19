import request from './request.js'

const categoriesAPI = {
  // 获取分类列表 - 主要使用这个
  getCategories() {
    return request({
      url: '/api/categories/',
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
  }

  // 注释掉可能不存在的接口，避免404错误
  // 如果需要这些接口，请确保后端已实现后再取消注释

  /*
  // 获取分类树 - 需要后端实现 /api/categories/tree/
  getCategoryTree() {
    return request({
      url: '/api/categories/tree/',
      method: 'get'
    })
  },

  // 获取分类下的商品 - 需要后端实现 /api/categories/{id}/products/
  getCategoryProducts(id, params = {}) {
    return request({
      url: `/api/categories/${id}/products/`,
      method: 'get',
      params: params
    })
  },

  // 获取分类统计 - 需要后端实现 /api/categories/statistics/
  getCategoryStatistics() {
    return request({
      url: '/api/categories/statistics/',
      method: 'get'
    })
  },

  // 批量操作分类 - 需要后端实现 /api/categories/batch_update/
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
  */
}

export default categoriesAPI
