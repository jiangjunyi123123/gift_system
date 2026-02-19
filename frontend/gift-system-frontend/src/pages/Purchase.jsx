import React, { useEffect, useState, useMemo } from 'react'
import { Button, Card, Toast, Dialog, Popup, Input } from 'antd-mobile'
import { fetchPurchaseOrders, updatePurchaseStatus, deletePurchaseOrder, fetchWeeklySummary, exportWeeklyExcel } from '../api/inventory.js'
import { fetchProducts, updateProduct } from '../api/products.js'
import { formatCurrency, formatDateTime, normalizeList } from '../utils/format.js'
import { EXPRESS_OPTIONS } from '../utils/express.js'
import SmartImage from '../components/SmartImage.jsx'

const STATUS_MAP = {
  pending: '待采购',
  ordered: '已下单',
  received: '已到货',
  cancelled: '已取消'
}

const STATUS_COLORS = {
  pending: '#ff8c00',
  ordered: '#1677ff',
  received: '#4caf50',
  cancelled: '#999'
}

const WEEK_OPTIONS = [
  { value: 1, label: '1 周' },
  { value: 2, label: '2 周' },
  { value: 3, label: '3 周' },
  { value: 4, label: '1 个月' },
  { value: 8, label: '2 个月' },
  { value: 12, label: '3 个月' },
  { value: 26, label: '半年' },
]

