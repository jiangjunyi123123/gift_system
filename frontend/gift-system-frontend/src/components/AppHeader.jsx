import React from 'react'
import { NavBar } from 'antd-mobile'
import { useLocation, useNavigate } from 'react-router-dom'

const titleMap = {
  '/': '工作台',
  '/products': '商品管理',
  '/orders': '订单管理',
  '/profile': '我的'
}

const resolveTitle = (pathname) => {
  if (pathname.startsWith('/orders/')) return '订单详情'
  if (pathname.startsWith('/products/')) return '商品详情'
  return titleMap[pathname] || '礼品仓管'
}

export default function AppHeader() {
  const location = useLocation()
  const navigate = useNavigate()
  const pathname = location.pathname
  const title = resolveTitle(pathname)
  const canGoBack = pathname.startsWith('/orders/') || pathname.startsWith('/products/')

  return (
    <NavBar onBack={canGoBack ? () => navigate(-1) : undefined} back={canGoBack ? '返回' : null}>
      {title}
    </NavBar>
  )
}

