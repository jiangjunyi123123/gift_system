import request from './request'

export const userAPI = {
  login(data) {
    return request.post('/token/', data)
  },
  
  register(data) {
    return request.post('/auth/users/register/', data)
  },
  
  getCurrentUser() {
    return request.get('/auth/users/me/')
  },
  
  updateUser(data) {
    return request.patch('/auth/users/me/update/', data)
  },
  
  changePassword(data) {
    return request.post('/auth/users/me/change-password/', data)
  },
  
  getUserList(params) {
    return request.get('/auth/users/', { params })
  },
  
  refreshToken(data) {
    return request.post('/token/refresh/', data)
  }
}