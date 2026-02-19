import React, { useEffect, useState, useCallback } from 'react'
import { Button, Card, Input, Popup, Toast } from 'antd-mobile'
import { useNavigate, useParams } from 'react-router-dom'
import { fetchOrderDetail, updateOrder } from '../api/orders.js'
import { formatCurrency, formatDateTime, formatDateShort } from '../utils/format.js'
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

export default function OrderDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [order, setOrder] = useState(null)
  const [loading, setLoading] = useState(true)
  const refreshKey = useRefreshSignal()
  const [editingDelivery, setEditingDelivery] = useState(false)
  const [deliveryDateValue, setDeliveryDateValue] = useState('')
  const [savingDelivery, setSavingDelivery] = useState(false)
  /** 订单明细数量本地编辑 { itemId: quantity }，仅对后端返回的 items（有 id）可保存 */
  const [itemQuantities, setItemQuantities] = useState({})
  const [savingQuantities, setSavingQuantities] = useState(false)

  // 图片预览状态
  const [previewVisible, setPreviewVisible] = useState(false)
  const [previewImages, setPreviewImages] = useState([])
  const [previewIndex, setPreviewIndex] = useState(0)
  const [previewScale, setPreviewScale] = useState(1)

  const openImagePreview = useCallback((images, index) => {
    setPreviewImages(images)
    setPreviewIndex(index)
    setPreviewScale(1)
    setPreviewVisible(true)
  }, [])

  const closeImagePreview = useCallback(() => {
    setPreviewVisible(false)
    setPreviewScale(1)
  }, [])

  const previewGoPrev = useCallback(() => {
    setPreviewIndex((prev) => (prev - 1 + previewImages.length) % previewImages.length)
    setPreviewScale(1)
  }, [previewImages.length])

  const previewGoNext = useCallback(() => {
    setPreviewIndex((prev) => (prev + 1) % previewImages.length)
    setPreviewScale(1)
  }, [previewImages.length])

  const handlePreviewWheel = useCallback((e) => {
    e.preventDefault()
    const delta = e.deltaY > 0 ? -0.15 : 0.15
    setPreviewScale((prev) => Math.min(4, Math.max(0.5, prev + delta)))
  }, [])

  const handlePreviewDoubleClick = useCallback(() => {
    setPreviewScale((prev) => (prev > 1 ? 1 : 2))
  }, [])

  useEffect(() => {
    const loadOrder = async () => {
      try {
        setLoading(true)
        const data = await fetchOrderDetail(id)
        setOrder(data)
      } catch (error) {
        Toast.show({ content: '加载订单详情失败' })
        navigate('/orders', { replace: true })
      } finally {
        setLoading(false)
      }
    }

    if (id) {
      loadOrder()
    }
  }, [id, navigate, refreshKey])

  useEffect(() => {
    if (!order) return
    const list = Array.isArray(order.items) && order.items.length > 0
      ? order.items
      : (Array.isArray(order.package_combination) ? order.package_combination : [])
    const next = {}
    list.forEach((item, index) => {
      const id = item.id ?? `${item.product ?? item.product_code ?? 'item'}-${index}`
      next[id] = item.quantity ?? 0
    })
    setItemQuantities(next)
  }, [order])

  if (loading) {
    return <div className="empty-state">订单加载中...</div>
  }

  if (!order) {
    return <div className="empty-state">未找到订单信息</div>
  }

  const items = Array.isArray(order.items) && order.items.length > 0
    ? order.items.map((item, index) => ({
        id: item.id || `${item.product}-${index}`,
        name: item.product_name || item.product_info?.name || item.product?.name || '商品',
        image:
          item.product_image ||
          item.product_info?.image ||
          item.product?.image ||
          '',
        specification: item.specification || '标准',
        quantity: item.quantity || 0,
        price: item.subtotal || item.unit_price * item.quantity
      }))
    : (Array.isArray(order.package_combination) ? order.package_combination.map((item, index) => ({
        id: item.id || `${item.product_code || 'item'}-${index}`,
        name: item.name || item.product_name || '商品',
        image: item.image_url || item.image || '',
        specification: item.specification || '标准',
        quantity: item.quantity || 0,
        price: item.subtotal || item.unit_price || 0
      })) : [])

  // 合同与产品组合图片：单张合同 + 多张 contract_images
  const contractSingle = order.contract_image || order.contract_image_url || ''
  const contractList = Array.isArray(order.contract_images) ? order.contract_images : []
  const contractImageUrls = [
    ...(contractSingle ? [contractSingle] : []),
    ...contractList.filter(Boolean)
  ]
  const hasContractImages = contractImageUrls.length > 0

  const deliveryDateStr = order.delivery_date
    ? (typeof order.delivery_date === 'string' && order.delivery_date.includes('T')
      ? order.delivery_date.slice(0, 10)
      : order.delivery_date)
    : ''

  const startEditDelivery = () => {
    setDeliveryDateValue(deliveryDateStr || '')
    setEditingDelivery(true)
  }
  const cancelEditDelivery = () => {
    setEditingDelivery(false)
  }
  const saveDeliveryDate = async () => {
    const val = deliveryDateValue.trim() || null
    setSavingDelivery(true)
    try {
      const updated = await updateOrder(order.id, { delivery_date: val || null })
      setOrder(updated)
      setEditingDelivery(false)
      Toast.show({ content: '交付时间已更新' })
    } catch (e) {
      Toast.show({ content: '更新失败，请重试' })
    } finally {
      setSavingDelivery(false)
    }
  }

  const hasEditableItems = Array.isArray(order.items) && order.items.length > 0 && order.items.some((it) => typeof it.id === 'number' || (typeof it.id === 'string' && /^\d+$/.test(it)))
  const saveItemQuantities = async () => {
    if (!hasEditableItems) {
      Toast.show({ content: '当前订单明细无法修改数量' })
      return
    }
    const payload = order.items
      .filter((it) => typeof it.id === 'number' || (typeof it.id === 'string' && /^\d+$/.test(it)))
      .map((it) => ({ id: Number(it.id), quantity: Math.max(1, Number(itemQuantities[it.id]) || 1) }))
    if (!payload.length) return
    setSavingQuantities(true)
    try {
      const updated = await updateOrder(order.id, { items_update: payload })
      setOrder(updated)
      Toast.show({ content: '数量已更新' })
    } catch (e) {
      Toast.show({ content: '更新失败，请重试' })
    } finally {
      setSavingQuantities(false)
    }
  }

  return (
    <div className="page">
      <Card className="card">
        <div className="page-header">
          <div>
            <div className="page-title">{order.order_number || `订单 #${order.id}`}</div>
            <div className="muted">{formatDateTime(order.created_at || order.createdAt)}</div>
          </div>
          <span className="order-status">
            {statusMap[order.status] || order.status || '未知状态'}
          </span>
        </div>
        <div className="stat-grid">
          <div>
            <div className="stat-value">{formatCurrency(order.total_amount)}</div>
            <div className="stat-desc">订单金额</div>
          </div>
          <div>
            <div className="stat-value">{items.length}</div>
            <div className="stat-desc">商品数量</div>
          </div>
        </div>
        <div className="order-detail-delivery">
          <div className="order-detail-delivery-label">交付时间</div>
          {editingDelivery ? (
            <div className="order-detail-delivery-edit">
              <Input
                type="date"
                value={deliveryDateValue}
                onChange={setDeliveryDateValue}
                className="order-detail-delivery-input"
              />
              <Button size="mini" color="primary" onClick={saveDeliveryDate} loading={savingDelivery}>保存</Button>
              <Button size="mini" onClick={cancelEditDelivery}>取消</Button>
            </div>
          ) : (
            <div className="order-detail-delivery-row">
              <span className="order-detail-delivery-value">{deliveryDateStr ? formatDateShort(deliveryDateStr) : '未设置'}</span>
              <Button size="mini" fill="outline" onClick={startEditDelivery}>修改</Button>
            </div>
          )}
        </div>
      </Card>

      <Card className="card">
        <div className="card-title">客户信息</div>
        <div className="list-item-title">
          {order.customer_info?.nickname || order.customer?.nickname || order.customer?.name || '未绑定客户'}
        </div>
        <div className="list-item-subtitle">
          {order.customer_info?.phone || order.customer?.phone || '-'}
        </div>
        {(order.customer_info?.address || order.customer?.address) && (
          <div className="list-item-subtitle">{order.customer_info?.address || order.customer?.address}</div>
        )}
        {(order.wedding_location || order.notes) && (
          <div className="list-item-subtitle">{order.wedding_location || order.notes}</div>
        )}
        {Array.isArray(order.customer_visits) && order.customer_visits.length > 0 ? (
          <div className="customer-info-visits">
            {order.customer_visits.map((visit) => (
              <div className="customer-info-visit" key={visit.id}>
                <span className="customer-info-visit-meta">
                  {visit.visit_date && formatDateShort(visit.visit_date)}
                  {visit.visit_type === 'followup' && ' · 回访'}
                  {visit.visit_type === 'visit' && ' · 到店'}
                  {visit.created_by_name && ` · ${visit.created_by_name}`}
                </span>
                <div className="customer-info-visit-note">
                  {visit.note != null && visit.note !== '' ? visit.note : '—'}
                </div>
              </div>
            ))}
          </div>
        ) : (order.customer_info || order.customer) ? (
          <div className="customer-info-no-visits">暂无客户登记内容（可在销售开单页为该客户添加登记）</div>
        ) : null}
      </Card>

      {hasContractImages && (
        <Card className="card">
          <div className="card-title">合同与产品组合图片</div>
          <div className="order-detail-contract-grid">
            {contractImageUrls.map((src, index) => {
              const url = resolveImageUrl(src)
              return (
                <div
                  className="order-detail-contract-item clickable"
                  key={`contract-${index}`}
                  onClick={() => url && openImagePreview(contractImageUrls, index)}
                >
                  {url ? (
                    <SmartImage src={src} alt={`合同/组合图 ${index + 1}`} />
                  ) : (
                    <span className="order-thumb-placeholder">无图</span>
                  )}
                </div>
              )
            })}
          </div>
        </Card>
      )}

      <Card className="card">
        <div className="card-title-row" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
          <div className="card-title">订单明细</div>
          {hasEditableItems && (
            <Button size="mini" color="primary" loading={savingQuantities} onClick={saveItemQuantities}>
              保存数量
            </Button>
          )}
        </div>
        {items.length === 0 && (
          <div className="empty-state">暂无商品明细</div>
        )}
        {items.length > 0 && (
          <div className="order-detail-grid">
            {items.map((item) => {
              const imageSrc = resolveImageUrl(item.image)
              const qty = itemQuantities[item.id] ?? item.quantity ?? 0
              const canEditQty = hasEditableItems && (typeof item.id === 'number' || (typeof item.id === 'string' && /^\d+$/.test(item.id)))
              return (
                <div className="order-detail-card" key={item.id}>
                  <div className="order-detail-thumb">
                    {imageSrc ? (
                      <SmartImage src={item.image} alt={item.name} />
                    ) : (
                      <span className="order-thumb-placeholder">无图</span>
                    )}
                  </div>
                  <div className="order-detail-body">
                    <div className="order-detail-title">{item.name}</div>
                    <div className="order-detail-meta">
                      <span>{item.specification || '标准'}</span>
                      {canEditQty ? (
                        <span className="order-detail-qty-edit">
                          数量：
                          <Input
                            type="number"
                            min={1}
                            className="order-detail-qty-input"
                            value={qty}
                            onChange={(val) => setItemQuantities((prev) => ({ ...prev, [item.id]: Number(val) || 1 }))}
                          />
                        </span>
                      ) : (
                        <span>数量：{item.quantity || 0}</span>
                      )}
                    </div>
                    <div className="order-detail-price">
                      {formatCurrency(item.price || 0)}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </Card>

      {/* 图片预览弹窗 */}
      {previewVisible && (
        <div className="contract-preview-overlay" onClick={closeImagePreview}>
          <div className="contract-preview-content" onClick={(e) => e.stopPropagation()}>
            <button className="contract-preview-close" onClick={closeImagePreview}>×</button>

            {previewImages.length > 1 && (
              <button className="contract-preview-arrow contract-preview-prev" onClick={previewGoPrev}>‹</button>
            )}

            <div className="contract-preview-stage">
              {resolveImageUrl(previewImages[previewIndex]) ? (
                <img
                  src={resolveImageUrl(previewImages[previewIndex])}
                  alt={`预览 ${previewIndex + 1}`}
                  style={{ transform: `scale(${previewScale})` }}
                  onWheel={handlePreviewWheel}
                  onDoubleClick={handlePreviewDoubleClick}
                  draggable={false}
                />
              ) : (
                <span className="order-thumb-placeholder">无法加载图片</span>
              )}
            </div>

            {previewImages.length > 1 && (
              <button className="contract-preview-arrow contract-preview-next" onClick={previewGoNext}>›</button>
            )}

            {previewImages.length > 1 && (
              <div className="contract-preview-counter">
                {previewIndex + 1} / {previewImages.length}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

