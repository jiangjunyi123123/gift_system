export const formatCurrency = (value) => {
  const number = Number(value || 0)
  return `¥${number.toFixed(2)}`
}

export const formatDateTime = (value) => {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleString()
}

/** 格式化为简短日期，用于列表展示（如：2/14 或 2025-02-14） */
export const formatDateShort = (value) => {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleDateString('zh-CN', { month: 'numeric', day: 'numeric', year: 'numeric' })
}

export const normalizeList = (payload) => {
  if (Array.isArray(payload)) {
    return payload
  }
  if (payload && Array.isArray(payload.results)) {
    return payload.results
  }
  if (payload && Array.isArray(payload.products)) {
    return payload.products
  }
  return []
}

