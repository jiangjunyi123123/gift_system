import request from './request.js'

const userAPI = {
  // 用户登录 - 使用正确的JWT端点
  login(credentials) {
    return request({
      url: '/api/token/',  // 使用JWT标准端点
      method: 'post',
      data: credentials
    })
  },

  // 用户注册
  register(userData) {
    return request({
      url: '/api/auth/users/register/',
      method: 'post',
      data: userData
    })
  },

  // 获取当前用户信息
  getCurrentUser() {
    return request({
      url: '/api/auth/users/me/',
      method: 'get'
    })
  },

  // 更新当前用户信息
  updateCurrentUser(userData) {
    return request({
      url: '/api/auth/users/update_me/',
      method: 'put',
      data: userData
    })
  },

  // 修改密码
  changePassword(passwordData) {
    return request({
      url: '/api/auth/users/change-password/',
      method: 'post',
      data: passwordData
    })
  },

  // 获取用户列表
  getUsers(params = {}) {
    return request({
      url: '/api/auth/users/',
      method: 'get',
      params: {
        page: params.page || 1,
        page_size: params.page_size || 10,
        search: params.search || '',
        role: params.role || '',
        is_active: params.is_active || ''
      }
    })
  },

  // 创建用户
  createUser(userData) {
    return request({
      url: '/api/auth/users/',
      method: 'post',
      data: userData
    })
  },

  // 更新用户
  updateUser(id, userData) {
    return request({
      url: `/api/auth/users/${id}/`,
      method: 'put',
      data: userData
    })
  },

  // 部分更新用户
  partialUpdateUser(id, userData) {
    return request({
      url: `/api/auth/users/${id}/`,
      method: 'patch',
      data: userData
    })
  },

  // 删除用户
  deleteUser(id) {
    return request({
      url: `/api/auth/users/${id}/`,
      method: 'delete'
    })
  },

  // 激活/禁用用户
  toggleUserActive(id) {
    return request({
      url: `/api/auth/users/${id}/activate/`,
      method: 'post'
    })
  },

  // 获取用户统计
  getUserStats() {
    return request({
      url: '/api/auth/users/stats/',
      method: 'get'
    })
  },

  // 刷新 token
  refreshToken(refreshToken) {
    return request({
      url: '/api/token/refresh/',
      method: 'post',
      data: { refresh: refreshToken }
    })
  },

  // 兼容性登录端点
  simpleLogin(credentials) {
    return request({
      url: '/api/simple/login/',
      method: 'post',
      data: credentials
    })
  }
}

export { userAPI }
export default userAPI
