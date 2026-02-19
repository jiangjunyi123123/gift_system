import axios from 'axios'
import { Toast } from 'antd-mobile'
import { clearTokens, getAccessToken } from '../utils/auth'

// API 服务器地址配置
// 开发环境(npm run dev)：使用空 baseURL，请求走 Vite 代理到 localhost:8000，只需先启动后端即可
// 生产/打包：使用 VITE_API_BASE_URL；Tauri/Capacitor 需填实际后端 IP
const API_BASE_URL = import.meta.env.DEV
  ? ''
  : (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000')
const API_BASE_URL_FOR_HINT = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

const request = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json'
  }
})

request.interceptors.request.use(
  (config) => {
    const token = getAccessToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

request.interceptors.response.use(
  (response) => response,
  (error) => {
    const { response } = error

    if (response) {
      let errorMessage = '请求失败'
      if (response.data) {
        if (typeof response.data === 'object') {
          if (response.data.detail) {
            const d = response.data.detail
            errorMessage = typeof d === 'string' ? d : (Array.isArray(d) ? d[0] : JSON.stringify(d))
          } else if (response.data.non_field_errors) {
            errorMessage = response.data.non_field_errors[0]
          } else if (response.data.error) {
            errorMessage = response.data.error
          } else {
            for (const key in response.data) {
              if (Array.isArray(response.data[key]) && response.data[key].length > 0) {
                errorMessage = `${key}: ${response.data[key][0]}`
                break
              }
            }
          }
        } else if (typeof response.data === 'string') {
          errorMessage = response.data
        }
      }
      // 无 body 时用状态码提示，便于排查
      if (errorMessage === '请求失败' && response.status) {
        const statusText = { 400: '请求参数错误', 403: '无权限', 404: '资源不存在', 500: '服务器错误' }
        errorMessage = statusText[response.status] || `请求失败 (${response.status})`
      }

      if (response.status === 401) {
        Toast.show({ content: '登录已过期，请重新登录' })
        clearTokens()
        if (!window.location.hash.includes('/login')) {
          window.location.hash = '#/login'
        }
      } else {
        Toast.show({ content: errorMessage })
      }
      if (import.meta.env.DEV) {
        console.error('[API]', response.status, response.config?.url, response.data || error.message)
      }
    } else {
      // 无 response：多为后端未启动、地址错误或超时
      const isDev = import.meta.env.DEV
      const hint = isDev
        ? `请先启动后端：在项目根目录执行 python manage.py runserver（后端地址：${API_BASE_URL_FOR_HINT}）`
        : '请检查网络或联系管理员确认后端服务已启动'
      Toast.show({ content: `网络连接失败。${hint}` })
      if (isDev) {
        console.error('[API] 无响应', error.message, '后端地址:', API_BASE_URL_FOR_HINT)
      }
    }

    return Promise.reject(error)
  }
)

export default request
