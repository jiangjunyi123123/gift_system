import React, { useEffect, useState } from 'react'
import { Button, Card, SearchBar, Toast } from 'antd-mobile'
import { useNavigate } from 'react-router-dom'
import { fetchOrders } from '../api/orders.js'
import { lockOrderStock, releaseOrderStock, generatePurchaseOrder } from '../api/inventory.js'
import { formatCurrency, formatDateTime, normalizeList } from '../utils/format.js'
import SmartImage from '../components/SmartImage.jsx'
import { resolveImageUrl } from '../utils/imageUrl.js'

const STATUS_MAP = {
  draft: '草稿', confirmed: '已确认', paid: '已支付',
  delivered: '已发货', completed: '已完成', cancelled: '已取消'
}

export default function StockLock() {
  const navigate = useNavigate()
  const [keyword, setKeyword] = useState('')
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedOrder, setSelectedOrder] = useState(null)
  const [lockResult, setLockResult] = useState(null)
  const [locking, setLocking] = useState(false)
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const data = await fetchOrders({ page: 1, page_size: 50, search: keyword || undefined })
        const list = Array.isArray(data?.orders) ? data.orders : normalizeList(data)
        setOrders(list.filter((o) => o.status !== 'cancelled'))
      } catch {
        Toast.show({ content: '加载订单失败' })
      } finally {
        setLoading(false)
      }
    }
    const timer = setTimeout(load, 300)
    return () => clearTimeout(timer)
  }, [keyword])

  const handleLockOrder = async (order) => {
    setSelectedOrder(order)
    setLocking(true)
    setLockResult(null)
    try {
      const result = await lockOrderStock(order.id)
      setLockResult(result)
      Toast.show({ content: `锁定完成：${result.shortage_items > 0 ? `${result.shortage_items}项缺货` : '全部满足'}` })
    } catch {
      Toast.show({ content: '锁定失败' })
    } finally {
      setLocking(false)
    }
  }

  const handleRelease = async () => {
    if (!selectedOrder) return
    try {
      await releaseOrderStock(selectedOrder.id)
      Toast.show({ content: '已释放锁定' })
      setLockResult(null)
      setSelectedOrder(null)
    } catch {
      Toast.show({ content: '释放失败' })
    }
  }

  const handleGeneratePurchase = async () => {
    if (!selectedOrder) return
    setGenerating(true)
    try {
      const po = await generatePurchaseOrder(selectedOrder.id)
      Toast.show({ content: `采购单 ${po.purchase_number} 已生成` })
      navigate('/purchase')
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '生成采购单失败' })
    } finally {
      setGenerating(false)
    }
  }

  const shortages = lockResult?.locks?.filter((l) => l.shortage_qty > 0) || []
  const fulfilled = lockResult?.locks?.filter((l) => l.shortage_qty === 0) || []

  return (
    <div className="page stock-lock-page">
      {!selectedOrder && (
        <>
          <Card className="card">
            <div className="card-title">📦 库存订单锁定</div>
            <div className="muted" style={{ marginBottom: 12 }}>选择订单，根据需求量锁定库存，库存不足自动生成采购单</div>
            <SearchBar
              placeholder="搜索订单号/客户"
              value={keyword}
              onChange={setKeyword}
              onClear={() => setKeyword('')}
            />
          </Card>

          {loading && <div className="empty-state">加载中...</div>}

          {!loading && orders.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <div className="empty-text">未找到订单</div>
            </div>
          )}

          {!loading && orders.length > 0 && (
            <div className="stock-lock-order-list">
              {orders.map((order) => (
                <div className="stock-lock-order-card" key={order.id}>
                  <div className="stock-lock-order-header">
                    <div className="stock-lock-order-number">{order.order_number}</div>
                    <span className="order-status">{STATUS_MAP[order.status] || order.status}</span>
                  </div>
                  <div className="stock-lock-order-info">
                    <span>{order.customer_name || order.customer_info?.nickname || '散客'}</span>
                    <span>{formatCurrency(order.total_amount)}</span>
                    <span>{formatDateTime(order.created_at)}</span>
                  </div>
                  {order.notes && (
                    <div className="stock-lock-order-note">📝 {order.notes}</div>
                  )}
                  <Button
                    size="small"
                    color="primary"
                    className="stock-lock-btn"
                    onClick={() => handleLockOrder(order)}
                  >
                    🔒 锁定库存
                  </Button>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {selectedOrder && (
        <>
          <Card className="card">
            <div className="stock-lock-result-header">
              <div>
                <div className="card-title">🔒 锁定结果</div>
                <div className="muted">{selectedOrder.order_number}</div>
                {selectedOrder.notes && (
                  <div className="stock-lock-order-note" style={{ marginTop: 6 }}>📝 {selectedOrder.notes}</div>
                )}
              </div>
              <Button size="small" fill="outline" onClick={() => { setSelectedOrder(null); setLockResult(null) }}>
                返回
              </Button>
            </div>
          </Card>

          {locking && <div className="empty-state">正在锁定库存...</div>}

          {lockResult && (
            <>
              <Card className="card">
                <div className="stock-lock-summary">
                  <div className="stock-lock-stat">
                    <div className="stock-lock-stat-value">{lockResult.total_items}</div>
                    <div className="stock-lock-stat-label">总需求项</div>
                  </div>
                  <div className="stock-lock-stat fulfilled">
                    <div className="stock-lock-stat-value">{fulfilled.length}</div>
                    <div className="stock-lock-stat-label">库存满足</div>
                  </div>
                  <div className="stock-lock-stat shortage">
                    <div className="stock-lock-stat-value">{shortages.length}</div>
                    <div className="stock-lock-stat-label">库存不足</div>
                  </div>
                </div>
              </Card>

              {fulfilled.length > 0 && (
                <Card className="card">
                  <div className="card-title" style={{ color: '#4caf50' }}>✅ 库存满足</div>
                  <div className="stock-lock-items">
                    {fulfilled.map((item) => (
                      <div className="stock-lock-item" key={item.id}>
                        <div className="stock-lock-item-thumb">
                          {item.product_image ? (
                            <SmartImage src={item.product_image} alt={item.product_name} />
                          ) : (
                            <span className="order-thumb-placeholder">📷</span>
                          )}
                        </div>
                        <div className="stock-lock-item-body">
                          <div className="stock-lock-item-name">{item.product_name}</div>
                          <div className="stock-lock-item-spec">{item.specification || '标准'} · {item.product_code}</div>
                        </div>
                        <div className="stock-lock-item-qty">
                          <span className="qty-label">需</span>
                          <span className="qty-value">{item.required_qty}</span>
                          <span className="qty-label">锁</span>
                          <span className="qty-value ok">{item.locked_qty}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </Card>
              )}

              {shortages.length > 0 && (
                <Card className="card">
                  <div className="card-title" style={{ color: '#ff5252' }}>⚠️ 库存不足</div>
                  <div className="stock-lock-items">
                    {shortages.map((item) => (
                      <div className="stock-lock-item shortage" key={item.id}>
                        <div className="stock-lock-item-thumb">
                          {item.product_image ? (
                            <SmartImage src={item.product_image} alt={item.product_name} />
                          ) : (
                            <span className="order-thumb-placeholder">📷</span>
                          )}
                        </div>
                        <div className="stock-lock-item-body">
                          <div className="stock-lock-item-name">{item.product_name}</div>
                          <div className="stock-lock-item-spec">{item.specification || '标准'} · {item.product_code}</div>
                          <div className="stock-lock-item-detail">
                            当前库存 <strong>{item.current_stock}</strong> · 缺 <strong className="shortage-text">{item.shortage_qty}</strong>
                          </div>
                        </div>
                        <div className="stock-lock-item-qty">
                          <span className="qty-label">需</span>
                          <span className="qty-value">{item.required_qty}</span>
                          <span className="qty-label">缺</span>
                          <span className="qty-value shortage-text">{item.shortage_qty}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </Card>
              )}

              <div className="stock-lock-actions">
                {shortages.length > 0 && (
                  <Button block color="danger" size="large" loading={generating} onClick={handleGeneratePurchase}>
                    🛒 生成采购单（{shortages.length}项缺货）
                  </Button>
                )}
                <Button block fill="outline" size="large" onClick={handleRelease}>
                  释放锁定
                </Button>
              </div>
            </>
          )}
        </>
      )}
    </div>
  )
}
