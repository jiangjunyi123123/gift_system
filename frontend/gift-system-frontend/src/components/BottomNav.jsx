import React from 'react'
import { TabBar } from 'antd-mobile'
import { useLocation, useNavigate } from 'react-router-dom'

const tabs = [
  { key: '/', title: '工作台', icon: '🏠' },
  { key: '/products', title: '商品', icon: '📦' },
  { key: '/orders', title: '订单', icon: '🧾' },
  { key: '/profile', title: '我的', icon: '👤' }
]

export default function BottomNav() {
  const location = useLocation()
  const navigate = useNavigate()
  const activeKey = tabs.some((tab) => location.pathname.startsWith(tab.key))
    ? tabs.find((tab) => location.pathname.startsWith(tab.key))?.key
    : '/'

  return (
    <TabBar activeKey={activeKey} onChange={(key) => navigate(key)}>
      {tabs.map((tab) => (
        <TabBar.Item key={tab.key} icon={<span>{tab.icon}</span>} title={tab.title} />
      ))}
    </TabBar>
  )
}

