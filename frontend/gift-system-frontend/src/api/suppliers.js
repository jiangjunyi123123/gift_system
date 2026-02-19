import request from './request.js'

export const fetchSuppliers = async (params = {}) => {
  const response = await request.get('/api/suppliers/', { params })
  return response.data
}

export const createSupplier = async (data) => {
  const response = await request.post('/api/suppliers/', data)
  return response.data
}

export const updateSupplier = async (id, data) => {
  const response = await request.patch(`/api/suppliers/${id}/`, data)
  return response.data
}

export const deleteSupplier = async (id) => {
  const response = await request.delete(`/api/suppliers/${id}/`)
  return response.data
}

export const fetchShipmentPhotos = async (purchaseOrderId) => {
  const response = await request.get('/api/shipment-photos/', {
    params: { purchase_order: purchaseOrderId }
  })
  return response.data
}

export const uploadShipmentPhoto = async (purchaseOrderId, file, note = '') => {
  const formData = new FormData()
  formData.append('purchase_order', purchaseOrderId)
  formData.append('image', file)
  if (note) formData.append('note', note)
  const response = await request.post('/api/shipment-photos/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const deleteShipmentPhoto = async (id) => {
  const response = await request.delete(`/api/shipment-photos/${id}/`)
  return response.data
}
