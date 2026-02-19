<template>
  <div id="app-container">
  <router-view />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { Capacitor } from '@capacitor/core'
import { SplashScreen } from '@capacitor/splash-screen'
import { StatusBar, Style } from '@capacitor/status-bar'

const authStore = useAuthStore()

onMounted(async () => {
  console.log('🚀 App mounted')
  console.log('📱 Platform:', Capacitor.getPlatform())
  
  try {
    // Capacitor 初始化
    if (Capacitor.isNativePlatform()) {
      console.log('📱 Running on native platform')
      
      // 设置状态栏
      try {
        await StatusBar.setStyle({ style: Style.Light })
        await StatusBar.setBackgroundColor({ color: '#667eea' })
      } catch (e) {
        console.log('StatusBar error:', e)
      }
      
      // 隐藏启动画面
      try {
        await SplashScreen.hide()
      } catch (e) {
        console.log('SplashScreen error:', e)
      }
    }
    
    // 尝试恢复登录状态（不阻塞）
    authStore.initializeAuth().catch(err => {
      console.log('Auth init error (non-blocking):', err)
    })
    
    console.log('✅ App initialized')
  } catch (error) {
    console.error('❌ App初始化失败:', error)
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  /* 禁止iOS双击缩放 */
  touch-action: manipulation;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: #f5f7fa;
  /* 禁止文字选择 */
  -webkit-user-select: none;
  user-select: none;
  /* 禁止长按弹出菜单 */
  -webkit-touch-callout: none;
}

/* 允许输入框选择文字 */
input, textarea, [contenteditable] {
  -webkit-user-select: text;
  user-select: text;
}

#app {
  height: 100vh;
  min-height: 100vh;
  min-height: -webkit-fill-available;
}

/* 全局滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* ========== 移动端全局样式优化 ========== */
@media (max-width: 768px) {
  /* 隐藏移动端滚动条 */
  ::-webkit-scrollbar {
    display: none;
  }
  
  body {
    scrollbar-width: none;
    -ms-overflow-style: none;
  }
  
  /* 优化触摸反馈 */
  button, .el-button, a, [role="button"] {
    -webkit-tap-highlight-color: transparent;
  }
  
  /* 优化输入框体验 */
  input, textarea, select {
    font-size: 16px !important; /* 防止iOS自动缩放 */
  }
  
  /* Element Plus 组件移动端优化 */
  .el-dialog {
    margin: 5vh auto !important;
    max-height: 90vh;
    overflow: auto;
  }
  
  .el-message-box {
    width: 85% !important;
    max-width: 320px;
  }
  
  .el-select-dropdown {
    max-height: 250px;
  }
  
  .el-notification {
    width: calc(100% - 32px) !important;
    right: 16px !important;
    left: 16px !important;
  }
  
  .el-message {
    min-width: auto !important;
    max-width: calc(100% - 32px);
  }
  
  /* 表格移动端优化 */
  .el-table {
    font-size: 12px;
  }
  
  .el-table th, .el-table td {
    padding: 8px 4px;
  }
  
  /* 表单移动端优化 */
  .el-form-item__label {
    font-size: 14px;
  }
  
  .el-input__inner {
    height: 44px;
  }
  
  .el-button {
    min-height: 40px;
  }
  
  .el-button--small {
    min-height: 32px;
  }
}

/* 安全区域适配 */
@supports (padding: env(safe-area-inset-bottom)) {
  #app {
    padding-bottom: env(safe-area-inset-bottom);
  }
}

/* 暗色模式支持（可选） */
@media (prefers-color-scheme: dark) {
  /* 可以在此添加暗色模式样式 */
}
</style>
