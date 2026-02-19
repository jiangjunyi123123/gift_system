import request from './request.js'

export const createStockMove = async (payload) => {
  const response = await request.post('/api/inventory/stock-moves/', payload)
  return response.data
}

export const fetchStockMoves = async (params = {}) => {
  const response = await request.get('/api/inventory/stock-moves/', { params })
  return response.data
}

/** 入库时可选关联的采购项：已下单且未收齐。GET ?product=123&spec=xxx */
export const fetchOpenPurchaseItemsForInbound = async (productId, spec = '') => {
  const params = { product: productId }
  if (spec) params.spec = spec
  const response = await request.get('/api/inventory/purchase-orders/open-items-for-inbound/', { params })
  return response.data
}

export const exportStockMoves = async (params = {}) => {
  const response = await request.get('/api/inventory/stock-moves/export/', {
    params,
    responseType: 'blob'
  })
  return response.data
}

// 库存锁定
export const lockOrderStock = async (orderId) => {
  const response = await request.post('/api/inventory/stock-locks/lock-order/', { order_id: orderId })
  return response.data
}

export const releaseOrderStock = async (orderId) => {
  const response = await request.post('/api/inventory/stock-locks/release-order/', { order_id: orderId })
  return response.data
}

export const fetchStockLocks = async (params = {}) => {
  const response = await request.get('/api/inventory/stock-locks/', { params })
  return response.data
}

// 采购单
export const generatePurchaseOrder = async (orderId) => {
  const response = await request.post('/api/inventory/purchase-orders/generate-from-locks/', { order_id: orderId })
  return response.data
}

export const fetchPurchaseOrders = async (params = {}) => {
  const response = await request.get('/api/inventory/purchase-orders/', { params })
  return response.data
}

export const fetchPurchaseOrderDetail = async (id) => {
  const response = await request.get(`/api/inventory/purchase-orders/${id}/`)
  return response.data
}

/** 按采购单整单更新物流（兼容旧逻辑，建议使用按项） */
export const updatePurchaseTracking = async (id, { tracking_number, express_company }) => {
  const response = await request.patch(`/api/inventory/purchase-orders/${id}/`, {
    tracking_number: tracking_number || '',
    express_company: express_company || ''
  })
  return response.data
}

/** 按采购明细项更新物流单号（每种缺料对应一个单号，供物流管理/供应商填写） */
export const updatePurchaseItemTracking = async (itemId, { tracking_number, express_company }) => {
  const response = await request.patch(`/api/inventory/purchase-items/${itemId}/`, {
    tracking_number: (tracking_number ?? '').toString().trim(),
    express_company: (express_company ?? '').toString().trim()
  })
  return response.data
}

export const updatePurchaseStatus = async (id, newStatus, { items } = {}) => {
  const payload = { status: newStatus }
  if (Array.isArray(items) && items.length > 0) {
    if (newStatus === 'received') {
      payload.items = items.map((it) => ({
        id: it.id,
        received_qty: it.received_qty != null ? Math.max(0, parseInt(it.received_qty, 10) || 0) : undefined
      }))
    } else {
      payload.items = items.map((it) => ({
        id: it.id,
        tracking_number: (it.tracking_number ?? '').toString().trim(),
        express_company: (it.express_company ?? '').toString().trim()
      }))
    }
  }
  const response = await request.patch(`/api/inventory/purchase-orders/${id}/update-status/`, payload)
  return response.data
}

export const deletePurchaseOrder = async (id) => {
  const response = await request.delete(`/api/inventory/purchase-orders/${id}/`)
  return response.data
}

export const fetchWeeklySummary = async (weeks = 1) => {
  const response = await request.get('/api/inventory/stock-locks/weekly-summary/', { params: { weeks } })
  return response.data
}

export const exportWeeklyExcel = async (weeks = 1) => {
  const response = await request.get('/api/inventory/stock-locks/export-weekly-excel/', {
    params: { weeks },
    responseType: 'blob'
  })
  return response.data
}

/** 快递100 物流轨迹查询（后端已配置 key/customer 时返回轨迹，否则报错） */
export const queryTracking = async (trackingNumber, expressCompany) => {
  const response = await request.get('/api/inventory/purchase-orders/tracking-query/', {
    params: { tracking_number: trackingNumber, express_company: expressCompany || '' }
  })
  return response.data
}

/** 生产管理：已到货采购单列表（备料/生产） */
export const fetchProductionOrders = async () => {
  const response = await request.get('/api/inventory/production-orders/')
  return response.data
}

/** 更新生产单状态/损坏/空包 */
export const updateProductionOrder = async (id, payload) => {
  const response = await request.patch(`/api/inventory/production-orders/${id}/`, payload)
  return response.data
}

/** 现货销售：可用量、临期提示、礼盒推荐。GET ?lock_days=10 */
export const fetchSpotSales = async (params = {}) => {
  const response = await request.get('/api/inventory/spot-sales/', { params })
  return response.data
}
