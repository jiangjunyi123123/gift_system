import React, { useEffect, useMemo, useState } from 'react'
import { Card, SearchBar, Toast, Button } from 'antd-mobile'
import { useNavigate } from 'react-router-dom'
import { fetchOrders, deleteOrder, fetchSalespersons } from '../api/orders.js'
import { formatCurrency, formatDateShort, normalizeList } from '../utils/format.js'
import useIsDesktop from '../utils/useIsDesktop.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'
import SmartImage from '../components/SmartImage.jsx'
import { resolveImageUrl } from '../utils/imageUrl.js'

const statusMap = {
  draft: '草稿',
  confirmed: '已确认',
  paid: '已支付',
  delivered: '已发货',
  completed: '已完成',
  cancelled: '已取消'
}

const DELIVERY_OPTIONS = [
  { key: '', label: '全部' },
  { key: 'today', label: '今天' },
  { key: 'week', label: '最近7天' },
  { key: 'month', label: '最近3个月' },
  { key: 'range', label: '日期区间' }
]

export default function Orders() {
  const navigate = useNavigate()
  const [keyword, setKeyword] = useState('')
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [salespersons, setSalespersons] = useState([])
  const [delivery, setDelivery] = useState('')
  const [deliveryStart, setDeliveryStart] = useState('')
  const [deliveryEnd, setDeliveryEnd] = useState('')
  const [createdBy, setCreatedBy] = useState('')
  const [orderStatus, setOrderStatus] = useState('')
  useIsDesktop()
  const refreshKey = useRefreshSignal()

  const params = useMemo(() => {
    const payload = { page: 1, page_size: 200 }
    if (keyword) payload.search = keyword
    if (delivery && delivery !== 'range') payload.delivery = delivery
    if (delivery === 'range') {
      if (deliveryStart) payload.delivery_start = deliveryStart
      if (deliveryEnd) payload.delivery_end = deliveryEnd
    }
    if (createdBy) payload.created_by = createdBy
    if (orderStatus) payload.status = orderStatus
    return payload
  }, [keyword, delivery, deliveryStart, deliveryEnd, createdBy, orderStatus])

  useEffect(() => {
    let cancelled = false
    fetchSalespersons()
      .then((data) => { if (!cancelled) setSalespersons(Array.isArray(data) ? data : []) })
      .catch(() => {})
    return () => { cancelled = true }
  }, [])

  useEffect(() => {
    let timer = null
    setLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchOrders(params)
        setOrders(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载订单失败' })
      } finally {
        setLoading(false)
      }
    }, 300)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [params, refreshKey])

  const resolveOrderItems = (order) => {
    if (Array.isArray(order?.items) && order.items.length > 0) {
      return order.items.map((item) => ({
        id: item.id,
        name: item.product_name || item.product_info?.name || item.product?.name || '商品',
        image:
          item.product_image ||
          item.product_info?.image ||
          item.product?.image ||
          ''
      }))
    }
    if (Array.isArray(order?.package_combination) && order.package_combination.length > 0) {
      return order.package_combination.map((item, index) => ({
        id: item.id || `${item.product_code || 'item'}-${index}`,
        name: item.name || item.product_name || '商品',
        image: item.image_url || item.image || ''
      }))
    }
    return []
  }

  const resolveOrderTotal = (order) => {
    if (order?.total_amount !== undefined && order?.total_amount !== null) {
      return Number(order.total_amount)
    }
    const items = Array.isArray(order?.items) ? order.items : []
    return items.reduce((sum, item) => sum + Number(item.subtotal || item.unit_price * item.quantity || 0), 0)
  }

  const resolveOrderQuantity = (order) => {
    if (order?.total_quantity !== undefined && order?.total_quantity !== null) {
      return Number(order.total_quantity)
    }
    if (Array.isArray(order?.items) && order.items.length > 0) {
      return order.items.reduce((sum, item) => sum + Number(item.quantity || 0), 0)
    }
    if (Array.isArray(order?.package_combination) && order.package_combination.length > 0) {
      return order.package_combination.reduce((sum, item) => sum + Number(item.quantity || 0), 0)
    }
    return 0
  }

  /** 用于分组的日期键（优先交付时间，便于按交付时间排序展示） */
  const resolveOrderDateKey = (order) => {
    const raw = order.delivery_date || order.created_at || order.createdAt || order.wedding_date
    const date = raw ? new Date(raw) : null
    if (!date || Number.isNaN(date.getTime())) return '未知日期'
    return date.toISOString().slice(0, 10)
  }

  /** 交付时间用于排序：返回时间戳，无交付时间返回 Infinity 排到最后 */
  const getDeliveryTimeForSort = (order) => {
    const raw = order?.delivery_date
    if (!raw) return Infinity
    const date = new Date(raw)
    return Number.isNaN(date.getTime()) ? Infinity : date.getTime()
  }

  /** 订单列表展示用的交付时间文案 */
  const resolveOrderDeliveryLabel = (order) => {
    const raw = order?.delivery_date
    if (!raw) return '未设置'
    return formatDateShort(raw)
  }

  const resolveDateLabel = (dateKey) => {
    const now = new Date()
    const todayKey = new Date(now.getFullYear(), now.getMonth(), now.getDate()).toISOString().slice(0, 10)
    const yesterday = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1)
    const yesterdayKey = yesterday.toISOString().slice(0, 10)
    if (dateKey === todayKey) return '今天'
    if (dateKey === yesterdayKey) return '昨天'
    return dateKey
  }

  const renderOrderThumbs = (items) => {
    if (!items || items.length === 0) return <span className="muted">暂无商品</span>
    const maxVisible = 12
    const visible = items.slice(0, maxVisible)
    const remain = items.length - visible.length
    return (
      <div className="order-thumbs">
        {visible.map((item) => {
          const imageSrc = resolveImageUrl(item.image)
          return (
            <span className="order-thumb" key={item.id || item.name}>
              {imageSrc ? (
                <SmartImage src={item.image} alt={item.name} />
              ) : (
                <span className="order-thumb-placeholder">无图</span>
              )}
            </span>
          )
        })}
        {remain > 0 && <span className="order-thumb-more">+{remain}</span>}
      </div>
    )
  }

  const renderTable = () => {
    if (loading) return <div className="empty-state">订单加载中...</div>
    const filtered = orders.filter((order) => {
      const number = order.order_number || ''
      return !/(测试|test)/i.test(number)
    })
    if (filtered.length === 0) return <div className="empty-state">暂无订单记录</div>
    // 按交付时间从早到晚排序（早的在上，无交付时间的排最后）
    const sortedOrders = [...filtered].sort((a, b) => getDeliveryTimeForSort(a) - getDeliveryTimeForSort(b))
    const grouped = sortedOrders.reduce((acc, order) => {
      const key = resolveOrderDateKey(order)
      if (!acc[key]) acc[key] = []
      acc[key].push(order)
      return acc
    }, {})

    // 分组标题按日期从早到晚（从上到下），未知日期放最后
    const groupKeys = Object.keys(grouped).sort((a, b) => {
      if (a === '未知日期') return 1
      if (b === '未知日期') return -1
      return a > b ? 1 : a < b ? -1 : 0
    })

    return (
      <div className="order-list">
        {groupKeys.map((key) => {
          const label = resolveDateLabel(key)
          return (
            <div className="order-section" key={key}>
              {label !== '今天' && <div className="order-section-title">{label}</div>}
              <div className="order-section-list">
                {grouped[key].map((order) => {
                  const items = resolveOrderItems(order)
                  const customerName =
                    order.customer_info?.nickname ||
                    order.customer?.nickname ||
                    order.customer?.name ||
                    '未绑定客户'
                  const handleDelete = async (event) => {
                    event.preventDefault()
                    event.stopPropagation()
                    const ok = window.confirm(`确定删除订单 ${order.order_number || order.id}？`)
                    if (!ok) return
                    try {
                      await deleteOrder(order.id)
                      setOrders((prev) => prev.filter((item) => item.id !== order.id))
                      Toast.show({ content: '订单已删除' })
                    } catch (error) {
                      Toast.show({ content: '删除订单失败' })
                    }
                  }
                  return (
                    <button
                      type="button"
                      className="order-row-card"
                      key={order.id || order.order_number}
                      onClick={() => navigate(`/orders/${order.id}`)}
                    >
                      <div className="order-row-header">
                        <div className="order-row-stats">
                          <span>数量：{resolveOrderQuantity(order)}</span>
                          <span>金额：{formatCurrency(resolveOrderTotal(order))}</span>
                          <span>交付：{resolveOrderDeliveryLabel(order)}</span>
                        </div>
                        <Button
                          type="button"
                          size="mini"
                          color="danger"
                          className="order-delete-btn"
                          onClick={handleDelete}
                        >
                          删除
                        </Button>
                      </div>
                      <div className="order-row-title">
                        {customerName} {order.order_number ? `(${order.order_number})` : ''}
                      </div>
                      <div className="order-row-thumbs">
                        {renderOrderThumbs(items)}
                      </div>
                    </button>
                  )
                })}
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  return (
    <div className="page">
      <Card className="card">
        <SearchBar
          placeholder="订单号 / 客户姓名·手机号 / 产品名·货号"
          value={keyword}
          onChange={setKeyword}
          onClear={() => setKeyword('')}
        />
      </Card>

      <Card className="card order-filters">
        <div className="card-title">交付时间</div>
        <div className="filter-row filter-delivery">
          {DELIVERY_OPTIONS.map((opt) => (
            <button
              key={opt.key || 'all'}
              type="button"
              className={'filter-chip' + (delivery === opt.key ? ' active' : '')}
              onClick={() => setDelivery(opt.key)}
            >
              {opt.label}
            </button>
          ))}
        </div>
        {delivery === 'range' && (
          <div className="filter-row filter-date-range">
            <input
              type="date"
              value={deliveryStart}
              onChange={(e) => setDeliveryStart(e.target.value)}
              className="filter-date"
            />
            <span className="filter-date-sep">至</span>
            <input
              type="date"
              value={deliveryEnd}
              onChange={(e) => setDeliveryEnd(e.target.value)}
              className="filter-date"
            />
          </div>
        )}
        <div className="filter-row filter-selects">
          <div className="filter-group">
            <label className="filter-label">签单员</label>
            <select
              value={createdBy}
              onChange={(e) => setCreatedBy(e.target.value)}
              className="filter-select"
            >
              <option value="">全部</option>
              {salespersons.map((u) => (
                <option key={u.id} value={u.id}>{u.username || `用户${u.id}`}</option>
              ))}
            </select>
          </div>
          <div className="filter-group">
            <label className="filter-label">订单状态</label>
            <select
              value={orderStatus}
              onChange={(e) => setOrderStatus(e.target.value)}
              className="filter-select"
            >
              <option value="">全部</option>
              {Object.entries(statusMap).map(([k, v]) => (
                <option key={k} value={k}>{v}</option>
              ))}
            </select>
          </div>
        </div>
      </Card>

      <Card className="card">
        <div className="card-title">订单列表</div>
        {renderTable()}
      </Card>
    </div>
  )
}

