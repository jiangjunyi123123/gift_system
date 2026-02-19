import React, { useEffect, useState } from 'react'
import { Button, Card, List, Toast } from 'antd-mobile'
import { useNavigate } from 'react-router-dom'
import { getTodayStats } from '../api/sales.js'
import { fetchOrders } from '../api/orders.js'
import { fetchProducts } from '../api/products.js'
import { formatCurrency, formatDateTime, normalizeList } from '../utils/format.js'
import useIsDesktop from '../utils/useIsDesktop.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'

const resolveStat = (stats, keys, fallback = 0) => {
  for (const key of keys) {
    if (stats && stats[key] !== undefined && stats[key] !== null) {
      return stats[key]
    }
  }
  return fallback
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [orders, setOrders] = useState([])
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const isDesktop = useIsDesktop()
  const refreshKey = useRefreshSignal()

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        const [statsData, ordersData, productsData] = await Promise.all([
          getTodayStats().catch(() => null),
          fetchOrders({ page: 1, page_size: 5 }).catch(() => []),
          fetchProducts({ page: 1, page_size: 5 }).catch(() => [])
        ])
        setStats(statsData?.data || null)
        setOrders(normalizeList(ordersData))
        setProducts(normalizeList(productsData))
      } catch (error) {
        Toast.show({ content: '加载工作台数据失败' })
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [refreshKey])

  const orderCount = resolveStat(stats, ['order_count', 'total_orders', 'count'])
  const orderAmount = resolveStat(stats, ['sales_amount', 'total_amount', 'amount'])
  const customerCount = resolveStat(stats, ['customer_count', 'customers'])
  const productCount = resolveStat(stats, ['product_count', 'products'])

  const renderOrders = () => {
    if (loading) return <div className="empty-state">正在加载订单...</div>
    if (orders.length === 0) return <div className="empty-state">暂无订单记录</div>
    if (!isDesktop) {
      return (
        <List>
          {orders.map((order) => (
            <List.Item
              key={order.id || order.order_number}
              onClick={() => navigate(`/orders/${order.id}`)}
              description={
                <div className="list-item-subtitle">
                  {formatDateTime(order.created_at || order.createdAt)}
                </div>
              }
            >
              <div className="list-item-title">
                {order.order_number || `订单 #${order.id}`}
              </div>
            </List.Item>
          ))}
        </List>
      )
    }
    return (
      <div className="desktop-table">
        <div className="desktop-table-head">
          <span>订单号</span>
          <span>创建时间</span>
          <span>金额</span>
          <span>操作</span>
        </div>
        {orders.map((order) => (
          <div className="desktop-table-row" key={order.id || order.order_number}>
            <span>{order.order_number || `订单 #${order.id}`}</span>
            <span>{formatDateTime(order.created_at || order.createdAt)}</span>
            <span>{formatCurrency(order.total_amount)}</span>
            <Button size="mini" onClick={() => navigate(`/orders/${order.id}`)}>
              查看
            </Button>
          </div>
        ))}
      </div>
    )
  }

  const renderProducts = () => {
    if (loading) return <div className="empty-state">正在加载商品...</div>
    if (products.length === 0) return <div className="empty-state">暂无商品信息</div>
    if (!isDesktop) {
      return (
        <List>
          {products.map((product) => (
            <List.Item
              key={product.id || product.product_code}
              description={
                <div className="list-item-subtitle">
                  库存：{product.stock_quantity ?? '-'} | 售价：{formatCurrency(product.price)}
                </div>
              }
            >
              <div className="list-item-title">{product.name}</div>
            </List.Item>
          ))}
        </List>
      )
    }
    return (
      <div className="desktop-table">
        <div className="desktop-table-head">
          <span>商品名称</span>
          <span>货号</span>
          <span>库存</span>
          <span>售价</span>
        </div>
        {products.map((product) => (
          <div className="desktop-table-row" key={product.id || product.product_code}>
            <span>{product.name}</span>
            <span>{product.product_code || '-'}</span>
            <span>{product.stock_quantity ?? '-'}</span>
            <span>{formatCurrency(product.price)}</span>
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <div className="page-title">甜礼工作台</div>
          <div className="muted">喜糖与伴手礼今日动态</div>
        </div>
        <Button color="primary" size="small" onClick={() => navigate('/sales')}>
          开新单
        </Button>
      </div>

      <div className={isDesktop ? 'desktop-stat-grid' : 'stat-grid'}>
        <Card className="card">
          <div className="card-title">今日订单</div>
          <div className="stat-value">{orderCount}</div>
          <div className="stat-desc">已处理订单数</div>
        </Card>
        <Card className="card">
          <div className="card-title">今日成交</div>
          <div className="stat-value">{formatCurrency(orderAmount)}</div>
          <div className="stat-desc">销售金额累计</div>
        </Card>
        <Card className="card">
          <div className="card-title">客户数量</div>
          <div className="stat-value">{customerCount}</div>
          <div className="stat-desc">已登记客户</div>
        </Card>
        <Card className="card">
          <div className="card-title">在库商品</div>
          <div className="stat-value">{productCount}</div>
          <div className="stat-desc">已上架商品数</div>
        </Card>
      </div>

      {isDesktop && (
        <Card className="card">
          <div className="card-title">快捷入口</div>
          <div className="desktop-actions">
            <Button color="primary" onClick={() => navigate('/sales')}>快速开单</Button>
            <Button onClick={() => navigate('/orders')}>订单中心</Button>
            <Button onClick={() => navigate('/inventory')}>库存查看</Button>
            <Button onClick={() => navigate('/profile')}>账号设置</Button>
          </div>
        </Card>
      )}

      <Card className="card">
        <div className="section-row">
          <div className="card-title">最新订单</div>
          <Button size="mini" onClick={() => navigate('/orders')}>查看更多</Button>
        </div>
        {renderOrders()}
      </Card>

      <Card className="card">
        <div className="section-row">
          <div className="card-title">热门商品</div>
          <Button size="mini" onClick={() => navigate('/inventory')}>查看库存</Button>
        </div>
        {renderProducts()}
      </Card>
    </div>
  )
}

