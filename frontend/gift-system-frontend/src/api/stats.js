import request from './request'

export const fetchTodayStats = async () => {
  const response = await request.get('/api/sales/orders/today_stats/')
  return response.data
}

