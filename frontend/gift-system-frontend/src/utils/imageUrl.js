const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const resolveImageUrl = (value) => {
  if (!value) return ''
  if (typeof value !== 'string') return ''
  if (value.startsWith('http://') || value.startsWith('https://')) {
    try {
      const apiBase = new URL(API_BASE_URL)
      const url = new URL(value)
      if (['localhost', '127.0.0.1', '0.0.0.0'].includes(url.hostname)) {
        url.protocol = apiBase.protocol
        url.host = apiBase.host
        return url.toString()
      }
    } catch (error) {
      // ignore parse errors and fall back to original value
    }
    return value
  }
  if (value.startsWith('products/')) return `${API_BASE_URL}/media/${value}`
  if (value.startsWith('contracts/')) return `${API_BASE_URL}/media/${value}`
  if (value.startsWith('media/')) return `${API_BASE_URL}/${value}`
  if (value.startsWith('//')) return `http:${value}`
  if (value.startsWith('/')) return `${API_BASE_URL}${value}`
  return `${API_BASE_URL}/${value}`
}

