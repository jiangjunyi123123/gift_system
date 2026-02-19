import request from './request'

export const fetchProducts = async (params = {}) => {
  const response = await request.get('/api/products/', { params })
  return response.data
}

export const fetchProductDetail = async (id) => {
  const response = await request.get(`/api/products/${id}/`)
  return response.data
}

export const createProduct = async (formData) => {
  const response = await request.post('/api/products/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const updateProduct = async (id, payload = {}) => {
  const response = await request.patch(`/api/products/${id}/`, payload)
  return response.data
}
