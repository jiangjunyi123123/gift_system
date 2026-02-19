import React, { useState, useCallback, useEffect } from 'react'
import * as ReactRouter from 'react-router-dom'

const ZOOM_OPTIONS = [
  { label: '75%', value: 0.75 },
  { label: '80%', value: 0.8 },
  { label: '90%', value: 0.9 },
  { label: '100%', value: 1 },
  { label: '110%', value: 1.1 },
  { label: '125%', value: 1.25 }
]

const navItems = [
  { path: '/', label: '主页入口', icon: '🏠' },
  { path: '/inventory', label: '库存总览', icon: '📦' },
  { path: '/stock-move', label: '出入库', icon: '📥' },
  { path: '/sales', label: '销售开单', icon: '🧾' },
  { path: '/orders', label: '订单中心', icon: '📋' },
  { path: '/stock-lock', label: '库存锁定', icon: '🔒' },
  { path: '/purchase', label: '采购管理', icon: '🛒' },
  { path: '/suppliers', label: '供应商', icon: '🏭' },
  { path: '/logistics', label: '物流管理', icon: '📦' },
  { path: '/production', label: '生产管理', icon: '🏭' },
  { path: '/spot-sales', label: '现货销售', icon: '🛒' },
  { path: '/profile', label: '个人中心', icon: '👤' }
]

const resolveTitle = (pathname) => {
  if (pathname.startsWith('/orders/')) return '订单详情'
  if (pathname === '/') return ''
  if (pathname.startsWith('/dashboard')) return '数据看板'
  const match = navItems.find((item) => item.path === pathname)
  return match ? match.label : ''
}

export default function DesktopShell({ children }) {
  const location = ReactRouter.useLocation()
  const isHome = location.pathname === '/'
  const [zoom, setZoom] = useState(1)
  const [canZoom, setCanZoom] = useState(false)

  useEffect(() => {
    setCanZoom(Boolean(typeof window !== 'undefined' && window.__TAURI__?.webview))
  }, [])

  const applyZoom = useCallback(async (factor) => {
    if (!window.__TAURI__?.webview) return
    try {
      const wv = window.__TAURI__.webview
      const webview = wv.getCurrentWebview?.() ?? wv.getCurrent?.()
      if (webview && typeof webview.setZoom === 'function') {
        await webview.setZoom(factor)
        setZoom(factor)
      }
    } catch (e) {
      console.warn('设置页面缩放失败', e)
    }
  }, [])

  return (
    <div className="desktop-shell">
      <aside className="desktop-sidebar">
        <ReactRouter.NavLink to="/" className="desktop-brand">
          <div className="brand-phrase">
            <span className="brand-phrase-main">吾悦有礼</span>
            <span className="brand-phrase-sep">，</span>
            <span className="brand-phrase-sub">高端定制</span>
          </div>
        </ReactRouter.NavLink>
        <nav className="desktop-nav">
          {navItems.map((item) => (
            <ReactRouter.NavLink
              key={item.path}
              to={item.path}
              data-label={item.label}
              className={({ isActive }) =>
                `desktop-nav-item${isActive ? ' active' : ''}`
              }
            >
              <span className="desktop-nav-icon">{item.icon}</span>
              {item.label}
            </ReactRouter.NavLink>
          ))}
        </nav>
      </aside>
      <div className={`desktop-main ${isHome ? 'is-home' : ''}`}>
        <header className="desktop-header">
          <div className="desktop-header-title">
            {resolveTitle(location.pathname)}
          </div>
          {canZoom && (
            <div className="desktop-header-zoom">
              <label htmlFor="desktop-zoom-select" className="desktop-zoom-label">页面缩放</label>
              <select
                id="desktop-zoom-select"
                className="desktop-zoom-select"
                value={zoom}
                onChange={(e) => applyZoom(Number(e.target.value))}
                aria-label="页面缩放比例"
              >
                {ZOOM_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          )}
          <div className="desktop-header-tag" />
        </header>
        <div className="desktop-content">{children}</div>
      </div>
    </div>
  )
}

