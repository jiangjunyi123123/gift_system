// src/api/sales.js
import request from './request.js'

// 客户管理 API
export function getCustomers(params) {
  return request({
    url: '/api/sales/customers/',
    method: 'get',
    params
  })
}

export function getCustomerVisits(params) {
  return request({
    url: '/api/sales/customer-visits/',
    method: 'get',
    params
  })
}

export function createCustomerVisit(data) {
  return request({
    url: '/api/sales/customer-visits/',
    method: 'post',
    data
  })
}

export function getCustomer(id) {
  return request({
    url: `/api/sales/customers/${id}/`,
    method: 'get'
  })
}

export function createCustomer(data) {
  return request({
    url: '/api/sales/customers/',
    method: 'post',
    data
  })
}

export function updateCustomer(id, data) {
  return request({
    url: `/api/sales/customers/${id}/`,
    method: 'put',
    data
  })
}

export function deleteCustomer(id) {
  return request({
    url: `/api/sales/customers/${id}/`,
    method: 'delete'
  })
}

// 销售订单 API
export function getOrders(params) {
  return request({
    url: '/api/sales/orders/',
    method: 'get',
    params
  })
}

export function getOrder(id) {
  return request({
    url: `/api/sales/orders/${id}/`,
    method: 'get'
  })
}

export function createOrder(data) {
  return request({
    url: '/api/sales/orders/',
    method: 'post',
    data
  })
}

export function createOrderMultipart(data) {
  return request({
    url: '/api/sales/orders/',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function updateOrder(id, data) {
  return request({
    url: `/api/sales/orders/${id}/`,
    method: 'put',
    data
  })
}

export function deleteOrder(id) {
  return request({
    url: `/api/sales/orders/${id}/`,
    method: 'delete'
  })
}

// 订单统计 API
export function getTodayStats() {
  return request({
    url: '/api/sales/orders/today_stats/',
    method: 'get'
  })
}

export function getSalespersonStats(id) {
  return request({
    url: `/api/sales/orders/salesperson_stats/${id}/`,
    method: 'get'
  })
}

// 批量操作 API
export function batchUpdateOrders(data) {
  return request({
    url: '/api/sales/orders/batch_update/',
    method: 'post',
    data
  })
}

export function exportOrders(params) {
  return request({
    url: '/api/sales/orders/export/',
    method: 'get',
    params,
    responseType: 'blob'
  })
}

// 商品搜索和推荐 API
export function searchProducts(params) {
  return request({
    url: '/api/sales/products/search/',
    method: 'get',
    params
  })
}

export function getRecommendations(params) {
  return request({
    url: '/api/sales/orders/get_recommendations/',
    method: 'get',
    params
  })
}

// 销售会话 API
export function getSessions(params) {
  return request({
    url: '/api/sales/sessions/',
    method: 'get',
    params
  })
}

export function createSession(data) {
  return request({
    url: '/api/sales/sessions/',
    method: 'post',
    data
  })
}

export function updateSession(id, data) {
  return request({
    url: `/api/sales/sessions/${id}/`,
    method: 'put',
    data
  })
}

export function deleteSession(id) {
  return request({
    url: `/api/sales/sessions/${id}/`,
    method: 'delete'
  })
}

// 添加检查客户的方法
export function checkCustomer(phone) {
  return request({
    url: '/api/customers/check/',
    method: 'get',
    params: { phone }
  })
}

// 获取客户历史订单
export function getCustomerOrderHistory(customerId) {
  return request({
    url: `/api/sales/customers/${customerId}/order_history/`,
    method: 'get'
  })
}