import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import Vant from 'vant'
import 'vant/lib/index.css'

import App from './App.vue'
import router from './router'
import pinia from './stores'

// 全局错误处理（用于调试）
window.onerror = function(message, source, lineno, colno, error) {
  console.error('全局错误:', message, source, lineno, colno, error)
  // 在移动端显示错误
  if (document.getElementById('app')) {
    const errorDiv = document.createElement('div')
    errorDiv.style.cssText = 'position:fixed;top:0;left:0;right:0;background:red;color:white;padding:10px;z-index:99999;font-size:12px;'
    errorDiv.textContent = `错误: ${message}`
    document.body.appendChild(errorDiv)
  }
  return false
}

// Promise 错误处理
window.addEventListener('unhandledrejection', function(event) {
  console.error('未处理的Promise错误:', event.reason)
})

// 创建应用
const app = createApp(App)

// 全局错误处理器
app.config.errorHandler = (err, vm, info) => {
  console.error('Vue错误:', err, info)
}

// 注册 Element Plus
app.use(ElementPlus, {
  locale: zhCn,
})

// 注册 Vant（移动端组件库）
app.use(Vant)

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 使用路由和状态管理
app.use(router)
app.use(pinia)

// 等待路由准备好后挂载
router.isReady().then(() => {
  app.mount('#app')
  console.log('🚀 应用已挂载')
}).catch(err => {
  console.error('路由初始化失败:', err)
  app.mount('#app')
})
