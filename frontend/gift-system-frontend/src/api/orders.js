import request from './request'

export const fetchOrders = async (params = {}) => {
  const response = await request.get('/api/sales/orders/', { params })
  return response.data
}

/** 订单中心筛选用：获取有签单记录的签单员列表 */
export const fetchSalespersons = async () => {
  const response = await request.get('/api/sales/orders/salespersons/')
  return response.data
}

export const fetchOrderDetail = async (id) => {
  const response = await request.get(`/api/sales/orders/${id}/`)
  return response.data
}

export const deleteOrder = async (id) => {
  const response = await request.delete(`/api/sales/orders/${id}/`)
  return response.data
}

export const updateOrder = async (id, data) => {
  const response = await request.patch(`/api/sales/orders/${id}/`, data)
  return response.data
}