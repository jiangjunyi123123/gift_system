import React, { Suspense } from 'react'
import * as ReactRouter from 'react-router-dom'
import Login from './pages/Login.jsx'
import LoginTest from './pages/Login-test.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Inventory from './pages/Inventory.jsx'
import StockMove from './pages/StockMove.jsx'
import Sales from './pages/Sales.jsx'
import Orders from './pages/Orders.jsx'
import OrderDetail from './pages/OrderDetail.jsx'
import Profile from './pages/Profile.jsx'
import StockLockPage from './pages/StockLock.jsx'
import PurchasePage from './pages/Purchase.jsx'
import SuppliersPage from './pages/Suppliers.jsx'
import LogisticsPage from './pages/Logistics.jsx'
import ProductionPage from './pages/Production.jsx'
import SpotSalesPage from './pages/SpotSales.jsx'
import AppShell from './components/AppShell.jsx'
import DesktopShell from './components/DesktopShell.jsx'
import { hasToken } from './utils/auth.js'
import useIsDesktop from './utils/useIsDesktop.js'

const Home = React.lazy(() => import('./pages/Home.jsx'))

const LoadingFallback = () => (
  <div className="empty-state">加载中...</div>
)

const { Routes, Route, Navigate } = ReactRouter

const AppRoutes = () => (
  <Routes>
    <Route
      path="/"
      element={
        <Suspense fallback={<LoadingFallback />}>
          <Home />
        </Suspense>
      }
    />
    <Route path="/dashboard" element={<Dashboard />} />
    <Route path="/inventory" element={<Inventory />} />
    <Route path="/stock-move" element={<StockMove />} />
    <Route path="/sales" element={<Sales />} />
    <Route path="/orders" element={<Orders />} />
    <Route path="/orders/:id" element={<OrderDetail />} />
    <Route path="/stock-lock" element={<StockLockPage />} />
    <Route path="/purchase" element={<PurchasePage />} />
    <Route path="/suppliers" element={<SuppliersPage />} />
    <Route path="/logistics" element={<LogisticsPage />} />
    <Route path="/production" element={<ProductionPage />} />
    <Route path="/spot-sales" element={<SpotSalesPage />} />
    <Route path="/profile" element={<Profile />} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes>
)

// 路由到主题的映射
const getThemeForRoute = (pathname) => {
  if (pathname === '/' || pathname.startsWith('/dashboard')) return 'theme-red'
  if (pathname.startsWith('/inventory')) return 'theme-yellow'
  if (pathname.startsWith('/stock-move')) return 'theme-cyan'
  if (pathname.startsWith('/sales')) return 'theme-blue'
  if (pathname.startsWith('/orders')) return 'theme-purple'
  if (pathname.startsWith('/stock-lock')) return 'theme-cyan'
  if (pathname.startsWith('/purchase')) return 'theme-yellow'
  if (pathname.startsWith('/suppliers')) return 'theme-green'
  if (pathname.startsWith('/logistics')) return 'theme-cyan'
  if (pathname.startsWith('/production') || pathname.startsWith('/spot-sales')) return 'theme-purple'
  if (pathname.startsWith('/profile')) return 'theme-gold'
  return ''
}

export default function App() {
  const location = ReactRouter.useLocation()
  const isLogin = location.pathname === '/login'
  const authenticated = hasToken()
  const isDesktop = useIsDesktop()
  
  // 获取当前路由的主题类名
  const themeClass = getThemeForRoute(location.pathname)

  // 应用主题类到 body
  React.useEffect(() => {
    if (themeClass) {
      document.body.className = themeClass
    }
    return () => {
      document.body.className = ''
    }
  }, [themeClass])

  if (!authenticated && !isLogin) {
    return <ReactRouter.Navigate to="/login" replace />
  }

  if (isLogin) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/test" element={<LoginTest />} />
        <Route path="*" element={<ReactRouter.Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return isDesktop ? (
    <DesktopShell>
      <AppRoutes />
    </DesktopShell>
  ) : (
    <AppShell>
      <AppRoutes />
    </AppShell>
  )
}

