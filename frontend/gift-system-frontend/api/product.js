// src/api/product.js
import request from './request.js'  // 确保这是相对路径

const productAPI = {
  // 获取商品列表
  getProducts(params = {}) {
    return request({
      url: '/api/products/',
      method: 'get',
      params: {
        page: params.page || 1,
        page_size: params.page_size || 12,
        search: params.search || '',
        category: params.category || '',
        brand: params.brand || '',
        is_active: params.is_active || '',
        ordering: params.ordering || '-created_at'
      }
    })
  },

  // 获取商品详情
  getProduct(id) {
    return request({
      url: `/api/products/${id}/`,
      method: 'get'
    })
  },

  // 创建商品
  createProduct(data) {
    return request({
      url: '/api/products/',
      method: 'post',
      data: data
    })
  },

  // 更新商品
  updateProduct(id, data) {
    return request({
      url: `/api/products/${id}/`,
      method: 'put',
      data: data
    })
  },

  // 部分更新商品
  partialUpdateProduct(id, data) {
    return request({
      url: `/api/products/${id}/`,
      method: 'patch',
      data: data
    })
  },

  // 删除商品
  deleteProduct(id) {
    return request({
      url: `/api/products/${id}/`,
      method: 'delete'
    })
  },

  // 上传商品图片
  uploadProductImage(id, imageFile) {
    const formData = new FormData()
    formData.append('image', imageFile)

    return request({
      url: `/api/products/${id}/upload_image/`,
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 更新库存
  updateStock(id, quantity, action = 'set') {
    return request({
      url: `/api/products/${id}/update_stock/`,
      method: 'patch',
      data: {
        quantity: quantity,
        action: action
      }
    })
  },

  // 获取品牌列表
  getBrands() {
    return request({
      url: '/api/products/brands/',
      method: 'get'
    })
  },

  // 搜索建议
  getSearchSuggestions(query) {
    return request({
      url: '/api/products/search_suggestions/',
      method: 'get',
      params: {
        q: query
      }
    })
  },

  // 批量操作
  batchUpdateProducts(ids, data) {
    return request({
      url: '/api/products/batch_update/',
      method: 'post',
      data: {
        ids: ids,
        data: data
      }
    })
  },

  // 获取分类列表
  getCategories() {
    return request({
      url: '/api/categories/',
      method: 'get'
    })
  }
}

export default productAPI
