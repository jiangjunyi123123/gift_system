import React from 'react'
import { NavBar, TabBar, SafeArea, PullToRefresh } from 'antd-mobile'
import * as ReactRouter from 'react-router-dom'
import logo from '../assets/images/company-logo.png'

const tabs = [
  { key: '/', title: '首页', icon: '🏠' },
  { key: '/inventory', title: '库存', icon: '📦' },
  { key: '/stock-move', title: '出入库', icon: '📥' },
  { key: '/sales', title: '销售', icon: '🧾' },
  { key: '/orders', title: '订单', icon: '📋' },
  { key: '/profile', title: '我的', icon: '👤' }
]

const routeTitles = {
  '/': '',
  '/dashboard': '数据看板',
  '/inventory': '库存总览',
  '/stock-move': '出入库操作',
  '/sales': '销售开单',
  '/orders': '订单中心',
  '/stock-lock': '库存锁定',
  '/purchase': '采购管理',
  '/suppliers': '供应商',
  '/logistics': '物流管理',
  '/production': '生产管理',
  '/spot-sales': '现货销售',
  '/profile': '个人中心'
}

const resolveActiveKey = (pathname) => {
  if (pathname.startsWith('/orders/')) return '/orders'
  if (pathname.startsWith('/dashboard')) return '/'
  if (pathname.startsWith('/inventory')) return '/inventory'
  if (pathname.startsWith('/stock-move')) return '/stock-move'
  if (pathname.startsWith('/sales')) return '/sales'
  if (pathname.startsWith('/profile')) return '/profile'
  if (pathname.startsWith('/suppliers')) return '/suppliers'
  if (pathname.startsWith('/logistics')) return '/logistics'
  if (pathname.startsWith('/production')) return '/production'
  if (pathname.startsWith('/spot-sales')) return '/spot-sales'
  return '/'
}

const resolveTitle = (pathname) => {
  if (pathname.startsWith('/orders/')) return '订单详情'
  return routeTitles[resolveActiveKey(pathname)] || ''
}

export default function AppShell({ children }) {
  const location = ReactRouter.useLocation()
  const navigate = ReactRouter.useNavigate()
  const activeKey = resolveActiveKey(location.pathname)
  const showBrandText = location.pathname === '/'

  return (
    <div className="app-shell">
      <NavBar
        back={null}
        left={
          <button
            type="button"
            className="brand-badge"
            onClick={() => navigate('/')}
          >
            <img className="app-logo" src={logo} alt="品牌logo" />
            {showBrandText && (
              <span className="brand-inline brand-phrase">
              <span className="brand-phrase-main">吾悦有礼</span>
              <span className="brand-phrase-sep">，</span>
              <span className="brand-phrase-sub">高端定制</span>
            </span>
            )}
          </button>
        }
      >
        {resolveTitle(location.pathname)}
      </NavBar>
      <PullToRefresh
        className="app-content"
        onRefresh={async () => {
          window.dispatchEvent(new CustomEvent('app:refresh'))
          await new Promise((resolve) => setTimeout(resolve, 300))
        }}
      >
        {children}
      </PullToRefresh>
      <TabBar
        activeKey={activeKey}
        onChange={(key) => navigate(key)}
      >
        {tabs.map((tab) => (
          <TabBar.Item key={tab.key} icon={tab.icon} title={tab.title} />
        ))}
      </TabBar>
      <SafeArea position="bottom" />
    </div>
  )
}

