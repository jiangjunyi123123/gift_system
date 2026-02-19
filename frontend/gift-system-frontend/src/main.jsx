import React from 'react'
import { createRoot } from 'react-dom/client'
import { HashRouter } from 'react-router-dom'
import App from './App.jsx'
import './styles/app.css'
import './styles/enhancements.css'
import 'antd-mobile/es/global'
import ErrorBoundary from './components/ErrorBoundary.jsx'
import { diagnoseImages } from './utils/imageDiagnostic.js'

if (import.meta.env.DEV) {
  window.diagnoseImages = diagnoseImages
}

const rootElement = document.getElementById('root')
if (!rootElement) {
  if (window.__showAppError) window.__showAppError('未找到 #root 节点')
  throw new Error('Root element not found')
}

const showFatalError = (msg) => {
  if (typeof window.__showAppError === 'function') {
    window.__showAppError(msg)
  } else {
    rootElement.innerHTML = '<div style="padding:24px;color:#b91c1c;">' + (msg || '加载失败') + '</div>'
  }
}

const root = createRoot(rootElement)

try {
  root.render(
    <React.StrictMode>
      <ErrorBoundary>
        <HashRouter>
          <App />
        </HashRouter>
      </ErrorBoundary>
    </React.StrictMode>
  )
} catch (err) {
  const msg = (err && (err.message || err.stack || err)) || '未知错误'
  showFatalError('首次渲染失败：' + msg)
}

