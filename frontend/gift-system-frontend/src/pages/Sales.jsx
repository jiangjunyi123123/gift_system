import React, { useEffect, useMemo, useState } from 'react'
import { Button, Card, Input, Popup, SearchBar, Toast } from 'antd-mobile'
import { useNavigate } from 'react-router-dom'
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera'
import {
  DndContext,
  closestCenter,
  PointerSensor,
  useSensor,
  useSensors
} from '@dnd-kit/core'
import { arrayMove, SortableContext, useSortable, verticalListSortingStrategy } from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'
import { getTodayStats, createOrderMultipart } from '../api/sales.js'
import { fetchProducts } from '../api/products.js'
import { normalizeList, formatCurrency } from '../utils/format.js'
import useIsDesktop from '../utils/useIsDesktop.js'
import SmartImage from '../components/SmartImage.jsx'
import { resolveImageUrl } from '../utils/imageUrl.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'

const CUSTOMER_SOURCE_OPTIONS = [
  '不限',
  '婚庆推荐客户',
  '婚博会',
  '小红书',
  '大众点评',
  '客户转介绍',
  '婚礼秀活动'
]

const SHIPPING_OPTIONS = [
  { value: 'pickup', label: '到店自提' },
  { value: 'delivery', label: '货拉拉配送上门' },
  { value: 'custom', label: '其它方式' }
]

function SortableCartCard({
  item,
  index,
  editingQty,
  setEditingQty,
  commitQuantity,
  changeQuantity,
  confirmRemoveItem,
  openImagePreview,
  formatCurrency,
  resolveImageUrl
}) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: index
  })
  const style = {
    transform: CSS.Transform.toString(transform),
    transition
  }
  const imageSrc = resolveImageUrl(item.image_url || item.image)
  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`cart-card ${isDragging ? 'cart-card-dragging' : ''}`}
    >
      <span className="cart-card-num" title="序号">{index + 1}</span>
      <div className="cart-card-drag-handle" {...attributes} {...listeners} title="拖动可调整顺序">
        ⋮⋮
      </div>
      <button
        type="button"
        className="cart-thumb"
        onClick={() => openImagePreview(item.image_url || item.image)}
      >
        {imageSrc ? (
          <SmartImage src={item.image_url || item.image} alt={item.name} />
        ) : (
          <span className="search-item-placeholder">无图</span>
        )}
      </button>
      <div className="cart-card-body">
        <div className="cart-card-title">{item.name}</div>
        <div className="cart-card-meta">{item.specification || '标准规格'}</div>
        <div className="cart-card-footer">
          <div className="cart-qty">
            <Button size="mini" onClick={() => changeQuantity(item.id, -1)}>-</Button>
            <Input
              type="number"
              min={1}
              max={9999}
              value={editingQty[item.id] !== undefined ? editingQty[item.id] : String(item.quantity)}
              onFocus={() => setEditingQty((prev) => ({ ...prev, [item.id]: String(item.quantity) }))}
              onChange={(val) => setEditingQty((prev) => ({ ...prev, [item.id]: val }))}
              onBlur={() => commitQuantity(item.id, editingQty[item.id] !== undefined ? editingQty[item.id] : item.quantity)}
              className="cart-qty-input"
            />
            <Button size="mini" onClick={() => changeQuantity(item.id, 1)}>+</Button>
          </div>
          <div className="cart-price">{formatCurrency(item.price)}</div>
        </div>
        <Button size="mini" color="danger" className="cart-remove-btn" onClick={() => confirmRemoveItem(item)}>移除</Button>
      </div>
    </div>
  )
}