export default function Purchase() {
  // === 采购单列表 ===
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeOrder, setActiveOrder] = useState(null)
  const [statusFilter, setStatusFilter] = useState('')

  // === 采购总览 ===
  const [viewMode, setViewMode] = useState('overview') // 'overview' | 'list' | 'price'
  const [weeks, setWeeks] = useState(1)
  const [summary, setSummary] = useState(null)
  const [summaryLoading, setSummaryLoading] = useState(false)

  // === 价格管理 ===
  const [priceProducts, setPriceProducts] = useState([])
  const [priceLoading, setPriceLoading] = useState(false)
  const [priceSearch, setPriceSearch] = useState('')
  const [pricePage, setPricePage] = useState(1)
  const [pricePagination, setPricePagination] = useState(null)
  const [editingPrices, setEditingPrices] = useState({}) // productId -> newPrice
  const [savingPrices, setSavingPrices] = useState({}) // productId -> boolean

  const loadOrders = async () => {
    setLoading(true)
    try {
      const data = await fetchPurchaseOrders(statusFilter ? { status: statusFilter } : {})
      setOrders(normalizeList(data))
    } catch {
      Toast.show({ content: '加载采购单失败' })
    } finally {
      setLoading(false)
    }
  }

  const loadSummary = async () => {
    setSummaryLoading(true)
    try {
      const data = await fetchWeeklySummary(weeks)
      setSummary(data)
    } catch {
      Toast.show({ content: '加载采购总览失败' })
    } finally {
      setSummaryLoading(false)
    }
  }

  useEffect(() => {
    if (viewMode === 'list') loadOrders()
  }, [statusFilter, viewMode])

  useEffect(() => {
    if (viewMode === 'overview') loadSummary()
  }, [weeks, viewMode])

  // 加载价格管理的产品列表
  const loadPriceProducts = async () => {
    setPriceLoading(true)
    try {
      const data = await fetchProducts({
        page: pricePage,
        page_size: 20,
        search: priceSearch,
        is_active: 'true'
      })
      setPriceProducts(data.products || [])
      setPricePagination(data.pagination || null)
    } catch {
      Toast.show({ content: '加载产品列表失败' })
    } finally {
      setPriceLoading(false)
    }
  }

  useEffect(() => {
    if (viewMode === 'price') loadPriceProducts()
  }, [viewMode, pricePage])

  // 搜索防抖
  useEffect(() => {
    if (viewMode !== 'price') return
    const timer = setTimeout(() => {
      setPricePage(1)
      loadPriceProducts()
    }, 300)
    return () => clearTimeout(timer)
  }, [priceSearch])

  // 保存单个产品价格
  const handleSavePrice = async (product) => {
    const newPrice = editingPrices[product.id]
    if (newPrice === undefined || newPrice === '' || parseFloat(newPrice) === parseFloat(product.price)) {
      return
    }
    setSavingPrices((prev) => ({ ...prev, [product.id]: true }))
    try {
      await updateProduct(product.id, { price: parseFloat(newPrice) })
      // 更新本地列表
      setPriceProducts((prev) =>
        prev.map((p) => (p.id === product.id ? { ...p, price: parseFloat(newPrice) } : p))
      )
      setEditingPrices((prev) => {
        const next = { ...prev }
        delete next[product.id]
        return next
      })
      Toast.show({ content: `${product.name} 价格已更新` })
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '更新价格失败' })
    } finally {
      setSavingPrices((prev) => ({ ...prev, [product.id]: false }))
    }
  }

  const handleStatusChange = async (po, newStatus, extra = {}) => {
    try {
      let payload = {}
      if (newStatus === 'ordered' && Array.isArray(extra.items)) payload = { items: extra.items }
      if (newStatus === 'received' && Array.isArray(extra.items)) payload = { items: extra.items }
      const updated = await updatePurchaseStatus(po.id, newStatus, payload)
      setOrders((prev) => prev.map((o) => (o.id === po.id ? updated : o)))
      if (activeOrder?.id === po.id) setActiveOrder(updated)
      setReceivePopupVisible(false)
      const msg = updated.status === 'received' ? '已全部到货' : '已登记实收，部分不足需补采'
      Toast.show({ content: updated.status === 'received' ? `已更新为「${STATUS_MAP.received}」` : msg })
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '更新失败' })
    }
  }

  const handleDelete = async (po) => {
    const confirmed = await Dialog.confirm({
      content: `确定删除采购单「${po.purchase_number}」？删除后不可恢复。`,
      confirmText: '删除',
      cancelText: '取消',
    })
    if (!confirmed) return
    try {
      await deletePurchaseOrder(po.id)
      setOrders((prev) => prev.filter((o) => o.id !== po.id))
      if (activeOrder?.id === po.id) setActiveOrder(null)
      Toast.show({ content: '采购单已删除' })
    } catch {
      Toast.show({ content: '删除失败' })
    }
  }

  // 每种缺料对应一个物流单号：itemId -> { tracking_number, express_company }
  const [itemTrackings, setItemTrackings] = useState({})
  // 确认到货弹窗：每项实收数量 itemId -> number
  const [receivePopupVisible, setReceivePopupVisible] = useState(false)
  const [receiveQtyInputs, setReceiveQtyInputs] = useState({})

  useEffect(() => {
    if (activeOrder?.items) {
      const next = {}
      activeOrder.items.forEach((it) => {
        next[it.id] = {
          tracking_number: it.tracking_number || '',
          express_company: it.express_company || ''
        }
      })
      setItemTrackings(next)
    }
  }, [activeOrder?.id])

  const hasShortageItems = (po) => (po?.items || []).some((it) => (it.received_qty || 0) < it.required_qty)
  const shortageItemsCount = useMemo(() => {
    return orders.reduce((sum, po) => sum + (po?.items || []).filter((it) => (it.received_qty || 0) < it.required_qty).length, 0)
  }, [orders])
  const openReceivePopup = () => {
    const next = {}
    ;(activeOrder?.items || []).forEach((it) => {
      next[it.id] = it.received_qty != null ? it.received_qty : it.required_qty
    })
    setReceiveQtyInputs(next)
    setReceivePopupVisible(true)
  }

  const [exporting, setExporting] = useState(false)
  const handleExportExcel = async () => {
    setExporting(true)
    try {
      const blob = await exportWeeklyExcel(weeks)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      const weekLabel = weeks <= 3 ? `${weeks}周` : weeks === 4 ? '1个月' : weeks === 8 ? '2个月' : weeks === 12 ? '3个月' : weeks === 26 ? '半年' : `${weeks}周`
      a.download = `采购汇总_${weekLabel}_${new Date().toISOString().slice(0, 10)}.xlsx`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
      Toast.show({ content: 'Excel 已下载' })
    } catch {
      Toast.show({ content: '导出失败' })
    } finally {
      setExporting(false)
    }
  }

  // 客户表格总缺料数
  const customerTotalShortage = useMemo(() => {
    if (!summary?.customer_table) return 0
    return summary.customer_table.reduce((sum, c) =>
      sum + c.items.reduce((s, i) => s + i.shortage_qty, 0), 0)
  }, [summary])

  // 物料表格总缺料数（共同缺）
  const materialTotalShortage = useMemo(() => {
    if (!summary?.material_table) return 0
    return summary.material_table.reduce((sum, m) => sum + m.total_shortage, 0)
  }, [summary])

  // 全部缺料总数
  const materialTotalShortageAll = useMemo(() => {
    if (!summary?.material_table_all) return 0
    return summary.material_table_all.reduce((sum, m) => sum + m.total_shortage, 0)
  }, [summary])

  return (
    <div className="page purchase-page">
      {/* 顶部 tab 切换 */}
      <Card className="card">
        <div className="card-title">🛒 采购管理</div>
        <div className="purchase-view-tabs">
          <button
            className={`purchase-view-tab ${viewMode === 'overview' ? 'active' : ''}`}
            onClick={() => { setViewMode('overview'); setActiveOrder(null) }}
          >
            采购总览
          </button>
          <button
            className={`purchase-view-tab ${viewMode === 'list' ? 'active' : ''}`}
            onClick={() => { setViewMode('list'); setActiveOrder(null) }}
          >
            采购单列表
          </button>
          <button
            className={`purchase-view-tab ${viewMode === 'price' ? 'active' : ''}`}
            onClick={() => { setViewMode('price'); setActiveOrder(null) }}
          >
            价格管理
          </button>
        </div>
      </Card>

      {/* ============ 采购总览视图 ============ */}
      {viewMode === 'overview' && (
        <>
          {/* 周数筛选器 */}
          <Card className="card">
            <div className="week-selector">
              <span className="week-selector-label">选择时间范围：</span>
              <div className="week-selector-btns">
                {WEEK_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    className={`week-btn ${weeks === opt.value ? 'active' : ''}`}
                    onClick={() => setWeeks(opt.value)}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
              <Button
                size="small"
                color="primary"
                loading={exporting}
                onClick={handleExportExcel}
                className="export-excel-btn"
              >
                导出 Excel
              </Button>
            </div>
            {summary && (
              <div className="week-range-info">
                交付时间：{summary.start_date} ~ {summary.end_date}
              </div>
            )}
          </Card>

          {summaryLoading && <div className="empty-state">加载中...</div>}

          {!summaryLoading && summary && summary.customer_table.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <div className="empty-text">该时间范围内无缺料锁定</div>
            </div>
          )}

          {!summaryLoading && summary && summary.customer_table.length > 0 && (
            <>
              {/* 表格1：客户维度 */}
              <Card className="card">
                <div className="card-title">
                  📋 客户缺料明细
                  <span className="table-summary-badge">{summary.customer_table.length} 个客户 · 缺 {customerTotalShortage} 件</span>
                </div>
                <div className="purchase-table-wrap">
                  <table className="purchase-table">
                    <thead>
                      <tr>
                        <th className="col-customer">客户</th>
                        <th className="col-delivery">交付时间</th>
                        <th className="col-shortage">缺料明细</th>
                        <th className="col-notes">订单备注</th>
                      </tr>
                    </thead>
                    <tbody>
                      {summary.customer_table.map((row) => (
                        <tr key={row.order_id}>
                          <td className="col-customer">
                            <div className="cell-customer-name">{row.customer_name}</div>
                            <div className="cell-order-number">{row.order_number}</div>
                          </td>
                          <td className="col-delivery">
                            <div className="cell-delivery-date">{row.delivery_date || '-'}</div>
                          </td>
                          <td className="col-shortage">
                            <div className="cell-shortage-list">
                              {row.items.map((item, idx) => (
                                <div className="cell-shortage-item" key={idx}>
                                  <span className="shortage-item-name">{item.product_name}</span>
                                  {item.specification && <span className="shortage-item-spec shortage-spec-red">{item.specification}</span>}
                                  <span className="shortage-item-qty">缺 <strong>{item.shortage_qty}</strong></span>
                                </div>
                              ))}
                            </div>
                          </td>
                          <td className="col-notes">
                            <div className="cell-notes">{row.order_notes || '-'}</div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>

              {/* 表格2：两客户及以上共同缺 */}
              <Card className="card">
                <div className="card-title">
                  📦 物料采购汇总（两客户及以上共同缺货）
                  <span className="table-summary-badge">
                    {summary.material_table.length} 种物料 · 共 {materialTotalShortage} 件
                  </span>
                </div>
                {summary.material_table.length === 0 && (
                  <div className="table-empty-hint">本期暂无两客户及以上共同缺的物料，下方为全部缺料汇总</div>
                )}
                <div className="purchase-table-wrap">
                  <table className="purchase-table material-table">
                    <thead>
                      <tr>
                        <th className="col-idx">#</th>
                        <th className="col-material">物料名称</th>
                        <th className="col-total-qty">总缺货</th>
                        <th className="col-customers">涉及客户</th>
                      </tr>
                    </thead>
                    <tbody>
                      {summary.material_table.map((row, idx) => (
                        <tr key={row.product_id}>
                          <td className="col-idx">{idx + 1}</td>
                          <td className="col-material">
                            <div className="cell-material-name">{row.product_name}</div>
                            <div className="cell-material-code">
                              {row.product_code}
                              {row.specification ? <> · <span className="shortage-spec-red">{row.specification}</span></> : ''}
                            </div>
                          </td>
                          <td className="col-total-qty">
                            <strong className="shortage-text">{row.total_shortage}</strong>
                          </td>
                          <td className="col-customers">
                            <div className="cell-customer-tags">
                              {row.customers.map((c, ci) => (
                                <span className="customer-shortage-tag" key={ci}>
                                  {c.name} <strong>{c.shortage_qty}</strong>
                                </span>
                              ))}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>

              {/* 表格3：全部缺料汇总 */}
              {summary.material_table_all?.length > 0 && (
                <Card className="card">
                  <div className="card-title">
                    📋 全部缺料汇总
                    <span className="table-summary-badge">
                      {summary.material_table_all.length} 种物料 · 共 {materialTotalShortageAll} 件
                    </span>
                  </div>
                  <div className="purchase-table-wrap">
                    <table className="purchase-table material-table">
                      <thead>
                        <tr>
                          <th className="col-idx">#</th>
                          <th className="col-material">物料名称</th>
                          <th className="col-customer-count">客户数</th>
                          <th className="col-total-qty">总缺货</th>
                          <th className="col-customers">涉及客户</th>
                        </tr>
                      </thead>
                      <tbody>
                        {summary.material_table_all.map((row, idx) => (
                          <tr key={row.product_id}>
                            <td className="col-idx">{idx + 1}</td>
                            <td className="col-material">
                              <div className="cell-material-name">{row.product_name}</div>
                              <div className="cell-material-code">
                              {row.product_code}
                              {row.specification ? <> · <span className="shortage-spec-red">{row.specification}</span></> : ''}
                            </div>
                            </td>
                            <td className="col-customer-count">{row.customer_count || 1}</td>
                            <td className="col-total-qty">
                              <strong className="shortage-text">{row.total_shortage}</strong>
                            </td>
                            <td className="col-customers">
                              <div className="cell-customer-tags">
                                {row.customers.map((c, ci) => (
                                  <span className="customer-shortage-tag" key={ci}>
                                    {c.name} <strong>{c.shortage_qty}</strong>
                                  </span>
                                ))}
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>
              )}
            </>
          )}
        </>
      )}

      {/* ============ 采购单列表视图 ============ */}
      {viewMode === 'list' && !activeOrder && (
        <>
          {shortageItemsCount > 0 && (
            <Card className="card purchase-shortage-banner">
              <span className="purchase-shortage-banner-icon">⚠️</span>
              <span className="purchase-shortage-banner-text">
                有 <strong>{shortageItemsCount}</strong> 项到货不足，需补采。请进入对应采购单查看并安排补货。
              </span>
            </Card>
          )}
          <Card className="card">
            <div className="purchase-filter-row">
              {['', 'pending', 'ordered', 'received', 'cancelled'].map((s) => (
                <button
                  key={s}
                  className={`purchase-filter-btn ${statusFilter === s ? 'active' : ''}`}
                  onClick={() => setStatusFilter(s)}
                >
                  {s ? STATUS_MAP[s] : '全部'}
                </button>
              ))}
            </div>
          </Card>

          {loading && <div className="empty-state">加载中...</div>}

          {!loading && orders.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">🛒</div>
              <div className="empty-text">暂无采购单</div>
            </div>
          )}

          {!loading && orders.length > 0 && (
            <div className="purchase-list">
              {orders.map((po) => (
                <div className="purchase-card" key={po.id} onClick={() => setActiveOrder(po)}>
                  <div className="purchase-card-header">
                    <div className="purchase-card-number">{po.purchase_number}</div>
                    <span className="purchase-status-tag" style={{ background: STATUS_COLORS[po.status] || '#999' }}>
                      {po.status_display || STATUS_MAP[po.status]}
                    </span>
                    {hasShortageItems(po) && (
                      <span className="purchase-status-tag purchase-tag-shortage">需补采</span>
                    )}
                  </div>
                  {po.order_number_ref && (
                    <div className="purchase-card-ref">
                      关联订单：{po.order_number_ref}
                      {po.order_customer_name && <span className="purchase-customer-tag">{po.order_customer_name}</span>}
                    </div>
                  )}
                  {po.order_note && (
                    <div className="purchase-card-note">📝 订单备注：{po.order_note}</div>
                  )}
                  {(po.items || []).some((it) => it.tracking_number) && (
                    <div className="purchase-card-note">
                      📦 已填单号：{(po.items || []).filter((it) => it.tracking_number).length}/{(po.items || []).length} 项
                    </div>
                  )}
                  <div className="purchase-card-meta">
                    <span>{po.items?.length || 0} 项物料</span>
                    <span>{formatDateTime(po.created_at)}</span>
                    <span>{po.created_by_name}</span>
                  </div>
                  <div className="purchase-card-actions" onClick={(e) => e.stopPropagation()}>
                    <button className="purchase-delete-btn" onClick={() => handleDelete(po)}>删除</button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {/* ============ 采购单详情视图 ============ */}
      {viewMode === 'list' && activeOrder && (
        <>
          <Card className="card">
            <div className="purchase-detail-header">
              <div>
                <div className="card-title">{activeOrder.purchase_number}</div>
                <span className="purchase-status-tag" style={{ background: STATUS_COLORS[activeOrder.status] || '#999' }}>
                  {activeOrder.status_display || STATUS_MAP[activeOrder.status]}
                </span>
                {hasShortageItems(activeOrder) && (
                  <span className="purchase-status-tag purchase-tag-shortage">需补采</span>
                )}
              </div>
              <Button size="small" fill="outline" onClick={() => setActiveOrder(null)}>返回</Button>
            </div>
            {activeOrder.order_number_ref && (
              <div className="purchase-card-ref">
                关联订单：{activeOrder.order_number_ref}
                {activeOrder.order_customer_name && <span className="purchase-customer-tag">{activeOrder.order_customer_name}</span>}
              </div>
            )}
            {activeOrder.order_note && (
              <div className="purchase-detail-order-note">
                <div className="purchase-note-label">📝 订单备注（供采购参考）</div>
                <div className="purchase-note-content">{activeOrder.order_note}</div>
              </div>
            )}
            {activeOrder.note && (
              <div className="purchase-card-note" style={{ marginTop: 8 }}>💬 采购备注：{activeOrder.note}</div>
            )}
          </Card>

          <Card className="card">
            <div className="card-title">采购物料明细</div>
            <p className="purchase-tracking-tip" style={{ marginBottom: 12 }}>
              每种缺料可对应一个物流单号。采购可在此填写，或留空由供应商在「物流管理」中按项填写。
            </p>
            <div className="purchase-items">
              {(activeOrder.items || []).map((item, idx) => (
                <div className="purchase-item-wrap" key={item.id || idx}>
                  <div className="purchase-item">
                    <div className="purchase-item-thumb">
                      {item.product_image ? (
                        <SmartImage src={item.product_image} alt={item.product_name} />
                      ) : (
                        <span className="order-thumb-placeholder">📷</span>
                      )}
                    </div>
                    <div className="purchase-item-body">
                      <div className="purchase-item-name">{item.product_name}</div>
                      <div className="purchase-item-spec">
                        {item.specification ? (
                          <span className="purchase-spec-red">{item.specification}</span>
                        ) : (
                          '标准'
                        )}
                        {' · '}{item.product_code}
                      </div>
                      {item.note && (
                        <div className="purchase-item-note">{item.note}</div>
                      )}
                    </div>
                    <div className="purchase-item-qty">
                      <div className="purchase-qty-need">需采 <strong>{item.required_qty}</strong></div>
                      <div className="purchase-qty-received">已到 <strong>{item.received_qty || 0}</strong></div>
                      {(item.received_qty || 0) < item.required_qty && (
                        <div className="purchase-qty-shortage">缺 <strong>{item.required_qty - (item.received_qty || 0)}</strong> 需补采</div>
                      )}
                    </div>
                  </div>
                  {activeOrder.status === 'pending' && (
                    <div className="purchase-item-tracking">
                      <div className="purchase-tracking-row">
                        <Input
                          placeholder="物流单号（可选）"
                          value={itemTrackings[item.id]?.tracking_number ?? ''}
                          onChange={(v) => setItemTrackings((prev) => ({
                            ...prev,
                            [item.id]: { ...(prev[item.id] || {}), tracking_number: v }
                          }))}
                          clearable
                        />
                      </div>
                      <div className="purchase-tracking-row">
                        <select
                          className="purchase-express-select"
                          value={itemTrackings[item.id]?.express_company ?? ''}
                          onChange={(e) => setItemTrackings((prev) => ({
                            ...prev,
                            [item.id]: { ...(prev[item.id] || {}), express_company: e.target.value }
                          }))}
                        >
                          {EXPRESS_OPTIONS.map((opt) => (
                            <option key={opt.code || '_'} value={opt.code}>{opt.name}</option>
                          ))}
                        </select>
                      </div>
                    </div>
                  )}
                  {activeOrder.status !== 'pending' && (item.tracking_number || item.express_company) && (
                    <div className="purchase-item-tracking-display">
                      📦 {item.tracking_number || '—'} {item.express_company && ` · ${item.express_company}`}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </Card>

          <div className="purchase-actions">
            {activeOrder.status === 'pending' && (
              <Button
                block
                color="primary"
                size="large"
                onClick={() => handleStatusChange(activeOrder, 'ordered', {
                  items: (activeOrder.items || []).map((it) => ({
                    id: it.id,
                    tracking_number: itemTrackings[it.id]?.tracking_number ?? '',
                    express_company: itemTrackings[it.id]?.express_company ?? ''
                  }))
                })}
              >
                ✓ 标记已下单
              </Button>
            )}
            {activeOrder.status === 'ordered' && (
              <Button block color="success" size="large" onClick={openReceivePopup}>
                ✓ 确认到货（填写实收数量）
              </Button>
            )}
            {(activeOrder.status === 'pending' || activeOrder.status === 'ordered') && (
              <Button block fill="outline" size="large" onClick={() => handleStatusChange(activeOrder, 'cancelled')}>
                取消采购
              </Button>
            )}
            <Button block color="danger" fill="outline" size="large" onClick={() => handleDelete(activeOrder)}>
              删除采购单
            </Button>
          </div>
        </>
      )}

      {/* ============ 价格管理视图 ============ */}
      {viewMode === 'price' && (
        <>
          <Card className="card">
            <div className="price-search-row">
              <Input
                placeholder="搜索产品名称或货号..."
                value={priceSearch}
                onChange={setPriceSearch}
                clearable
              />
            </div>
          </Card>

          {priceLoading && <div className="empty-state">加载中...</div>}

          {!priceLoading && priceProducts.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">📦</div>
              <div className="empty-text">暂无产品</div>
            </div>
          )}

          {!priceLoading && priceProducts.length > 0 && (
            <Card className="card">
              <div className="price-table-wrap">
                <table className="price-table">
                  <thead>
                    <tr>
                      <th className="col-product">产品信息</th>
                      <th className="col-current-price">当前售价</th>
                      <th className="col-new-price">新价格</th>
                      <th className="col-action">操作</th>
                    </tr>
                  </thead>
                  <tbody>
                    {priceProducts.map((product) => {
                      const isEditing = editingPrices[product.id] !== undefined
                      const isSaving = savingPrices[product.id]
                      const hasChange = isEditing && parseFloat(editingPrices[product.id]) !== parseFloat(product.price)
                      return (
                        <tr key={product.id}>
                          <td className="col-product">
                            <div className="price-product-info">
                              <div className="price-product-thumb">
                                {product.image ? (
                                  <SmartImage src={product.image} alt={product.name} />
                                ) : (
                                  <span className="price-thumb-placeholder">📷</span>
                                )}
                              </div>
                              <div className="price-product-detail">
                                <div className="price-product-name">{product.name}</div>
                                <div className="price-product-meta">
                                  {product.product_code}
                                  {product.specification && <span className="price-spec"> · {product.specification}</span>}
                                </div>
                              </div>
                            </div>
                          </td>
                          <td className="col-current-price">
                            <span className="price-current">¥{formatCurrency(product.price)}</span>
                          </td>
                          <td className="col-new-price">
                            <Input
                              type="number"
                              placeholder="输入新价格"
                              value={editingPrices[product.id] ?? ''}
                              onChange={(v) => setEditingPrices((prev) => ({ ...prev, [product.id]: v }))}
                              style={{ width: 100 }}
                            />
                          </td>
                          <td className="col-action">
                            <Button
                              size="small"
                              color="primary"
                              disabled={!hasChange || isSaving}
                              loading={isSaving}
                              onClick={() => handleSavePrice(product)}
                            >
                              保存
                            </Button>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* 分页 */}
              {pricePagination && pricePagination.total_pages > 1 && (
                <div className="price-pagination">
                  <Button
                    size="small"
                    fill="outline"
                    disabled={!pricePagination.has_previous}
                    onClick={() => setPricePage((p) => Math.max(1, p - 1))}
                  >
                    上一页
                  </Button>
                  <span className="price-page-info">
                    {pricePagination.current_page} / {pricePagination.total_pages}
                  </span>
                  <Button
                    size="small"
                    fill="outline"
                    disabled={!pricePagination.has_next}
                    onClick={() => setPricePage((p) => p + 1)}
                  >
                    下一页
                  </Button>
                </div>
              )}
            </Card>
          )}
        </>
      )}

      {/* 确认到货：填写每项实收数量，不足项会保留「已下单」提醒采购补采 */}
      <Popup
        visible={receivePopupVisible}
        onMaskClick={() => setReceivePopupVisible(false)}
        bodyStyle={{ borderTopLeftRadius: 12, borderTopRightRadius: 12, maxHeight: '80vh' }}
      >
        <div className="purchase-receive-popup">
          <div className="purchase-receive-popup-header">
            <span>确认到货 · 填写实收数量</span>
            <Button size="mini" fill="none" onClick={() => setReceivePopupVisible(false)}>关闭</Button>
          </div>
          <p className="purchase-receive-popup-tip">实收少于需采的项将标记为需补采，采购单保持「已下单」直至补齐。</p>
          <div className="purchase-receive-list">
            {(activeOrder?.items || []).map((item) => {
              const need = item.required_qty
              const val = receiveQtyInputs[item.id]
              const num = val !== undefined && val !== '' ? Math.max(0, parseInt(String(val), 10) || 0) : need
              const isShort = num < need
              return (
                <div key={item.id} className={`purchase-receive-item ${isShort ? 'shortage' : ''}`}>
                  <div className="purchase-receive-item-name">
                    {item.product_name} {item.specification ? ` · ${item.specification}` : ''}
                  </div>
                  <div className="purchase-receive-item-qty">
                    <span className="qty-label">需采 {need}</span>
                    <Input
                      type="number"
                      min={0}
                      placeholder={`实收（默认${need}）`}
                      value={receiveQtyInputs[item.id] ?? ''}
                      onChange={(v) => setReceiveQtyInputs((prev) => ({ ...prev, [item.id]: v === '' ? '' : Number(v) }))}
                    />
                    {isShort && <span className="shortage-hint">缺 {need - num} 需补采</span>}
                  </div>
                </div>
              )
            })}
          </div>
          <div className="purchase-receive-actions">
            <Button block color="primary" size="large" onClick={() => {
              const items = (activeOrder?.items || []).map((it) => ({
                id: it.id,
                received_qty: receiveQtyInputs[it.id] !== undefined && receiveQtyInputs[it.id] !== ''
                  ? Math.max(0, parseInt(String(receiveQtyInputs[it.id]), 10) || 0)
                  : it.required_qty
              }))
              handleStatusChange(activeOrder, 'received', { items })
            }}>
              提交实收并更新
            </Button>
          </div>
        </div>
      </Popup>

    </div>
  )
}
