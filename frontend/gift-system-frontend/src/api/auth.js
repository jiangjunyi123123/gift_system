import request from './request'

export const login = async (payload) => {
  const response = await request.post('/api/auth/users/login/', payload)
  return response.data
}

export const fetchMe = async () => {
  const response = await request.get('/api/auth/users/me/')
  return response.data
}