function Sales() {
  const navigate = useNavigate()
  const [productKeyword, setProductKeyword] = useState('')
  const [stats, setStats] = useState(null)
  const [productLoading, setProductLoading] = useState(true)
  const [productResults, setProductResults] = useState([])
  const [selectedItems, setSelectedItems] = useState([])
  /** 交付时间（唯一日期时间，到秒） */
  const [deliveryDateTime, setDeliveryDateTime] = useState('')
  const [weddingLocation, setWeddingLocation] = useState('')
  const [customerName, setCustomerName] = useState('')
  const [customerPhone, setCustomerPhone] = useState('')
  const [customerNote, setCustomerNote] = useState('')
  /** 客户来源：弹窗内卡片选择 */
  const [customerSource, setCustomerSource] = useState('不限')
  /** 当客户来源为「婚庆推荐客户」时，登记是哪个婚庆推荐 */
  const [weddingRecommendBy, setWeddingRecommendBy] = useState('')
  const [sourcePopupOpen, setSourcePopupOpen] = useState(false)
  /** 发货方式 */
  const [shippingMethod, setShippingMethod] = useState('pickup')
  const [shippingMethodCustom, setShippingMethodCustom] = useState('')
  /** 订单备注：以序号方式呈现 */
  const [orderNotes, setOrderNotes] = useState([''])
  /** 已收金额（销售填写） */
  const [paidAmount, setPaidAmount] = useState('')
  const [contractFiles, setContractFiles] = useState([])
  const [contractPreviews, setContractPreviews] = useState([])
  /** 我已核对合同与录入一致（提交前必勾） */
  const [contractConfirmed, setContractConfirmed] = useState(false)
  /** 合同 OCR 识别结果（仅辅助对照，不做自动校验） */
  const [ocrResult, setOcrResult] = useState('')
  const [ocrLoading, setOcrLoading] = useState(false)
  const [ocrPopupOpen, setOcrPopupOpen] = useState(false)
  /** 已移除婚礼日期销售列表，保留 state 避免旧引用报错 */
  const [ordersByWedding, setOrdersByWedding] = useState([])
  const [ordersLoading, setOrdersLoading] = useState(false)
  const [specPopupOpen, setSpecPopupOpen] = useState(false)
  const [specGroup, setSpecGroup] = useState(null)
  const [specLoading, setSpecLoading] = useState(false)
  const [previewImage, setPreviewImage] = useState('')
  const isDesktop = useIsDesktop()
  const refreshKey = useRefreshSignal()
  /** 系统价格 = 选品金额合计 */
  const totalAmount = useMemo(
    () => selectedItems.reduce((sum, item) => sum + Number(item.price || 0) * (item.quantity || 0), 0),
    [selectedItems]
  )

  /** 报价策略：系统价倍数（1.05/1.1/1.15/自定义）+ 定制费 */
  const [strategyMultiplier, setStrategyMultiplier] = useState(1.15) // 1.05 | 1.1 | 1.15 | 'custom'
  const [customMultiplier, setCustomMultiplier] = useState('1.05')
  const [customFee, setCustomFee] = useState('')
  /** 套餐A、套餐B：单价（元）+ 份数，由销售输入；可只填一个套餐 */
  const [packageAUnitPrice, setPackageAUnitPrice] = useState('')
  const [packageAQuantity, setPackageAQuantity] = useState('')
  const [packageBUnitPrice, setPackageBUnitPrice] = useState('')
  const [packageBQuantity, setPackageBQuantity] = useState('')
  const [negotiatePopupOpen, setNegotiatePopupOpen] = useState(false)
  const [negotiateReason, setNegotiateReason] = useState('')

  /** 策略价 = 系统价×所选倍数 + 定制费 */
  const strategyPrice = useMemo(() => {
    const mult =
      strategyMultiplier === 'custom'
        ? (Number(customMultiplier) || 1)
        : strategyMultiplier
    const base = totalAmount * mult
    const fee = Number(customFee) || 0
    return base + fee
  }, [totalAmount, strategyMultiplier, customMultiplier, customFee])
  /** 兼容旧引用：是否使用倍数 */
  const useStrategyMultiplier = strategyMultiplier > 0 || strategyMultiplier === 'custom'

  const systemPrice = totalAmount
  const totalA = useMemo(() => {
    const u = Number(packageAUnitPrice)
    const q = Number(packageAQuantity)
    if (Number.isFinite(u) && Number.isFinite(q) && u >= 0 && q > 0) return u * q
    return 0
  }, [packageAUnitPrice, packageAQuantity])
  const totalB = useMemo(() => {
    const u = Number(packageBUnitPrice)
    const q = Number(packageBQuantity)
    if (Number.isFinite(u) && Number.isFinite(q) && u >= 0 && q > 0) return u * q
    return 0
  }, [packageBUnitPrice, packageBQuantity])
  /** 两套餐合计（A+B）；用于对比策略价（系统价×倍数+定制费）、提交 final_quote、建议已收定金 */
  const packagesTotal = totalA + totalB
  const quoteTotalNum = packagesTotal > 0 ? packagesTotal : NaN
  const isBelowSystem = packagesTotal > 0 && packagesTotal < strategyPrice
  const canSubmitPrice = !isBelowSystem
  const finalQuoteNum = quoteTotalNum
  /** 建议已收定金 = 两套餐合计的一半（销售可只提供一个套餐时仍手动填写） */
  const suggestedDeposit = packagesTotal > 0 ? packagesTotal / 2 : NaN

  /** 数量输入框正在编辑时的临时值，避免输入时被立即重置为 1（如清空后输入新数） */
  const [editingQty, setEditingQty] = useState({})

  /** 拖拽排序：@dnd-kit 处理已选商品顺序 */
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 8 } })
  )
  const handleCartDragEnd = (event) => {
    const { active, over } = event
    if (!over || active.id === over.id) return
    setSelectedItems((prev) => arrayMove(prev, active.id, over.id))
  }

  useEffect(() => {
    let timer = null
    timer = setTimeout(async () => {
      try {
        const statsData = await getTodayStats().catch(() => null)
        setStats(statsData?.data || null)
      } catch (error) {
        Toast.show({ content: '加载销售信息失败' })
      } finally {
        // no-op
      }
    }, 300)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [refreshKey])

  useEffect(() => {
    let timer = null
    setProductLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts({
          page: 1,
          page_size: 40,
          search: productKeyword || undefined
        })
        const list = normalizeList(data)
        setProductResults(productKeyword ? list.slice(0, 20) : [])
      } catch (error) {
        Toast.show({ content: '加载商品失败' })
      } finally {
        setProductLoading(false)
      }
    }, 300)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [productKeyword, refreshKey])

  const groupedResults = useMemo(() => {
    const groups = new Map()
    productResults.forEach((product) => {
      const imageKey = product.image_url || product.image || ''
      const nameKey = (product.name || '').trim()
      const codeKey = product.product_code || ''
      const groupKey = nameKey || imageKey || codeKey
      if (!groups.has(groupKey)) {
        groups.set(groupKey, {
          key: groupKey,
          name: product.name,
          productCode: product.product_code,
          image: '',
          items: []
        })
      }
      groups.get(groupKey).items.push(product)
    })
    return Array.from(groups.values()).map((group) => {
      const itemWithImage = group.items.find((item) => item.image_url || item.image)
      return {
        ...group,
        image: itemWithImage ? (itemWithImage.image_url || itemWithImage.image || '') : ''
      }
    })
  }, [productResults])

  const openSpecPicker = async (group) => {
    if (!group?.items?.length) return
    setSpecGroup(group)
    setSpecPopupOpen(true)
    setSpecLoading(true)
    try {
      const data = await fetchProducts({
        page: 1,
        page_size: 200,
        search: group.name || undefined
      })
      const list = normalizeList(data)
      const filtered = list.filter((item) => {
        if (group.productCode) {
          return item.product_code === group.productCode
        }
        return (item.name || '').trim() === (group.name || '').trim()
      })
      const deduped = Array.from(new Map(
        filtered.map((item) => {
          const key = `${item.specification || ''}::${item.price}`
          return [key, item]
        })
      ).values())
      if (deduped.length > 0) {
        setSpecGroup((prev) => (prev ? { ...prev, items: deduped } : prev))
      }
    } catch (error) {
      Toast.show({ content: '加载规格失败' })
    } finally {
      setSpecLoading(false)
    }
  }

  const closeSpecPicker = () => {
    setSpecPopupOpen(false)
    setSpecGroup(null)
    setSpecLoading(false)
  }

  const clearSearch = () => {
    setProductKeyword('')
    setProductResults([])
  }

  const chooseSpec = (product) => {
    addProduct(product, specGroup?.items || [])
    closeSpecPicker()
    clearSearch()
  }

  const openImagePreview = (imageUrl) => {
    const resolved = resolveImageUrl(imageUrl)
    if (!resolved) return
    setPreviewImage(imageUrl)
  }

  const closeImagePreview = () => {
    setPreviewImage('')
  }

  /** 从同货号/同名的商品列表中取第一个有图的，用于无图规格补图 */
  const getImageFallback = (product, list) => {
    if (!list?.length || (product.image_url || product.image)) return null
    const sameProduct = (p) =>
      (p.product_code && p.product_code === product.product_code) ||
      (p.name || '').trim() === (product.name || '').trim()
    const match = list.find((p) => sameProduct(p) && (p.image_url || p.image))
    return match ? { image: match.image, image_url: match.image_url } : null
  }

  const addProduct = (product, imageFallbackList) => {
    const list = imageFallbackList && imageFallbackList.length ? imageFallbackList : productResults
    const fallback = getImageFallback(product, list)
    const itemToAdd = fallback
      ? { ...product, quantity: 1, image: product.image || fallback.image, image_url: product.image_url || fallback.image_url }
      : { ...product, quantity: 1 }
    setSelectedItems((prev) => {
      const existing = prev.find((item) => item.id === product.id)
      if (existing) {
        return prev.map((item) =>
          item.id === product.id
            ? { ...item, quantity: item.quantity + 1 }
            : item
        )
      }
      return [...prev, itemToAdd]
    })
    clearSearch()
  }

  const changeQuantity = (productId, delta) => {
    setEditingQty((prev) => {
      const next = { ...prev }
      delete next[productId]
      return next
    })
    setSelectedItems((prev) =>
      prev
        .map((item) =>
          item.id === productId
            ? { ...item, quantity: Math.max(1, item.quantity + delta) }
            : item
        )
        .filter((item) => item.quantity > 0)
    )
  }

  /** 手动设置数量（输入框失焦时提交） */
  const commitQuantity = (productId, value) => {
    const num = parseInt(String(value).trim(), 10)
    const finalNum = Number.isNaN(num) || num < 1 ? 1 : Math.min(9999, num)
    setSelectedItems((prev) =>
      prev.map((item) =>
        item.id === productId ? { ...item, quantity: finalNum } : item
      )
    )
    setEditingQty((prev) => {
      const next = { ...prev }
      delete next[productId]
      return next
    })
  }

  const removeItem = (productId) => {
    setSelectedItems((prev) => prev.filter((item) => item.id !== productId))
  }

  const confirmRemoveItem = (item) => {
    const name = item?.name || item?.specification || '该商品'
    if (!window.confirm(`确定从已选商品中移除「${name}」？`)) return
    removeItem(item.id)
  }

  const updateOrderNote = (index, value) => {
    setOrderNotes((prev) => {
      const next = [...prev]
      next[index] = value
      return next
    })
  }
  const addOrderNote = () => setOrderNotes((prev) => [...prev, ''])
  const removeOrderNote = (index) => {
    setOrderNotes((prev) => (prev.length <= 1 ? [''] : prev.filter((_, i) => i !== index)))
  }

  const handleContractFiles = (files) => {
    if (!files?.length) return
    const newFiles = Array.from(files)
    setContractFiles((prev) => [...prev, ...newFiles])
    newFiles.forEach((file) => {
      const reader = new FileReader()
      reader.onload = () => setContractPreviews((prev) => [...prev, reader.result])
      reader.readAsDataURL(file)
    })
  }

  const removeContractFile = (index) => {
    setContractFiles((prev) => prev.filter((_, i) => i !== index))
    setContractPreviews((prev) => prev.filter((_, i) => i !== index))
  }

  const runContractOcr = async (imageIndex) => {
    const src = contractPreviews[imageIndex]
    if (!src) return
    setOcrLoading(true)
    setOcrPopupOpen(true)
    setOcrResult('识别中…')
    try {
      const Tesseract = (await import('tesseract.js')).default
      const { data } = await Tesseract.recognize(src, 'chi_sim+eng', {
        logger: () => {}
      })
      setOcrResult(data?.text?.trim() || '未识别到文字')
    } catch (e) {
      setOcrResult('识别失败，请重试')
    } finally {
      setOcrLoading(false)
    }
  }

  const takePhoto = async () => {
    try {
      const photo = await Camera.getPhoto({
        resultType: CameraResultType.DataUrl,
        source: CameraSource.Camera,
        quality: 80
      })
      if (photo?.dataUrl) {
        setContractPreviews((prev) => [...prev, photo.dataUrl])
        const response = await fetch(photo.dataUrl)
        const blob = await response.blob()
        const file = new File([blob], `contract_${Date.now()}.jpg`, { type: blob.type })
        setContractFiles((prev) => [...prev, file])
      }
    } catch (error) {
      Toast.show({ content: '上传失败' })
    }
  }

  const submitOrder = async () => {
    if (!contractConfirmed) {
      Toast.show({ content: '请先勾选「我已核对合同与录入一致」' })
      return
    }
    if (selectedItems.length === 0) {
      Toast.show({ content: '请先选择商品' })
      return
    }
    const finalAmount = Number.isFinite(quoteTotalNum) && quoteTotalNum > 0 ? quoteTotalNum : systemPrice
    if (isBelowSystem) {
      Toast.show({ content: 'A+B 合计低于策略价，请发起议价申请或修改套餐后再提交' })
      return
    }
    try {
      const formData = new FormData()
      formData.append('customer_data', JSON.stringify({
        nickname: customerName || '',
        phone: customerPhone || '',
        address: '',
        customer_type: 'retail',
        shipping_method: shippingMethod
      }))
      formData.append('cart_items', JSON.stringify(
        selectedItems.map((item) => ({
          product_id: item.id,
          specification: item.specification || '',
          quantity: item.quantity,
          unit_price: item.price
        }))
      ))
      const deliveryDateOnly = deliveryDateTime ? deliveryDateTime.slice(0, 10) : ''
      formData.append('wedding_date', deliveryDateOnly)
      formData.append('delivery_date', deliveryDateOnly)
      formData.append('wedding_location', weddingLocation || '')
      const orderNotesText = orderNotes
        .map((n) => n.trim())
        .filter(Boolean)
        .map((n, i) => `${i + 1}. ${n}`)
        .join('\n')
      const sourceLine = customerSource && customerSource !== '不限'
        ? (customerSource === '婚庆推荐客户' && weddingRecommendBy.trim()
          ? `客户来源：${customerSource}（推荐婚庆：${weddingRecommendBy.trim()}）`
          : `客户来源：${customerSource}`)
        : ''
      const notesParts = [
        customerNote,
        sourceLine,
        shippingMethod === 'custom' && shippingMethodCustom ? `发货方式：${shippingMethodCustom}` : '',
        orderNotesText
      ].filter(Boolean)
      formData.append('notes', notesParts.join('\n'))
      formData.append('package_combination', JSON.stringify(selectedItems))
      formData.append('final_quote', String(finalAmount))
      const paidNum = paidAmount.trim() ? parseFloat(paidAmount) : null
      if (paidNum !== null && !Number.isNaN(paidNum) && paidNum >= 0) {
        formData.append('paid_amount', String(paidNum))
      }
      contractFiles.forEach((file) => {
        formData.append('contract_images', file)
      })
      await createOrderMultipart(formData)
      Toast.show({ content: '订单已保存' })
      setSelectedItems([])
      setCustomerNote('')
      setWeddingRecommendBy('')
      setOrderNotes([''])
      setPaidAmount('')
      setWeddingLocation('')
      setDeliveryDateTime('')
      setShippingMethodCustom('')
      setContractFiles([])
      setContractPreviews([])
      setContractConfirmed(false)
    } catch (error) {
      Toast.show({ content: '订单提交失败' })
    }
  }

  return (
    <div className="page">
      <Card className="card">
        <div className="page-header">
          <div>
            <div className="page-title">销售开单</div>
            <div className="muted">客户与订单快速入口</div>
          </div>
          <Button color="primary" onClick={() => navigate('/orders')}>
            进入订单中心
          </Button>
        </div>
      </Card>

      <Card className="card">
        <div className="card-title">今日销售摘要</div>
        <div className={isDesktop ? 'desktop-stat-grid' : 'stat-grid'}>
          <div>
            <div className="stat-value">{stats?.order_count ?? 0}</div>
            <div className="stat-desc">今日订单</div>
          </div>
          <div>
            <div className="stat-value">{formatCurrency(stats?.sales_amount ?? 0)}</div>
            <div className="stat-desc">今日成交</div>
          </div>
        </div>
      </Card>

      {isDesktop && (
        <Card className="card">
          <div className="card-title">快捷操作</div>
          <div className="desktop-actions">
            <Button color="primary" onClick={() => navigate('/sales')}>新建开单</Button>
            <Button onClick={() => navigate('/orders')}>查看订单</Button>
            <Button onClick={() => navigate('/inventory')}>库存查询</Button>
            <Button onClick={() => navigate('/profile')}>账号管理</Button>
          </div>
        </Card>
      )}

      <Card className="card customer-register-card">
        <div className="card-title">客户登记</div>
        <div className="customer-register-form">
          <div className="register-row register-row-2">
            <div className="register-field">
              <label>客户姓名/昵称 <span className="optional">选填</span></label>
              <Input
                placeholder="请输入"
                value={customerName}
                onChange={setCustomerName}
              />
            </div>
            <div className="register-field">
              <label>联系电话 <span className="optional">选填</span></label>
              <Input
                placeholder="请输入"
                value={customerPhone}
                onChange={setCustomerPhone}
              />
            </div>
          </div>
          <div className="register-row">
            <div className="register-field">
              <label>客户来源 <span className="optional">选填</span></label>
              <button
                type="button"
                className="register-source-btn"
                onClick={() => setSourcePopupOpen(true)}
              >
                {customerSource}
              </button>
            </div>
          </div>
          {customerSource === '婚庆推荐客户' && (
            <div className="register-row">
              <div className="register-field">
                <label>推荐婚庆 <span className="optional">选填</span></label>
                <Input
                  placeholder="请填写是哪个婚庆推荐的"
                  value={weddingRecommendBy}
                  onChange={setWeddingRecommendBy}
                />
              </div>
            </div>
          )}
          <div className="register-row register-row-2">
            <div className="register-field">
              <label>交付时间 <span className="optional">选填</span></label>
              <input
                type="datetime-local"
                step="3600"
                value={deliveryDateTime}
                onChange={(e) => setDeliveryDateTime(e.target.value)}
                className="register-input"
              />
            </div>
            <div className="register-field">
              <label>婚礼/送货地点 <span className="optional">选填</span></label>
              <Input
                placeholder="请输入"
                value={weddingLocation}
                onChange={setWeddingLocation}
              />
            </div>
          </div>
          <div className="register-row">
            <div className="register-field">
              <label>发货方式 <span className="optional">选填</span></label>
              <div className="register-shipping">
                {SHIPPING_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    type="button"
                    className={`register-ship-btn ${shippingMethod === opt.value ? 'active' : ''}`}
                    onClick={() => setShippingMethod(opt.value)}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
              {shippingMethod === 'custom' && (
                <Input
                  placeholder="请填写具体发货方式"
                  value={shippingMethodCustom}
                  onChange={setShippingMethodCustom}
                  className="register-custom-shipping"
                  style={{ marginTop: 8 }}
                />
              )}
            </div>
          </div>
          <div className="register-row">
            <div className="register-field">
              <label>客户备注 <span className="optional">选填</span></label>
              <Input
                placeholder="选填"
                value={customerNote}
                onChange={setCustomerNote}
              />
            </div>
          </div>
        </div>
      </Card>

      <Card className="card">
        <div className="card-title">选品搜索</div>
        <SearchBar
          placeholder="搜索产品名称/货号，点击下拉选择"
          value={productKeyword}
          onChange={setProductKeyword}
          onClear={() => setProductKeyword('')}
        />
        {(productResults.length > 0 || (productKeyword && !productLoading) || productLoading) && productKeyword && (
          <div className="search-dropdown">
            {productLoading && <div className="empty-state">搜索中...</div>}
            {!productLoading && groupedResults.length > 0 ? (
              groupedResults.map((group) => {
                const imageSrc = resolveImageUrl(group.image)
                const hasMultiple = group.items.length > 1
                const firstItem = group.items[0]
                const prices = group.items.map((item) => Number(item.price || 0)).sort((a, b) => a - b)
                const priceText = hasMultiple
                  ? `${formatCurrency(prices[0])} ~ ${formatCurrency(prices[prices.length - 1])}`
                  : formatCurrency(prices[0] || 0)
                return (
                  <button
                    key={group.key}
                    type="button"
                    className="search-item"
                    onClick={() => (hasMultiple ? openSpecPicker(group) : addProduct(firstItem, group.items))}
                  >
                    <span className="search-item-thumb">
                      {imageSrc ? (
                        <SmartImage src={group.image} alt={group.name} />
                      ) : (
                        <span className="search-item-placeholder">无图</span>
                      )}
                    </span>
                    <span className="search-item-main">
                      <span className="search-item-title">{group.name}</span>
                      <span className="search-item-meta">
                        {hasMultiple
                          ? `多规格(${group.items.length}) · ${priceText}`
                          : `${firstItem.specification || '标准规格'} · ${priceText}`}
                      </span>
                    </span>
                  </button>
                )
              })
            ) : !productLoading ? (
              <div className="empty-state">没有匹配的商品</div>
            ) : null}
          </div>
        )}
      </Card>

      {/* 已按需求移除图片墙，仅保留搜索下拉选品 */}

      <Card className="card">
        <div className="section-row">
          <div className="card-title">已选商品</div>
          <span className="muted">共 {selectedItems.length} 项</span>
        </div>
        {selectedItems.length === 0 && (
          <div className="empty-state">暂未选择商品</div>
        )}
        {selectedItems.length > 0 && (
          <DndContext
            sensors={sensors}
            collisionDetection={closestCenter}
            onDragEnd={handleCartDragEnd}
          >
            <div className="cart-grid">
              <SortableContext
                items={selectedItems.map((_, i) => i)}
                strategy={verticalListSortingStrategy}
              >
                {selectedItems.map((item, index) => (
                  <SortableCartCard
                    key={`${item.id ?? item.product_code}-${index}`}
                    item={item}
                    index={index}
                    editingQty={editingQty}
                    setEditingQty={setEditingQty}
                    commitQuantity={commitQuantity}
                    changeQuantity={changeQuantity}
                    confirmRemoveItem={confirmRemoveItem}
                    openImagePreview={openImagePreview}
                    formatCurrency={formatCurrency}
                    resolveImageUrl={resolveImageUrl}
                  />
                ))}
              </SortableContext>
            </div>
          </DndContext>
        )}
      {selectedItems.length > 0 && (
        <div className="cart-summary">
          <span>合计（系统价）</span>
          <strong>{formatCurrency(totalAmount)}</strong>
        </div>
      )}
      {selectedItems.length > 0 && (
        <div className="order-notes-section">
          <div className="order-notes-title">订单备注</div>
          <div className="order-notes-list">
            {orderNotes.map((note, index) => (
              <div key={index} className="order-note-row">
                <span className="order-note-num">{index + 1}.</span>
                <Input
                  placeholder={`备注 ${index + 1}`}
                  value={note}
                  onChange={(val) => updateOrderNote(index, val)}
                  className="order-note-input"
                />
                {orderNotes.length > 1 && (
                  <Button size="mini" fill="none" onClick={() => removeOrderNote(index)}>删除</Button>
                )}
              </div>
            ))}
          </div>
          <Button size="small" fill="outline" onClick={addOrderNote} style={{ marginTop: 8 }}>
            + 添加备注
          </Button>
        </div>
      )}
      </Card>

      {selectedItems.length > 0 && (
        <Card className="card">
          <div className="card-title">报价与议价</div>
          <div className="quote-block">
            <div className="quote-row">
              <span className="quote-label">系统价格</span>
              <strong>{formatCurrency(systemPrice)}</strong>
            </div>
            <div className="quote-row" style={{ flexWrap: 'wrap', gap: '8px 16px' }}>
              <label className="quote-check">
                <input
                  type="radio"
                  name="strategyMultiplier"
                  checked={strategyMultiplier === 1.05}
                  onChange={() => setStrategyMultiplier(1.05)}
                />
                系统价×1.05
              </label>
              <label className="quote-check">
                <input
                  type="radio"
                  name="strategyMultiplier"
                  checked={strategyMultiplier === 1.1}
                  onChange={() => setStrategyMultiplier(1.1)}
                />
                系统价×1.1
              </label>
              <label className="quote-check">
                <input
                  type="radio"
                  name="strategyMultiplier"
                  checked={strategyMultiplier === 1.15}
                  onChange={() => setStrategyMultiplier(1.15)}
                />
                系统价×1.15
              </label>
              <label className="quote-check">
                <input
                  type="radio"
                  name="strategyMultiplier"
                  checked={strategyMultiplier === 'custom'}
                  onChange={() => setStrategyMultiplier('custom')}
                />
                自定义
              </label>
              {strategyMultiplier === 'custom' && (
                <span className="quote-custom-mult">
                  <Input
                    type="number"
                    min={0}
                    step={0.01}
                    placeholder="倍数"
                    value={customMultiplier}
                    onChange={(val) => setCustomMultiplier(val)}
                    className="quote-input quote-input-small"
                  />
                </span>
              )}
            </div>
            <div className="quote-row">
              <span className="quote-label">定制费用（元）</span>
              <Input
                type="number"
                placeholder="0"
                value={customFee}
                onChange={setCustomFee}
                className="quote-input"
              />
            </div>
            <div className="quote-row">
              <span className="quote-label">策略价（建议报价）</span>
              <strong className="quote-strategy">{formatCurrency(strategyPrice)}</strong>
            </div>
            <div className="quote-subsection" style={{ marginTop: 8 }}>
              <div className="quote-row">
                <span className="quote-label">套餐A 单价（元）</span>
                <Input
                  type="number"
                  min={0}
                  step={0.01}
                  placeholder="销售输入"
                  value={packageAUnitPrice}
                  onChange={setPackageAUnitPrice}
                  className="quote-input"
                />
              </div>
              <div className="quote-row">
                <span className="quote-label">套餐A 份数</span>
                <Input
                  type="number"
                  min={1}
                  step={1}
                  placeholder="销售输入"
                  value={packageAQuantity}
                  onChange={setPackageAQuantity}
                  className="quote-input"
                />
              </div>
              <div className="quote-row">
                <span className="quote-label">套餐A 合计</span>
                <strong>{formatCurrency(totalA)}</strong>
              </div>
            </div>
            <div className="quote-subsection" style={{ marginTop: 8 }}>
              <div className="quote-row">
                <span className="quote-label">套餐B 单价（元）</span>
                <Input
                  type="number"
                  min={0}
                  step={0.01}
                  placeholder="销售输入（可不填）"
                  value={packageBUnitPrice}
                  onChange={setPackageBUnitPrice}
                  className="quote-input"
                />
              </div>
              <div className="quote-row">
                <span className="quote-label">套餐B 份数</span>
                <Input
                  type="number"
                  min={1}
                  step={1}
                  placeholder="销售输入（可不填）"
                  value={packageBQuantity}
                  onChange={setPackageBQuantity}
                  className="quote-input"
                />
              </div>
              <div className="quote-row">
                <span className="quote-label">套餐B 合计</span>
                <strong>{formatCurrency(totalB)}</strong>
              </div>
            </div>
            <div className="quote-row" style={{ marginTop: 12 }}>
              <span className="quote-label">A+B 合计</span>
              <strong className={isBelowSystem ? 'quote-below' : ''}>
                {packagesTotal > 0 ? formatCurrency(packagesTotal) : '—'}
              </strong>
            </div>
            <div className="quote-row muted" style={{ fontSize: 12 }}>
              <span>对比策略价格：策略价 {formatCurrency(strategyPrice)}，A+B 合计 {packagesTotal > 0 ? formatCurrency(packagesTotal) : '—'}</span>
            </div>
            {isBelowSystem && (
              <div className="quote-warn">
                <span>合计低于策略价，需发起议价申请，须经淼姐审批通过后方可提交。</span>
                <Button size="mini" color="primary" onClick={() => setNegotiatePopupOpen(true)}>
                  发起议价申请
                </Button>
              </div>
            )}
            <div className="cart-paid-row" style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid #ffe1ea' }}>
              <span className="cart-paid-label">已收定金（元）</span>
              <Input
                type="number"
                min={0}
                step={0.01}
                placeholder="销售填写；两套餐时建议填合计的一半"
                value={paidAmount}
                onChange={setPaidAmount}
                className="cart-paid-input"
              />
              {Number.isFinite(suggestedDeposit) && (
                <div className="quote-row" style={{ marginTop: 8, alignItems: 'center', gap: 8 }}>
                  <span className="muted" style={{ fontSize: 12 }}>建议已收定金（合计的一半）：{formatCurrency(suggestedDeposit)}</span>
                  <Button size="mini" fill="outline" onClick={() => setPaidAmount(String(suggestedDeposit))}>
                    填为一半
                  </Button>
                </div>
              )}
            </div>
          </div>
        </Card>
      )}

      <Popup
        visible={Boolean(previewImage)}
        onMaskClick={closeImagePreview}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="image-preview">
          <div className="image-preview-body">
            <div className="image-preview-stage">
              <SmartImage src={previewImage} alt="预览图片" />
            </div>
          </div>
          <div className="image-preview-footer">
            <Button size="mini" onClick={closeImagePreview}>关闭</Button>
          </div>
        </div>
      </Popup>

      <Popup
        visible={specPopupOpen}
        onMaskClick={closeSpecPicker}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="spec-popup">
          <div className="spec-header">
            <div>
              <div className="spec-title">{specGroup?.name || '选择规格'}</div>
              <div className="muted">请选择规格后加入清单</div>
            </div>
            <Button size="mini" onClick={closeSpecPicker}>关闭</Button>
          </div>
          {specGroup?.image && (
            <div className="spec-image">
              <SmartImage src={specGroup.image} alt={specGroup?.name} />
            </div>
          )}
          <div className="spec-list">
            {specLoading && <div className="empty-state">加载规格中...</div>}
            {!specLoading && (specGroup?.items || []).length === 0 && (
              <div className="empty-state">暂无可选规格</div>
            )}
            {!specLoading && (specGroup?.items || []).map((product) => (
              <button
                key={product.id || `${product.product_code}-${product.specification}`}
                type="button"
                className="spec-item"
                onClick={() => chooseSpec(product)}
              >
                <span className="spec-item-name">{product.specification || '标准规格'}</span>
                <span className="spec-item-price">{formatCurrency(product.price)}</span>
              </button>
            ))}
          </div>
          <div className="spec-footer">
            <Button size="mini" onClick={closeSpecPicker}>暂不选择</Button>
          </div>
        </div>
      </Popup>

      <Popup
        visible={sourcePopupOpen}
        onMaskClick={() => setSourcePopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="spec-popup source-popup">
          <div className="spec-header">
            <div>
              <div className="spec-title">客户来源</div>
              <div className="muted">请选择客户来源</div>
            </div>
            <Button size="mini" onClick={() => setSourcePopupOpen(false)}>关闭</Button>
          </div>
          <div className="source-cards">
            {CUSTOMER_SOURCE_OPTIONS.map((opt) => (
              <button
                key={opt}
                type="button"
                className={`source-card ${customerSource === opt ? 'active' : ''}`}
                onClick={() => {
                  setCustomerSource(opt)
                  setSourcePopupOpen(false)
                }}
              >
                {opt}
              </button>
            ))}
          </div>
        </div>
      </Popup>

      <Popup
        visible={negotiatePopupOpen}
        onMaskClick={() => setNegotiatePopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="spec-popup">
          <div className="spec-header">
            <div>
              <div className="spec-title">发起议价申请</div>
              <div className="muted">最终报价低于策略价时，须经淼姐审批通过后方可提交订单</div>
            </div>
            <Button size="mini" onClick={() => setNegotiatePopupOpen(false)}>关闭</Button>
          </div>
          <div className="quote-block" style={{ marginTop: 12 }}>
            <div className="quote-row">
              <span className="quote-label">策略价格</span>
              <strong>{formatCurrency(strategyPrice)}</strong>
            </div>
            <div className="quote-row">
              <span className="quote-label">申请价（A+B 合计）</span>
              <strong>{packagesTotal > 0 ? formatCurrency(packagesTotal) : '—'}</strong>
            </div>
            <div className="quote-row">
              <span className="quote-label">申请理由 / 客户异议简述</span>
              <Input
                placeholder="请填写议价原因，便于淼姐审批"
                value={negotiateReason}
                onChange={setNegotiateReason}
                className="quote-input"
              />
            </div>
          </div>
          <div className="muted" style={{ marginTop: 12, fontSize: 12 }}>
            审批功能将在你确认《报价与议价流程说明》后实现。当前可先将上述信息复制到工作群，获得老板同意后再在系统中完成审批。
          </div>
          <div className="spec-footer" style={{ marginTop: 16 }}>
            <Button size="mini" onClick={() => setNegotiatePopupOpen(false)}>关闭</Button>
          </div>
        </div>
      </Popup>

      <Card className="card">
        <div className="section-row">
          <div className="card-title">合同和产品组合图片</div>
          <Button size="mini" onClick={takePhoto}>上传</Button>
        </div>
        <div className="muted" style={{ marginBottom: 8 }}>可上传合同照片或产品组合照片，支持从相册选择</div>
        <div className="contract-upload">
          <input
            type="file"
            accept="image/*"
            multiple
            onChange={(e) => handleContractFiles(e.target.files)}
          />
          {contractPreviews.length > 0 && (
            <div className="contract-preview-list">
              {contractPreviews.map((src, i) => (
                <div key={i} className="contract-preview-item">
                  <img src={src} alt={`合同/产品组合 ${i + 1}`} />
                  <div className="contract-preview-actions">
                    <Button size="mini" fill="outline" onClick={() => runContractOcr(i)} disabled={ocrLoading}>
                      识别
                    </Button>
                    <Button size="mini" fill="none" className="contract-remove-btn" onClick={() => removeContractFile(i)}>删除</Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </Card>

      <Popup
        visible={ocrPopupOpen}
        onMaskClick={() => setOcrPopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16, maxHeight: '70vh' }}
      >
        <div className="spec-popup">
          <div className="spec-header">
            <div>
              <div className="spec-title">合同文字识别</div>
              <div className="muted">此为自动识别，请务必与纸质合同核对，仅供参考</div>
            </div>
            <Button size="mini" onClick={() => setOcrPopupOpen(false)}>关闭</Button>
          </div>
          <div className="ocr-result-box">
            {ocrLoading ? '识别中…' : (ocrResult || '未识别到文字')}
          </div>
        </div>
      </Popup>

      <Card className="card">
        <div className="contract-confirm-row">
          <label className="contract-confirm-label">
            <input
              type="checkbox"
              checked={contractConfirmed}
              onChange={(e) => setContractConfirmed(e.target.checked)}
            />
            <span>我已核对合同与录入一致</span>
          </label>
        </div>
        <div className="section-row" style={{ justifyContent: 'flex-end', marginTop: 8 }}>
          <Button size="mini" color="primary" onClick={submitOrder}>
            提交订单
          </Button>
        </div>
      </Card>
    </div>
  )
}

export default Sales
