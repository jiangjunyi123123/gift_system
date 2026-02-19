import React, { useEffect, useMemo, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Button, Card, Form, Input, Popup, SearchBar, Toast } from 'antd-mobile'
import { pinyin } from 'pinyin-pro'
import categoriesAPI from '../api/categories.js'
import { createProduct, fetchProducts, updateProduct } from '../api/products.js'
import { createStockMove, fetchStockMoves, fetchOpenPurchaseItemsForInbound } from '../api/inventory.js'
import { formatCurrency, formatDateTime, normalizeList } from '../utils/format.js'
import useIsDesktop from '../utils/useIsDesktop.js'
import SmartImage from '../components/SmartImage.jsx'
import { resolveImageUrl } from '../utils/imageUrl.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'
import LocationPicker, { LOCATION_CONFIG } from '../components/LocationPicker.jsx'

const ACTION_LABELS = {
  inbound: '入库',
  outbound: '出库'
}

export default function StockMove() {
  const location = useLocation()
  const isDesktop = useIsDesktop()
  const [keyword, setKeyword] = useState('')
  const [productionOutboundHint, setProductionOutboundHint] = useState(null)
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [movesLoading, setMovesLoading] = useState(true)
  const [moves, setMoves] = useState([])
  const [popupVisible, setPopupVisible] = useState(false)
  const [activeProduct, setActiveProduct] = useState(null)
  const [actionType, setActionType] = useState('inbound')
  const [submitting, setSubmitting] = useState(false)
  const [newProductSubmitting, setNewProductSubmitting] = useState(false)
  const [newProductImage, setNewProductImage] = useState(null)
  const [newProductName, setNewProductName] = useState('')
  const [newProductCode, setNewProductCode] = useState('')
  const [newProductSpec, setNewProductSpec] = useState('')
  const [newProductPrice, setNewProductPrice] = useState('')
  const [newProductQuantity, setNewProductQuantity] = useState('')
  const [newProductLocation, setNewProductLocation] = useState('')
  const [newProductProdDate, setNewProductProdDate] = useState('')
  const [newProductShelfLife, setNewProductShelfLife] = useState('')
  const [newProductNote, setNewProductNote] = useState('')
  const [newProductCategory, setNewProductCategory] = useState('')
  const [newProductIsSample, setNewProductIsSample] = useState(false)
  const [categories, setCategories] = useState([])
  const [hasMultipleSpecs, setHasMultipleSpecs] = useState(false)
  const [multipleSpecs, setMultipleSpecs] = useState([])
  const [specPopupVisible, setSpecPopupVisible] = useState(false)
  const [imagePopupVisible, setImagePopupVisible] = useState(false)
  const [isImageDragging, setIsImageDragging] = useState(false)
  const [imagePreview, setImagePreview] = useState(null)
  const [locationPickerVisible, setLocationPickerVisible] = useState(false)
  const [locationPickerTarget, setLocationPickerTarget] = useState('')
  const allLocationSlots = useMemo(() => {
    const slots = []
    LOCATION_CONFIG.forEach((config) => {
      config.slots.forEach((slot) => {
        slots.push({ value: slot, area: config.area, name: config.name })
      })
    })
    return slots
  }, [])

  const filteredCategories = useMemo(() => {
    return categories.filter((item) => {
      if (!item) return false
      if (item.id === null || item.id === undefined) return false
      const name = String(item.name || '').trim()
      if (!name) return false
      return name.toLowerCase() !== 'nan'
    })
  }, [categories])
  const [activeSection, setActiveSection] = useState('')
  const [inboundKeyword, setInboundKeyword] = useState('')
  const [outboundKeyword, setOutboundKeyword] = useState('')
  const [inboundList, setInboundList] = useState([])
  const [outboundList, setOutboundList] = useState([])
  const [inboundLoading, setInboundLoading] = useState(false)
  const [outboundLoading, setOutboundLoading] = useState(false)
  const [inboundProduct, setInboundProduct] = useState(null)
  const [inboundSpecPopupOpen, setInboundSpecPopupOpen] = useState(false)
  const [inboundSpecOptions, setInboundSpecOptions] = useState([])
  const [inboundSpecTitle, setInboundSpecTitle] = useState('')
  const [outboundProduct, setOutboundProduct] = useState(null)
  const [outboundSpecPopupOpen, setOutboundSpecPopupOpen] = useState(false)
  const [outboundSpecOptions, setOutboundSpecOptions] = useState([])
  const [outboundSpecTitle, setOutboundSpecTitle] = useState('')
  const [adjustKeyword, setAdjustKeyword] = useState('')
  const [adjustList, setAdjustList] = useState([])
  const [adjustLoading, setAdjustLoading] = useState(false)
  const [adjustProduct, setAdjustProduct] = useState(null)
  const [adjustSpecPopupOpen, setAdjustSpecPopupOpen] = useState(false)
  const [adjustSpecOptions, setAdjustSpecOptions] = useState([])
  const [adjustSpecTitle, setAdjustSpecTitle] = useState('')
  const [adjustTarget, setAdjustTarget] = useState('')
  const [adjustReason, setAdjustReason] = useState('')
  const [adjustLocation, setAdjustLocation] = useState('')
  const [locationKeyword, setLocationKeyword] = useState('')
  const [locationList, setLocationList] = useState([])
  const [locationLoading, setLocationLoading] = useState(false)
  const [locationProduct, setLocationProduct] = useState(null)
  const [locationSpecPopupOpen, setLocationSpecPopupOpen] = useState(false)
  const [locationSpecOptions, setLocationSpecOptions] = useState([])
  const [locationSpecTitle, setLocationSpecTitle] = useState('')
  const [locationValue, setLocationValue] = useState('')
  const [inboundRecordDate, setInboundRecordDate] = useState('')
  const [outboundRecordDate, setOutboundRecordDate] = useState('')
  const [inboundRecords, setInboundRecords] = useState([])
  const [outboundRecords, setOutboundRecords] = useState([])
  const [inboundRecordLoading, setInboundRecordLoading] = useState(false)
  const [outboundRecordLoading, setOutboundRecordLoading] = useState(false)
  const [inboundSpec, setInboundSpec] = useState('')
  const [outboundSpec, setOutboundSpec] = useState('')
  const [inboundQty, setInboundQty] = useState('')
  const [outboundQty, setOutboundQty] = useState('')
  const [inboundProdDate, setInboundProdDate] = useState('')
  const [outboundProdDate, setOutboundProdDate] = useState('')
  const [inboundShelfLife, setInboundShelfLife] = useState('')
  const [outboundShelfLife, setOutboundShelfLife] = useState('')
  const [inboundLocation, setInboundLocation] = useState('')
  const [outboundLocation, setOutboundLocation] = useState('')
  const [inboundNote, setInboundNote] = useState('')
  const [outboundNote, setOutboundNote] = useState('')
  const [inboundOpenItems, setInboundOpenItems] = useState([])
  const [inboundOpenItemsLoading, setInboundOpenItemsLoading] = useState(false)
  const [inboundPurchaseItemId, setInboundPurchaseItemId] = useState('')
  const [moveFilters, setMoveFilters] = useState({
    product: '',
    operator: '',
    startDate: '',
    endDate: '',
    moveType: ''
  })
  const [exportFields, setExportFields] = useState([
    'created_at',
    'product_code',
    'product_name',
    'move_type',
    'quantity',
    'before_stock',
    'after_stock',
    'location',
    'note',
    'created_by'
  ])
  const [page, setPage] = useState(1)
  const [hasNext, setHasNext] = useState(false)
  const [detailVisible, setDetailVisible] = useState(false)
  const [activeMove, setActiveMove] = useState(null)
  const [imagePreviewVisible, setImagePreviewVisible] = useState(false)
  const [previewIndex, setPreviewIndex] = useState(0)
  const [previewScale, setPreviewScale] = useState(1)
  const [previewOffset, setPreviewOffset] = useState({ x: 0, y: 0 })
  const [isDragging, setIsDragging] = useState(false)
  const [dragStart, setDragStart] = useState(null)
  const [autoPlay, setAutoPlay] = useState(true)
  const [touchStartX, setTouchStartX] = useState(null)
  const [pinchStart, setPinchStart] = useState(null)
  const refreshKey = useRefreshSignal()

  const params = useMemo(() => {
    const payload = { page: 1, page_size: 60 }
    if (keyword) payload.search = keyword
    return payload
  }, [keyword])

  const locationOptions = useMemo(() => {
    const options = new Set()
    moves.forEach((move) => {
      if (move.location) options.add(move.location)
    })
    return Array.from(options)
  }, [moves])

  const groupedProducts = useMemo(() => {
    const groups = new Map()
    products.forEach((product) => {
      const key = product.product_code || (product.name || '').trim()
      if (!groups.has(key)) {
        groups.set(key, {
          key,
          name: product.name,
          productCode: product.product_code,
          items: []
        })
      }
      groups.get(key).items.push(product)
    })
    return Array.from(groups.values())
  }, [products])

  const groupedInboundList = useMemo(() => {
    const groups = new Map()
    inboundList.forEach((product) => {
      const imageKey = product.image_url || product.image || ''
      const nameKey = (product.name || '').trim()
      const groupKey = nameKey || imageKey || product.product_code || ''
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
      return { ...group, image: itemWithImage ? (itemWithImage.image_url || itemWithImage.image || '') : '' }
    })
  }, [inboundList])

  const groupedOutboundList = useMemo(() => {
    const groups = new Map()
    outboundList.forEach((product) => {
      const imageKey = product.image_url || product.image || ''
      const nameKey = (product.name || '').trim()
      const groupKey = nameKey || imageKey || product.product_code || ''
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
      return { ...group, image: itemWithImage ? (itemWithImage.image_url || itemWithImage.image || '') : '' }
    })
  }, [outboundList])

  const groupedAdjustList = useMemo(() => {
    const groups = new Map()
    adjustList.forEach((product) => {
      const imageKey = product.image_url || product.image || ''
      const nameKey = (product.name || '').trim()
      const groupKey = nameKey || imageKey || product.product_code || ''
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
      return { ...group, image: itemWithImage ? (itemWithImage.image_url || itemWithImage.image || '') : '' }
    })
  }, [adjustList])

  const groupedLocationList = useMemo(() => {
    const groups = new Map()
    locationList.forEach((product) => {
      const imageKey = product.image_url || product.image || ''
      const nameKey = (product.name || '').trim()
      const groupKey = nameKey || imageKey || product.product_code || ''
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
      return { ...group, image: itemWithImage ? (itemWithImage.image_url || itemWithImage.image || '') : '' }
    })
  }, [locationList])

  useEffect(() => {
    let timer = null
    timer = setTimeout(async () => {
      try {
        const response = await categoriesAPI.getCategories()
        setCategories(normalizeList(response?.data || response))
      } catch (error) {
        Toast.show({ content: '加载分类失败' })
      }
    }, 200)
    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [])

  useEffect(() => {
    let timer = null
    setLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts(params)
        setProducts(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载产品失败' })
      } finally {
        setLoading(false)
      }
    }, 300)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [params, refreshKey])

  useEffect(() => {
    let timer = null
    setInboundLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts({
          page: 1,
          page_size: 20,
          search: inboundKeyword || undefined
        })
        setInboundList(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载入库商品失败' })
      } finally {
        setInboundLoading(false)
      }
    }, 200)
    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [inboundKeyword])

  useEffect(() => {
    if (!inboundProduct?.id) {
      setInboundOpenItems([])
      setInboundPurchaseItemId('')
      return
    }
    setInboundOpenItemsLoading(true)
    fetchOpenPurchaseItemsForInbound(inboundProduct.id, inboundSpec || '')
      .then((data) => setInboundOpenItems(Array.isArray(data) ? data : []))
      .catch(() => setInboundOpenItems([]))
      .finally(() => setInboundOpenItemsLoading(false))
    setInboundPurchaseItemId('')
  }, [inboundProduct?.id, inboundSpec])

  useEffect(() => {
    let timer = null
    setOutboundLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts({
          page: 1,
          page_size: 20,
          search: outboundKeyword || undefined
        })
        setOutboundList(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载出库商品失败' })
      } finally {
        setOutboundLoading(false)
      }
    }, 200)
    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [outboundKeyword])

  useEffect(() => {
    if (activeSection) {
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  }, [activeSection])

  useEffect(() => {
    const state = location.state
    if (state?.fromProduction && state?.purchaseNumber) {
      setProductionOutboundHint({
        purchaseNumber: state.purchaseNumber,
        items: state.items || []
      })
      setActiveSection('outbound')
    }
  }, [location.state])

  useEffect(() => {
    let timer = null
    setAdjustLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts({
          page: 1,
          page_size: 20,
          search: adjustKeyword || undefined
        })
        setAdjustList(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载调整商品失败' })
      } finally {
        setAdjustLoading(false)
      }
    }, 200)
    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [adjustKeyword])

  useEffect(() => {
    let timer = null
    setLocationLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts({
          page: 1,
          page_size: 20,
          search: locationKeyword || undefined
        })
        setLocationList(normalizeList(data))
      } catch (error) {
        Toast.show({ content: '加载库位商品失败' })
      } finally {
        setLocationLoading(false)
      }
    }, 200)
    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [locationKeyword])

  const deriveProductCode = (name) => {
    if (!name) return ''
    const trimmed = name.trim()
    if (!trimmed) return ''
    const hasChinese = /[\u4e00-\u9fff]/.test(trimmed)
    if (hasChinese) {
      const initials = pinyin(trimmed, { pattern: 'first', toneType: 'none' })
        .replace(/\s+/g, '')
      return initials.toUpperCase()
    }
    const tokens = trimmed.split(/\s+/).filter(Boolean)
    const code = tokens.length > 1
      ? tokens.map((token) => token[0]).join('')
      : trimmed
    return code.toUpperCase()
  }

  const handleNewProduct = async () => {
    if (!newProductName) {
      Toast.show({ content: '请填写产品名称' })
      return
    }
    if (!newProductIsSample && !newProductCategory) {
      Toast.show({ content: '非样品商品请选择分类' })
      return
    }
    if (!newProductPrice) {
      Toast.show({ content: '请填写售价' })
      return
    }
    const code = deriveProductCode(newProductName)
    if (!code) {
      Toast.show({ content: '请填写产品名称' })
      return
    }
    try {
      const existing = await fetchProducts({ page: 1, page_size: 20, search: code })
      const list = normalizeList(existing)
      if (list.some((item) => (item.product_code || '').toUpperCase() === code || item.name === newProductName)) {
        Toast.show({ content: '货号已存在，请重新输入产品名称' })
        return
      }
    } catch (error) {
      // ignore
    }

    setNewProductSubmitting(true)
    try {
      const formData = new FormData()
      formData.append('name', newProductName)
      formData.append('product_code', code)
      if (newProductCategory) formData.append('category', newProductCategory)
      formData.append('price', Number(newProductPrice))
      if (newProductLocation) {
        formData.append('storage_location', newProductLocation)
      }
      if (newProductSpec) formData.append('specification', newProductSpec)
      if (newProductNote || newProductProdDate || newProductShelfLife) {
        const extra = [
          newProductNote,
          newProductProdDate ? `生产日期:${newProductProdDate}` : '',
          newProductShelfLife ? `保质期:${newProductShelfLife}` : ''
        ].filter(Boolean).join(' | ')
        formData.append('notes', extra)
      }
      if (newProductImage) {
        formData.append('image', newProductImage)
      }
      if (newProductIsSample) {
        formData.append('is_sample', true)
        formData.append('is_active', false)
      }
      const created = await createProduct(formData)
      Toast.show({ content: '商品已创建' })
      if (newProductQuantity) {
        await createStockMove({
          product: created.id,
          move_type: 'inbound',
          quantity: Number(newProductQuantity),
          location: newProductLocation || '',
          note: `新建入库${newProductSpec ? ` | 规格:${newProductSpec}` : ''}${
            newProductProdDate ? ` | 生产日期:${newProductProdDate}` : ''
          }${newProductShelfLife ? ` | 保质期:${newProductShelfLife}` : ''}`
        })
      }
      setActiveSection('')
      setNewProductImage(null)
      setNewProductName('')
      setNewProductCode('')
      setNewProductSpec('')
      setNewProductPrice('')
      setNewProductQuantity('')
      setNewProductLocation('')
      setNewProductProdDate('')
      setNewProductShelfLife('')
      setNewProductNote('')
      setNewProductCategory('')
      setNewProductIsSample(false)
      const data = await fetchProducts(params)
      setProducts(normalizeList(data))
    } catch (error) {
      // error handled in interceptor
    } finally {
      setNewProductSubmitting(false)
    }
  }

  const handleInboundSubmit = async () => {
    if (!inboundProduct) {
      Toast.show({ content: '请选择要入库的商品' })
      return
    }
    if (!inboundQty) {
      Toast.show({ content: '请填写入库数量' })
      return
    }
    setSubmitting(true)
    try {
      const payload = {
        product: inboundProduct.id,
        move_type: 'inbound',
        quantity: Number(inboundQty),
        location: inboundLocation || '',
        note: [
          inboundNote,
          inboundSpec ? `规格:${inboundSpec}` : '',
          inboundProdDate ? `生产日期:${inboundProdDate}` : '',
          inboundShelfLife ? `保质期:${inboundShelfLife}` : ''
        ].filter(Boolean).join(' | ')
      }
      if (inboundPurchaseItemId) payload.purchase_item = Number(inboundPurchaseItemId)
      await createStockMove(payload)
      Toast.show({ content: inboundPurchaseItemId ? '入库已记录，已回写采购「已到」' : '入库已记录' })
      setActiveSection('')
      setInboundProduct(null)
      setInboundSpec('')
      setInboundQty('')
      setInboundPurchaseItemId('')
      setInboundOpenItems([])
      setInboundProdDate('')
      setInboundShelfLife('')
      setInboundLocation('')
      setInboundNote('')
      const refreshed = await fetchProducts(params)
      setProducts(normalizeList(refreshed))
    } finally {
      setSubmitting(false)
    }
  }

  const handleOutboundSubmit = async () => {
    if (!outboundProduct) {
      Toast.show({ content: '请选择要出库的商品' })
      return
    }
    if (!outboundQty) {
      Toast.show({ content: '请填写出库数量' })
      return
    }
    setSubmitting(true)
    try {
      await createStockMove({
        product: outboundProduct.id,
        move_type: 'outbound',
        quantity: Number(outboundQty),
        location: outboundLocation || '',
        note: [
          outboundNote,
          outboundSpec ? `规格:${outboundSpec}` : '',
          outboundProdDate ? `生产日期:${outboundProdDate}` : '',
          outboundShelfLife ? `保质期:${outboundShelfLife}` : ''
        ].filter(Boolean).join(' | ')
      })
      Toast.show({ content: '出库已记录' })
      setActiveSection('')
      setOutboundProduct(null)
      setOutboundSpec('')
      setOutboundQty('')
      setOutboundProdDate('')
      setOutboundShelfLife('')
      setOutboundLocation('')
      setOutboundNote('')
      const refreshed = await fetchProducts(params)
      setProducts(normalizeList(refreshed))
    } finally {
      setSubmitting(false)
    }
  }

  const handleAdjustSubmit = async () => {
    if (!adjustProduct) {
      Toast.show({ content: '请选择要调整的商品' })
      return
    }
    if (!adjustTarget) {
      Toast.show({ content: '请填写调整后的库存' })
      return
    }
    setSubmitting(true)
    try {
      const currentStock = Number(adjustProduct.stock_quantity || 0)
      const targetStock = Number(adjustTarget)
      if (Number.isNaN(targetStock)) {
        Toast.show({ content: '库存必须是数字' })
        return
      }
      if (targetStock === currentStock) {
        Toast.show({ content: '库存未变化' })
        return
      }
      const moveType = targetStock > currentStock ? 'inbound' : 'outbound'
      const quantity = Math.abs(targetStock - currentStock)
      await createStockMove({
        product: adjustProduct.id,
        move_type: moveType,
        quantity,
        location: adjustLocation || '',
        note: [
          '库存调整',
          `原:${currentStock}`,
          `改:${targetStock}`,
          adjustReason ? `原因:${adjustReason}` : ''
        ].filter(Boolean).join(' | ')
      })
      Toast.show({ content: '库存已调整' })
      setActiveSection('')
      setAdjustProduct(null)
      setAdjustTarget('')
      setAdjustReason('')
      setAdjustLocation('')
    } finally {
      setSubmitting(false)
    }
  }

  const handleLocationSubmit = async () => {
    if (!locationProduct) {
      Toast.show({ content: '请选择要更新的商品' })
      return
    }
    if (!locationValue) {
      Toast.show({ content: '请填写库位' })
      return
    }
    setSubmitting(true)
    try {
      await updateProduct(locationProduct.id, {
        storage_location: locationValue
      })
      Toast.show({ content: '库位已更新' })
      setActiveSection('')
      setLocationProduct(null)
      setLocationValue('')
      const refreshed = await fetchProducts(params)
      setProducts(normalizeList(refreshed))
    } finally {
      setSubmitting(false)
    }
  }

  const openInboundPage = () => {
    setActiveSection('inbound')
    setInboundProduct(null)
    setInboundSpec('')
    setInboundQty('')
    setInboundProdDate('')
    setInboundShelfLife('')
    setInboundLocation('')
    setInboundNote('')
    setInboundKeyword('')
    setInboundSpecPopupOpen(false)
    setInboundSpecOptions([])
    setInboundSpecTitle('')
  }

  const openOutboundPage = () => {
    setActiveSection('outbound')
    setOutboundProduct(null)
    setOutboundSpec('')
    setOutboundQty('')
    setOutboundProdDate('')
    setOutboundShelfLife('')
    setOutboundLocation('')
    setOutboundNote('')
    setOutboundKeyword('')
    setOutboundSpecPopupOpen(false)
    setOutboundSpecOptions([])
    setOutboundSpecTitle('')
  }

  const openInboundSpecPicker = (group) => {
    setInboundSpecOptions(group.items || [])
    setInboundSpecTitle(group.name || '')
    setInboundSpecPopupOpen(true)
  }

  const openOutboundSpecPicker = (group) => {
    setOutboundSpecOptions(group.items || [])
    setOutboundSpecTitle(group.name || '')
    setOutboundSpecPopupOpen(true)
  }

  const openAdjustPage = () => {
    setActiveSection('adjust')
    setAdjustProduct(null)
    setAdjustKeyword('')
    setAdjustTarget('')
    setAdjustReason('')
    setAdjustLocation('')
    setAdjustSpecPopupOpen(false)
    setAdjustSpecOptions([])
    setAdjustSpecTitle('')
  }

  const openLocationPage = () => {
    setActiveSection('location')
    setLocationProduct(null)
    setLocationKeyword('')
    setLocationValue('')
    setLocationSpecPopupOpen(false)
    setLocationSpecOptions([])
    setLocationSpecTitle('')
  }

  const openNewProductPage = () => {
    setActiveSection('new')
    // 重置表单
    setNewProductImage(null)
    setImagePreview(null)
    setNewProductName('')
    setNewProductCode('')
    setHasMultipleSpecs(false)
    setMultipleSpecs([])
    setNewProductSpec('')
    setNewProductPrice('')
    setNewProductQuantity('')
    setNewProductLocation('')
    setNewProductProdDate('')
    setNewProductShelfLife('')
    setNewProductNote('')
    setNewProductIsSample(false)
  }

  // 图片拖曳上传处理
  const handleImageDragOver = (e) => {
    e.preventDefault()
    setIsImageDragging(true)
  }

  const handleImageDragLeave = (e) => {
    e.preventDefault()
    setIsImageDragging(false)
  }

  const handleImageDrop = (e) => {
    e.preventDefault()
    setIsImageDragging(false)
    const files = e.dataTransfer?.files
    if (files && files[0]) {
      handleImageFile(files[0])
    }
  }

  const handleImageFile = (file) => {
    if (!file.type.startsWith('image/')) {
      Toast.show('请选择图片文件')
      return
    }
    setNewProductImage(file)
    // 创建预览
    const reader = new FileReader()
    reader.onload = (e) => {
      setImagePreview(e.target.result)
    }
    reader.readAsDataURL(file)
  }

  const handleImageInputChange = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      handleImageFile(file)
    }
  }

  const openImageUploadPopup = () => {
    setImagePopupVisible(true)
  }

  // 多规格管理
  const handleToggleMultipleSpecs = (checked) => {
    setHasMultipleSpecs(checked)
    if (checked && multipleSpecs.length === 0) {
      // 初始化一个空规格
      setMultipleSpecs([{ id: Date.now(), name: '', relatedProducts: [] }])
    }
  }

  const openSpecManagement = () => {
    setSpecPopupVisible(true)
  }

  const handleAddSpec = () => {
    setMultipleSpecs([...multipleSpecs, { id: Date.now(), name: '', relatedProducts: [] }])
  }

  const handleRemoveSpec = (id) => {
    setMultipleSpecs(multipleSpecs.filter(spec => spec.id !== id))
  }

  const handleSpecNameChange = (id, name) => {
    setMultipleSpecs(multipleSpecs.map(spec => 
      spec.id === id ? { ...spec, name } : spec
    ))
  }

  // 库位选择器
  const openLocationPicker = (target) => {
    setLocationPickerTarget(target)
    setLocationPickerVisible(true)
  }

  const handleLocationSelect = (location) => {
    if (locationPickerTarget === 'inbound') {
      setInboundLocation(location)
    } else if (locationPickerTarget === 'outbound') {
      setOutboundLocation(location)
    } else if (locationPickerTarget === 'adjust') {
      setAdjustLocation(location)
    } else if (locationPickerTarget === 'location') {
      setLocationValue(location)
    } else if (locationPickerTarget === 'newProduct') {
      setNewProductLocation(location)
    }
    setLocationPickerVisible(false)
    setLocationPickerTarget('')
  }

  const openInboundListPage = () => {
    setActiveSection('inboundList')
    loadInboundRecords()
  }

  const openOutboundListPage = () => {
    setActiveSection('outboundList')
    loadOutboundRecords()
  }

  const openAdjustSpecPicker = (group) => {
    setAdjustSpecOptions(group.items || [])
    setAdjustSpecTitle(group.name || '')
    setAdjustSpecPopupOpen(true)
  }

  const openLocationSpecPicker = (group) => {
    setLocationSpecOptions(group.items || [])
    setLocationSpecTitle(group.name || '')
    setLocationSpecPopupOpen(true)
  }

  const formatMoveDate = (value) => {
    if (!value) return ''
    const date = new Date(value)
    if (Number.isNaN(date.getTime())) return String(value)
    return date.toLocaleDateString()
  }

  const groupMovesByDate = (list) => {
    const groups = new Map()
    list.forEach((move) => {
      const key = formatMoveDate(move.created_at)
      if (!groups.has(key)) {
        groups.set(key, [])
      }
      groups.get(key).push(move)
    })
    return Array.from(groups.entries())
  }

  const loadInboundRecords = async (dateValue = inboundRecordDate) => {
    setInboundRecordLoading(true)
    try {
      const data = await fetchStockMoves({
        page: 1,
        page_size: 200,
        move_type: 'inbound',
        start_date: dateValue || undefined,
        end_date: dateValue || undefined
      })
      setInboundRecords(normalizeList(data))
    } catch (error) {
      Toast.show({ content: '加载入库列表失败' })
    } finally {
      setInboundRecordLoading(false)
    }
  }

  const loadOutboundRecords = async (dateValue = outboundRecordDate) => {
    setOutboundRecordLoading(true)
    try {
      const data = await fetchStockMoves({
        page: 1,
        page_size: 200,
        move_type: 'outbound',
        start_date: dateValue || undefined,
        end_date: dateValue || undefined
      })
      setOutboundRecords(normalizeList(data))
    } catch (error) {
      Toast.show({ content: '加载出库列表失败' })
    } finally {
      setOutboundRecordLoading(false)
    }
  }

  const openPopup = (product, type) => {
    setActiveProduct(product)
    setActionType(type)
    setPopupVisible(true)
  }

  const handleSubmit = async (values) => {
    if (!activeProduct) return
    setSubmitting(true)
    try {
      const payload = {
        product: activeProduct.id,
        move_type: actionType,
        quantity: Number(values.quantity),
        location: values.location || '',
        note: values.note || ''
      }
      const result = await createStockMove(payload)
      setProducts((prev) =>
        prev.map((item) =>
          item.id === activeProduct.id
            ? { ...item, stock_quantity: result.after_stock }
            : item
        )
      )
      setMoves((prev) => [result, ...prev].slice(0, 20))
      Toast.show({ content: `${ACTION_LABELS[actionType]}已记录` })
      setPopupVisible(false)
    } finally {
      setSubmitting(false)
    }
  }


  const resetFilters = () => {
    setMoveFilters({
      product: '',
      operator: '',
      startDate: '',
      endDate: '',
      moveType: ''
    })
  }

  const openMoveDetail = (move) => {
    setActiveMove(move)
    setDetailVisible(true)
  }

  const closeMoveDetail = () => {
    setActiveMove(null)
    setDetailVisible(false)
  }

  const openImagePreview = () => {
    if (!activeMove) return
    setImagePreviewVisible(true)
    setPreviewIndex(0)
    setPreviewScale(1)
    setPreviewOffset({ x: 0, y: 0 })
    setAutoPlay(true)
  }

  const closeImagePreview = () => {
    setImagePreviewVisible(false)
    setPreviewScale(1)
    setPreviewOffset({ x: 0, y: 0 })
    setIsDragging(false)
    setDragStart(null)
  }

  const resolveMoveImages = (move) => {
    if (!move) return []
    const list = Array.isArray(move.product_images) ? move.product_images : []
    if (move.product_image && !list.includes(move.product_image)) {
      list.push(move.product_image)
    }
    return list.filter(Boolean)
  }

  const previewImages = resolveMoveImages(activeMove)
  const previewUrl = previewImages[previewIndex]

  const goPrev = () => {
    if (previewImages.length <= 1) return
    setPreviewIndex((prev) => (prev - 1 + previewImages.length) % previewImages.length)
    setPreviewScale(1)
    setPreviewOffset({ x: 0, y: 0 })
  }

  const goNext = () => {
    if (previewImages.length <= 1) return
    setPreviewIndex((prev) => (prev + 1) % previewImages.length)
    setPreviewScale(1)
    setPreviewOffset({ x: 0, y: 0 })
  }

  const handlePreviewWheel = (event) => {
    event.preventDefault()
    const delta = event.deltaY > 0 ? -0.1 : 0.1
    setPreviewScale((prev) => {
      const next = Math.min(3, Math.max(1, prev + delta))
      return Number(next.toFixed(2))
    })
  }

  const handlePreviewDoubleClick = () => {
    setPreviewScale((prev) => (prev > 1 ? 1 : 2))
    setPreviewOffset({ x: 0, y: 0 })
  }

  const handleTouchStart = (event) => {
    if (event.touches.length === 2) {
      const dx = event.touches[0].clientX - event.touches[1].clientX
      const dy = event.touches[0].clientY - event.touches[1].clientY
      setPinchStart({
        distance: Math.hypot(dx, dy),
        scale: previewScale
      })
    } else if (event.touches.length === 1) {
      setTouchStartX(event.touches[0].clientX)
      if (previewScale > 1) {
        setIsDragging(true)
        setDragStart({
          x: event.touches[0].clientX - previewOffset.x,
          y: event.touches[0].clientY - previewOffset.y
        })
      }
    }
  }

  const handleTouchMove = (event) => {
    if (event.touches.length === 2 && pinchStart) {
      event.preventDefault()
      const dx = event.touches[0].clientX - event.touches[1].clientX
      const dy = event.touches[0].clientY - event.touches[1].clientY
      const distance = Math.hypot(dx, dy)
      const scale = Math.min(3, Math.max(1, (distance / pinchStart.distance) * pinchStart.scale))
      setPreviewScale(Number(scale.toFixed(2)))
      if (scale <= 1.02) {
        setPreviewOffset({ x: 0, y: 0 })
      }
      return
    }
    if (event.touches.length === 1 && isDragging && dragStart) {
      event.preventDefault()
      const nextX = event.touches[0].clientX - dragStart.x
      const nextY = event.touches[0].clientY - dragStart.y
      setPreviewOffset({ x: nextX, y: nextY })
    }
  }

  const handleTouchEnd = (event) => {
    setPinchStart(null)
    setIsDragging(false)
    setDragStart(null)
    if (touchStartX === null) return
    const threshold = 60
    if (previewScale > 1) {
      setTouchStartX(null)
      return
    }
    const deltaX = touchStartX - (event?.changedTouches?.[0]?.clientX ?? touchStartX)
    if (deltaX > threshold) {
      goNext()
    } else if (deltaX < -threshold) {
      goPrev()
    }
    setTouchStartX(null)
  }

  const handleMouseDown = (event) => {
    if (previewScale <= 1) return
    setIsDragging(true)
    setDragStart({
      x: event.clientX - previewOffset.x,
      y: event.clientY - previewOffset.y
    })
  }

  const handleMouseMove = (event) => {
    if (!isDragging || !dragStart) return
    const nextX = event.clientX - dragStart.x
    const nextY = event.clientY - dragStart.y
    setPreviewOffset({ x: nextX, y: nextY })
  }

  const handleMouseUp = () => {
    setIsDragging(false)
    setDragStart(null)
  }

  useEffect(() => {
    if (!imagePreviewVisible || !autoPlay || previewImages.length <= 1) return
    const timer = setInterval(() => {
      if (previewScale <= 1) {
        goNext()
      }
    }, 3000)
    return () => clearInterval(timer)
  }, [imagePreviewVisible, autoPlay, previewImages.length, previewScale])

  const toggleExportField = (field) => {
    setExportFields((prev) => {
      if (prev.includes(field)) {
        return prev.filter((item) => item !== field)
      }
      return [...prev, field]
    })
  }

  return (
    <div className={`page stock-page ${isDesktop ? 'desktop' : ''} ${activeSection ? 'section-active' : ''}`}>
      {/* 顶部子导航 */}
      <div className="stock-subnav">
        <button
          className={`stock-subnav-item ${!activeSection ? 'is-active' : ''}`}
          onClick={() => setActiveSection('')}
        >
          <span className="subnav-icon">📦</span>
          <span className="subnav-text">库存总览</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'new' ? 'is-active' : ''}`}
          onClick={openNewProductPage}
        >
          <span className="subnav-icon">➕</span>
          <span className="subnav-text">新建商品</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'inbound' ? 'is-active' : ''}`}
          onClick={openInboundPage}
        >
          <span className="subnav-icon">📥</span>
          <span className="subnav-text">入库已有</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'outbound' ? 'is-active' : ''}`}
          onClick={openOutboundPage}
        >
          <span className="subnav-icon">📤</span>
          <span className="subnav-text">出库选择</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'adjust' ? 'is-active' : ''}`}
          onClick={openAdjustPage}
        >
          <span className="subnav-icon">🔄</span>
          <span className="subnav-text">库存调整</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'location' ? 'is-active' : ''}`}
          onClick={openLocationPage}
        >
          <span className="subnav-icon">📍</span>
          <span className="subnav-text">库位更新</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'inbound-records' ? 'is-active' : ''}`}
            onClick={openInboundListPage}
          >
          <span className="subnav-icon">📋</span>
          <span className="subnav-text">入库列表</span>
        </button>
        <button
          className={`stock-subnav-item ${activeSection === 'outbound-records' ? 'is-active' : ''}`}
            onClick={openOutboundListPage}
          >
          <span className="subnav-icon">📄</span>
          <span className="subnav-text">出库列表</span>
        </button>
        </div>

      {/* 默认主视图：库存总览 */}
      {!activeSection && (
        <div className="stock-overview">
          <div className="page-header">
            <SearchBar
              placeholder="搜索商品名称/货号"
              value={keyword}
              onChange={setKeyword}
              onClear={() => setKeyword('')}
            />
      </div>
          {loading && (
            <div className="skeleton-list">
              {[...Array(8)].map((_, i) => (
                <div key={i} className="skeleton-card">
                  <div className="skeleton-block" style={{ height: 160 }} />
                  <div className="skeleton-line" />
                  <div className="skeleton-line short" />
                </div>
              ))}
            </div>
          )}
          {!loading && products.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">📦</div>
              <div className="empty-text">暂无商品</div>
            </div>
          )}
          {!loading && products.length > 0 && (
            <div className="product-grid">
              {groupedProducts.map((group) => {
                const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
                const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
                const totalStock = group.items.reduce((sum, item) => sum + (item.stock_quantity || 0), 0)
                return (
                  <div key={group.key} className="product-card">
                    <div className="product-thumb">
                      {imageSrc ? (
                        <SmartImage src={imageSrc} alt={group.name} />
                      ) : (
                        <div className="product-placeholder">暂无图片</div>
                      )}
                    </div>
                    <div className="product-meta">
                      <div className="product-title">{group.name}</div>
                      <div className="product-sub">货号：{group.productCode || '-'}</div>
                      {group.items.length > 1 && (
                        <div className="product-sub">共{group.items.length}个规格</div>
                      )}
                    </div>
                    <div className="product-foot">
                      <div className="product-stock">
                        库存：<span className="stat-value">{totalStock}</span>
                      </div>
                      <div className="product-price">{formatCurrency(group.items[0]?.price || 0)}</div>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      )}

      {activeSection === 'new' && (
        <div className="new-product-page">
          <div className="new-product-header">
            <div className="page-title">新建商品</div>
            <Button size="small" onClick={() => setActiveSection('')}>返回</Button>
          </div>

          <div className="new-product-content">
            {/* 左侧：图片上传 */}
            <div className="new-product-left">
              <div className="image-upload-label">商品图片</div>
              <div
                className={`image-upload-zone ${isImageDragging ? 'dragging' : ''}`}
                onDragOver={handleImageDragOver}
                onDragLeave={handleImageDragLeave}
                onDrop={handleImageDrop}
                onClick={openImageUploadPopup}
              >
                {imagePreview ? (
                  <img src={imagePreview} alt="预览" className="image-preview-img" />
                ) : (
                  <div className="image-upload-placeholder">
                    <div className="upload-icon">📷</div>
                    <div className="upload-text">将图片拖到这里，或点击添加图片</div>
                  </div>
                )}
              </div>
            </div>

            {/* 右侧：表单 */}
            <div className="new-product-right">
              <div className="new-product-form">
                <div className="form-field">
                  <label className="field-label required">品名</label>
              <Input
                    placeholder="请输入商品名称"
                value={newProductName}
                onChange={(value) => {
                  setNewProductName(value)
                  setNewProductCode(deriveProductCode(value))
                }}
              />
                </div>

                <div className="form-field">
                  <label className="field-label">货号</label>
              <Input
                    placeholder="自动生成"
                value={newProductCode}
                readOnly
                    style={{ background: '#f5f5f5' }}
                  />
                </div>

                <div className="form-field">
                  <div className="field-row">
                    <label className="field-label">
                      <input
                        type="checkbox"
                        checked={hasMultipleSpecs}
                        onChange={(e) => handleToggleMultipleSpecs(e.target.checked)}
                      />
                      <span style={{ marginLeft: 6 }}>多规格</span>
                    </label>
                    {hasMultipleSpecs && (
                      <Button size="mini" color="primary" onClick={openSpecManagement}>
                        管理规格 ({multipleSpecs.length})
                      </Button>
                    )}
                  </div>
                  {!hasMultipleSpecs && (
              <Input
                      placeholder="单一规格名称（可选）"
                value={newProductSpec}
                onChange={setNewProductSpec}
              />
                  )}
                  {hasMultipleSpecs && (
                    <div className="spec-summary">
                      {multipleSpecs.length === 0 ? '未设置规格' : multipleSpecs.map(spec => spec.name || '未命名').join('、')}
                    </div>
                  )}
                </div>

                <div className="form-field">
                  <label className="field-label">单位</label>
              <Input
                    value="pcs"
                    readOnly
                    style={{ background: '#f5f5f5' }}
                  />
                </div>

                <div className="form-field">
                  <div className="sample-toggle-row">
                    <label className="field-label" style={{ margin: 0 }}>
                      <input
                        type="checkbox"
                        checked={newProductIsSample}
                        onChange={(e) => {
                          setNewProductIsSample(e.target.checked)
                          if (e.target.checked) {
                            setNewProductPrice('0')
                          }
                        }}
                      />
                      <span style={{ marginLeft: 6 }}>标记为样品</span>
                    </label>
                    {newProductIsSample && (
                      <span className="sample-badge">🏷️ 样品</span>
                    )}
                  </div>
                  {newProductIsSample && (
                    <div className="field-hint" style={{ color: '#ff8c00' }}>
                      ⚠️ 样品不参与销售，将自动设置为不上架
                    </div>
                  )}
                </div>

                {!hasMultipleSpecs && (
                  <>
                    <div className="form-row">
                      <div className="form-field">
                        <label className="field-label">售价</label>
                        <Input
                          placeholder="0.00"
                          type="number"
                value={newProductPrice}
                onChange={setNewProductPrice}
              />
                      </div>
                      <div className="form-field">
                        <label className="field-label">初始数量</label>
              <Input
                          placeholder="0"
                          type="number"
                value={newProductQuantity}
                onChange={setNewProductQuantity}
              />
                      </div>
                    </div>

                    <div className="form-row">
                      <div className="form-field">
                        <label className="field-label">库位</label>
                        <div className="location-input-row">
                          <select
                            className="location-select"
                            value={newProductLocation}
                            onChange={(e) => setNewProductLocation(e.target.value)}
                          >
                            <option value="">请选择库位</option>
                            {LOCATION_CONFIG.map((config) => (
                              <optgroup key={config.area} label={config.name}>
                                {config.slots.map((slot) => (
                                  <option key={slot} value={slot}>{slot}</option>
                                ))}
                              </optgroup>
                            ))}
                          </select>
                          <Button
                            size="small"
                            color="primary"
                            onClick={() => openLocationPicker('newProduct')}
                          >
                            📍
                          </Button>
                        </div>
                      </div>
                      <div className="form-field">
                        <label className="field-label">生产日期</label>
              <Input
                type="date"
                value={newProductProdDate}
                onChange={setNewProductProdDate}
              />
                      </div>
                    </div>

                    <div className="form-field">
                      <label className="field-label">保质期（天）</label>
              <Input
                        placeholder="如：365"
                        type="number"
                value={newProductShelfLife}
                onChange={setNewProductShelfLife}
              />
                    </div>
                  </>
                )}

                <div className="form-field">
                  <label className="field-label">备注</label>
              <Input
                    placeholder="商品备注信息"
                value={newProductNote}
                onChange={setNewProductNote}
              />
            </div>

                <div className="form-actions">
                  <Button
                    block
                    color="primary"
                    size="large"
                    loading={newProductSubmitting}
                    onClick={handleNewProduct}
                  >
                    确认新建
                  </Button>
                  <Button
                    block
                    fill="outline"
                    size="large"
                    onClick={() => setActiveSection('')}
                  >
                    继续创建
            </Button>
          </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 图片上传弹窗 */}
      <Popup
        visible={imagePopupVisible}
        onMaskClick={() => setImagePopupVisible(false)}
        bodyStyle={{ borderTopLeftRadius: 20, borderTopRightRadius: 20, minHeight: '50vh' }}
      >
        <div className="image-upload-popup">
          <div className="popup-header">
            <div className="popup-title">图片管理</div>
            <button onClick={() => setImagePopupVisible(false)}>×</button>
          </div>
          <div
            className={`image-drop-zone ${isImageDragging ? 'dragging' : ''}`}
            onDragOver={handleImageDragOver}
            onDragLeave={handleImageDragLeave}
            onDrop={handleImageDrop}
          >
            {imagePreview ? (
              <div className="image-preview-container">
                <img src={imagePreview} alt="预览" />
                <Button
                  color="danger"
                  size="small"
                  onClick={(e) => {
                    e.stopPropagation()
                    setNewProductImage(null)
                    setImagePreview(null)
                  }}
                >
                  删除图片
                </Button>
              </div>
            ) : (
              <div className="drop-zone-placeholder">
                <div className="drop-icon">📷</div>
                <div className="drop-text">将图片拖到这里</div>
                <div className="drop-subtext">或点击下方按钮选择图片</div>
              </div>
            )}
          </div>
          <div className="popup-footer">
            <input
              type="file"
              id="image-upload-input"
              accept="image/*"
              style={{ display: 'none' }}
              onChange={handleImageInputChange}
            />
            <Button
              block
              color="primary"
              onClick={() => document.getElementById('image-upload-input')?.click()}
            >
              选择图片
            </Button>
          </div>
        </div>
      </Popup>

      {/* 多规格管理弹窗 */}
      <Popup
        visible={specPopupVisible}
        onMaskClick={() => setSpecPopupVisible(false)}
        bodyStyle={{ borderTopLeftRadius: 20, borderTopRightRadius: 20, minHeight: '60vh' }}
      >
        <div className="spec-management-popup">
          <div className="popup-header">
            <div className="popup-title">📦 多规格</div>
            <button onClick={() => setSpecPopupVisible(false)}>×</button>
          </div>
          
          <div className="spec-toolbar">
            <Button size="small" color="primary" onClick={handleAddSpec}>
              ➕ 添加
            </Button>
            <Button size="small" fill="outline">
              🗑️ 批量删除
            </Button>
            <Button size="small" fill="outline">
              ↕️ 调整顺序
            </Button>
            <Button size="small" fill="outline">
              🔍 查找
            </Button>
            <Button size="small" fill="outline">
              ⋯ 更多
            </Button>
          </div>

          <div className="spec-table">
            <div className="spec-table-header">
              <div className="spec-col-num">序号</div>
              <div className="spec-col-name">规格名</div>
              <div className="spec-col-products">关联子商品</div>
            </div>
            <div className="spec-table-body">
              {multipleSpecs.length === 0 ? (
                <div className="spec-empty">暂无规格，点击"添加"创建</div>
              ) : (
                multipleSpecs.map((spec, index) => (
                  <div key={spec.id} className="spec-row">
                    <div className="spec-col-num">{index + 1}</div>
                    <div className="spec-col-name">
                      <Input
                        placeholder="规格名称"
                        value={spec.name}
                        onChange={(value) => handleSpecNameChange(spec.id, value)}
                      />
                    </div>
                    <div className="spec-col-products">
                      {spec.relatedProducts.length === 0 ? '共0个子商品' : `共${spec.relatedProducts.length}个子商品`}
                    </div>
                    <button
                      className="spec-delete-btn"
                      onClick={() => handleRemoveSpec(spec.id)}
                    >
                      ×
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="popup-footer">
            <Button
              block
              color="primary"
              onClick={() => setSpecPopupVisible(false)}
            >
              确定 (F1)
            </Button>
            <Button
              block
              fill="outline"
              onClick={() => setSpecPopupVisible(false)}
            >
              取消
            </Button>
          </div>
        </div>
      </Popup>

      {activeSection === 'inbound' && (
        <div className="inbound-page">
            {!inboundProduct && (
              <>
              <div className="inbound-search-section">
                <SearchBar
                  placeholder="🔍 搜索商品名称/货号"
                  value={inboundKeyword}
                  onChange={setInboundKeyword}
                  onClear={() => setInboundKeyword('')}
                />
              </div>
              
              {inboundLoading && (
                <div className="inbound-grid">
                  {[...Array(6)].map((_, i) => (
                    <div key={i} className="inbound-skeleton">
                      <div className="skeleton-block" style={{ height: 140 }} />
                      <div className="skeleton-line" />
                      <div className="skeleton-line short" />
                    </div>
                  ))}
                </div>
              )}
              
                {!inboundLoading && inboundList.length === 0 && (
                <div className="empty-state">
                  <div className="empty-icon">📦</div>
                  <div className="empty-text">未找到商品</div>
                  <div className="empty-hint">试试搜索其他关键词</div>
                </div>
              )}
              
                {!inboundLoading && inboundList.length > 0 && (
                <div className="inbound-grid">
                    {groupedInboundList.map((group) => {
                      const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
                      const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
                      const hasMultiple = group.items.length > 1
                    const totalStock = group.items.reduce((sum, item) => sum + (item.stock_quantity || 0), 0)
                      return (
                        <button
                          key={group.key}
                          type="button"
                        className="inbound-product-card"
                          onClick={() => (hasMultiple ? openInboundSpecPicker(group) : setInboundProduct(group.items[0]))}
                        >
                        <div className="inbound-card-thumb">
                            {imageSrc ? (
                              <SmartImage src={imageSrc} alt={group.name} />
                            ) : (
                            <div className="product-placeholder">📷</div>
                          )}
                          {hasMultiple && (
                            <div className="inbound-multi-badge">多规格</div>
                            )}
                          </div>
                        <div className="inbound-card-body">
                          <div className="inbound-card-title">{group.name}</div>
                          <div className="inbound-card-code">货号：{group.productCode || '-'}</div>
                          <div className="inbound-card-stock">
                            <span className="stock-label">库存</span>
                            <span className="stock-value">{totalStock}</span>
                            </div>
                          </div>
                        <div className="inbound-card-action">
                          <span className="action-icon">📥</span>
                          <span className="action-text">入库</span>
                        </div>
                        </button>
                      )
                    })}
                  </div>
                )}
              </>
            )}
          
            {inboundProduct && (
            <div className="inbound-form-section">
              <div className="inbound-product-info">
                <div className="inbound-info-thumb">
                  {resolveImageUrl(inboundProduct.image_url || inboundProduct.image) ? (
                    <SmartImage 
                      src={resolveImageUrl(inboundProduct.image_url || inboundProduct.image)} 
                      alt={inboundProduct.name} 
                    />
                  ) : (
                    <div className="product-placeholder">📷</div>
                  )}
                </div>
                <div className="inbound-info-text">
                  <div className="inbound-info-name">{inboundProduct.name}</div>
                  <div className="inbound-info-code">货号：{inboundProduct.product_code || '-'}</div>
                  <div className="inbound-info-stock">当前库存：{inboundProduct.stock_quantity || 0}</div>
                </div>
                <Button size="small" fill="outline" onClick={() => setInboundProduct(null)}>
                  更换
                </Button>
              </div>

              <div className="inbound-form">
                <div className="form-field">
                  <label className="field-label required">入库数量</label>
                  <Input 
                    placeholder="请输入入库数量" 
                    type="number"
                    value={inboundQty} 
                    onChange={setInboundQty}
                    style={{ fontSize: '16px' }}
                  />
                </div>

                <div className="form-field">
                  <label className="field-label">规格</label>
                  <Input 
                    placeholder="规格名称（可选）" 
                    value={inboundSpec} 
                    onChange={setInboundSpec} 
                  />
                </div>

                <div className="form-field">
                  <label className="field-label">关联采购项（可选）</label>
                  {inboundOpenItemsLoading ? (
                    <span className="muted">加载中…</span>
                  ) : (
                    <select
                      className="inbound-purchase-select"
                      value={inboundPurchaseItemId}
                      onChange={(e) => setInboundPurchaseItemId(e.target.value)}
                    >
                      <option value="">不关联</option>
                      {inboundOpenItems.map((it) => (
                        <option key={it.id} value={it.id}>
                          {it.purchase_number} · {it.product_name}{it.specification ? ` ${it.specification}` : ''} 缺{it.shortage_qty}
                        </option>
                      ))}
                    </select>
                  )}
                  {inboundOpenItems.length === 0 && !inboundOpenItemsLoading && inboundProduct && (
                    <span className="muted" style={{ fontSize: 12 }}>暂无未收齐的采购项</span>
                  )}
                </div>

                <div className="form-row">
                  <div className="form-field">
                    <label className="field-label">生产日期</label>
                    <Input 
                      type="date" 
                      value={inboundProdDate} 
                      onChange={setInboundProdDate} 
                    />
                  </div>
                  <div className="form-field">
                    <label className="field-label">保质期（天）</label>
                    <Input 
                      placeholder="如：365" 
                      type="number"
                      value={inboundShelfLife} 
                      onChange={setInboundShelfLife} 
                    />
                  </div>
                </div>

                <div className="form-field">
                  <label className="field-label">库位</label>
                  <div className="location-input-row">
                    <Input 
                      placeholder="选择或输入库位" 
                      value={inboundLocation}
                      onChange={setInboundLocation}
                      style={{ flex: 1 }}
                    />
                    <Button 
                      color="primary"
                      onClick={() => openLocationPicker('inbound')}
                    >
                      📍 选择
                    </Button>
                </div>
                </div>

                <div className="form-field">
                  <label className="field-label">备注</label>
                  <Input 
                    placeholder="入库备注信息" 
                    value={inboundNote} 
                    onChange={setInboundNote} 
                  />
                </div>

                <div className="form-actions">
                  <Button 
                    block 
                    color="primary" 
                    size="large"
                    loading={submitting} 
                    onClick={handleInboundSubmit}
                  >
                    ✓ 确认入库
                </Button>
                </div>
              </div>
            </div>
            )}
          </div>
      )}

      <Popup
        visible={inboundSpecPopupOpen}
        onMaskClick={() => setInboundSpecPopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">选择规格</div>
          <div className="muted">{inboundSpecTitle}</div>
          <div className="spec-list">
            {inboundSpecOptions.map((item) => (
              <button
                key={item.id || item.product_code || item.name}
                type="button"
                className="spec-item"
                onClick={() => {
                  setInboundProduct(item)
                  setInboundSpec(item.specification || '')
                  setInboundSpecPopupOpen(false)
                }}
              >
                <div>
                  <div className="spec-item-title">{item.specification || '标准规格'}</div>
                  <div className="spec-item-meta">
                    货号：{item.product_code || '-'} | 库存：{item.stock_quantity ?? '-'}
                  </div>
                </div>
                <div className="spec-item-price">{formatCurrency(item.price)}</div>
              </button>
            ))}
          </div>
        </div>
      </Popup>

      {activeSection === 'outbound' && (
        <div className="outbound-page">
          {productionOutboundHint && (
            <Card className="card production-outbound-hint">
              <div className="production-outbound-hint-title">📦 为生产单 {productionOutboundHint.purchaseNumber} 做出库</div>
              <p className="production-outbound-hint-desc">请在下方向下滚动，在「出库选择」中按本单物料逐项选择商品、填写出库数量并提交，即可<strong>扣减库存</strong>。</p>
              {(productionOutboundHint.items?.length > 0) && (
                <div className="production-outbound-hint-items">
                  本单物料：{productionOutboundHint.items.map((it) => `${it.product_name}${it.specification ? ` ${it.specification}` : ''} ×${it.received_qty ?? it.required_qty}`).join('；')}
                </div>
              )}
              <Button size="mini" fill="outline" onClick={() => setProductionOutboundHint(null)}>关闭提示</Button>
            </Card>
          )}
          {!outboundProduct && (
            <>
              <div className="outbound-search-section">
              <SearchBar
                  placeholder="🔍 搜索商品名称/货号"
                value={outboundKeyword}
                onChange={setOutboundKeyword}
                onClear={() => setOutboundKeyword('')}
              />
              </div>
              
              {outboundLoading && (
                <div className="outbound-grid">
                  {[...Array(6)].map((_, i) => (
                    <div key={i} className="outbound-skeleton">
                      <div className="skeleton-block" style={{ height: 140 }} />
                      <div className="skeleton-line" />
                      <div className="skeleton-line short" />
                    </div>
                  ))}
                </div>
              )}
              
              {!outboundLoading && outboundList.length === 0 && (
                <div className="empty-state">
                  <div className="empty-icon">📦</div>
                  <div className="empty-text">未找到商品</div>
                  <div className="empty-hint">试试搜索其他关键词</div>
                </div>
              )}
              
              {!outboundLoading && outboundList.length > 0 && (
                <div className="outbound-grid">
              {groupedOutboundList.map((group) => {
                const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
                const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
                const hasMultiple = group.items.length > 1
                    const totalStock = group.items.reduce((sum, item) => sum + (item.stock_quantity || 0), 0)
                    const isLowStock = totalStock <= 5
                return (
                  <button
                    key={group.key}
                    type="button"
                        className={`outbound-product-card ${isLowStock ? 'low-stock' : ''}`}
                    onClick={() => (hasMultiple ? openOutboundSpecPicker(group) : setOutboundProduct(group.items[0]))}
                  >
                        <div className="outbound-card-thumb">
                      {imageSrc ? (
                        <SmartImage src={imageSrc} alt={group.name} />
                      ) : (
                            <div className="product-placeholder">📷</div>
                          )}
                          {hasMultiple && (
                            <div className="outbound-multi-badge">多规格</div>
                          )}
                          {isLowStock && (
                            <div className="outbound-warning-badge">⚠️ 低库存</div>
                      )}
                    </div>
                        <div className="outbound-card-body">
                          <div className="outbound-card-title">{group.name}</div>
                          <div className="outbound-card-code">货号：{group.productCode || '-'}</div>
                          <div className="outbound-card-stock">
                            <span className="stock-label">可出库</span>
                            <span className={`stock-value ${isLowStock ? 'warning' : ''}`}>{totalStock}</span>
                      </div>
                    </div>
                        <div className="outbound-card-action">
                          <span className="action-icon">📤</span>
                          <span className="action-text">出库</span>
                        </div>
                  </button>
                )
              })}
                </div>
              )}
            </>
          )}
          
          {outboundProduct && (
            <div className="outbound-form-section">
              <div className="outbound-product-info">
                <div className="outbound-info-thumb">
                  {resolveImageUrl(outboundProduct.image_url || outboundProduct.image) ? (
                    <SmartImage 
                      src={resolveImageUrl(outboundProduct.image_url || outboundProduct.image)} 
                      alt={outboundProduct.name} 
                    />
                  ) : (
                    <div className="product-placeholder">📷</div>
                  )}
              </div>
                <div className="outbound-info-text">
                  <div className="outbound-info-name">{outboundProduct.name}</div>
                  <div className="outbound-info-code">货号：{outboundProduct.product_code || '-'}</div>
                  <div className="outbound-info-stock">
                    可出库：{outboundProduct.stock_quantity || 0}
                    {(outboundProduct.stock_quantity || 0) <= 5 && (
                      <span className="warning-text"> ⚠️</span>
                    )}
                  </div>
                </div>
                <Button size="small" fill="outline" onClick={() => setOutboundProduct(null)}>
                  更换
                </Button>
              </div>

              <div className="outbound-form">
                <div className="form-field">
                  <label className="field-label required">出库数量</label>
                  <Input 
                    placeholder="请输入出库数量" 
                    type="number"
                    value={outboundQty} 
                    onChange={setOutboundQty}
                    style={{ fontSize: '16px' }}
                  />
                  {outboundProduct.stock_quantity && (
                    <div className="field-hint">
                      最大可出库：{outboundProduct.stock_quantity}
                    </div>
                  )}
                </div>

                <div className="form-field">
                  <label className="field-label">规格</label>
                  <Input 
                    placeholder="规格名称（可选）" 
                    value={outboundSpec} 
                    onChange={setOutboundSpec} 
                  />
                </div>

                <div className="form-row">
                  <div className="form-field">
                    <label className="field-label">生产日期</label>
                    <Input 
                      type="date" 
                      value={outboundProdDate} 
                      onChange={setOutboundProdDate} 
                    />
                  </div>
                  <div className="form-field">
                    <label className="field-label">保质期（天）</label>
                    <Input 
                      placeholder="如：365" 
                      type="number"
                      value={outboundShelfLife} 
                      onChange={setOutboundShelfLife} 
                    />
                  </div>
                </div>

                <div className="form-field">
                  <label className="field-label">库位</label>
                  <div className="location-input-row">
                    <Input 
                      placeholder="选择或输入库位" 
                    value={outboundLocation}
                      onChange={setOutboundLocation}
                      style={{ flex: 1 }}
                    />
                    <Button 
                      color="primary"
                      onClick={() => openLocationPicker('outbound')}
                    >
                      📍 选择
                    </Button>
              </div>
                </div>

                <div className="form-field">
                  <label className="field-label">备注</label>
                  <Input 
                    placeholder="出库备注信息" 
                    value={outboundNote} 
                    onChange={setOutboundNote} 
                  />
                </div>

                <div className="form-actions">
                  <Button 
                    block 
                    color="danger" 
                    size="large"
                    loading={submitting} 
                    onClick={handleOutboundSubmit}
                  >
                    ✓ 确认出库
              </Button>
                </div>
              </div>
            </div>
          )}
          </div>
      )}

      <Popup
        visible={outboundSpecPopupOpen}
        onMaskClick={() => setOutboundSpecPopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">选择规格</div>
          <div className="muted">{outboundSpecTitle}</div>
          <div className="spec-list">
            {outboundSpecOptions.map((item) => (
              <button
                key={item.id || item.product_code || item.name}
                type="button"
                className="spec-item"
                onClick={() => {
                  setOutboundProduct(item)
                  setOutboundSpec(item.specification || '')
                  setOutboundSpecPopupOpen(false)
                }}
              >
                <div>
                  <div className="spec-item-title">{item.specification || '标准规格'}</div>
                  <div className="spec-item-meta">
                    货号：{item.product_code || '-'} | 库存：{item.stock_quantity ?? '-'}
                  </div>
                </div>
                <div className="spec-item-price">{formatCurrency(item.price)}</div>
              </button>
            ))}
          </div>
        </div>
      </Popup>

      {activeSection === 'adjust' && (
        <div className="adjust-page">
          {!adjustProduct && (
            <>
              <div className="adjust-search-section">
                <SearchBar
                  placeholder="🔍 搜索商品名称/货号"
                  value={adjustKeyword}
                  onChange={setAdjustKeyword}
                  onClear={() => setAdjustKeyword('')}
                />
              </div>

              {adjustLoading && (
                <div className="adjust-grid">
                  {[...Array(6)].map((_, i) => (
                    <div key={i} className="adjust-skeleton">
                      <div className="skeleton-block" style={{ height: 140 }} />
                      <div className="skeleton-line" />
                      <div className="skeleton-line short" />
                    </div>
                  ))}
                </div>
              )}

              {!adjustLoading && groupedAdjustList.length === 0 && (
                <div className="empty-state">
                  <div className="empty-icon">🔄</div>
                  <div className="empty-text">未找到商品</div>
                  <div className="empty-hint">试试搜索其他关键词</div>
                </div>
              )}

              {!adjustLoading && groupedAdjustList.length > 0 && (
                <div className="adjust-grid">
                  {groupedAdjustList.map((group) => {
                    const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
                    const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
                    const hasMultiple = group.items.length > 1
                    const totalStock = group.items.reduce((sum, item) => sum + (item.stock_quantity || 0), 0)
                    return (
                      <button
                        key={group.key}
                        type="button"
                        className="adjust-product-card"
                        onClick={() => (hasMultiple ? openAdjustSpecPicker(group) : setAdjustProduct(group.items[0]))}
                      >
                        <div className="adjust-card-thumb">
                          {imageSrc ? (
                            <SmartImage src={imageSrc} alt={group.name} />
                          ) : (
                            <div className="product-placeholder">📷</div>
                          )}
                          {hasMultiple && (
                            <div className="adjust-multi-badge">多规格</div>
                          )}
                        </div>
                        <div className="adjust-card-body">
                          <div className="adjust-card-title">{group.name}</div>
                          <div className="adjust-card-code">货号：{group.productCode || '-'}</div>
                          <div className="adjust-card-stock">
                            <span className="stock-label">库存</span>
                            <span className="stock-value">{totalStock}</span>
                          </div>
                        </div>
                        <div className="adjust-card-action">
                          <span className="action-icon">🔄</span>
                          <span className="action-text">调整</span>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </>
          )}

          {adjustProduct && (
            <div className="adjust-form-section">
              <div className="adjust-product-info">
                <div className="adjust-info-thumb">
                  {resolveImageUrl(adjustProduct.image_url || adjustProduct.image) ? (
                    <SmartImage
                      src={resolveImageUrl(adjustProduct.image_url || adjustProduct.image)}
                      alt={adjustProduct.name}
                    />
                  ) : (
                    <div className="product-placeholder">📷</div>
                  )}
                </div>
                <div className="adjust-info-text">
                  <div className="adjust-info-name">{adjustProduct.name}</div>
                  <div className="adjust-info-code">货号：{adjustProduct.product_code || '-'}</div>
                  <div className="adjust-info-stock">当前库存：{adjustProduct.stock_quantity || 0}</div>
                </div>
                <Button size="small" fill="outline" onClick={() => setAdjustProduct(null)}>
                  更换
                </Button>
              </div>

              <div className="adjust-form">
                <div className="form-field">
                  <label className="field-label required">调整后库存</label>
                  <Input
                    placeholder={`请输入目标库存数量（当前：${adjustProduct.stock_quantity ?? 0}）`}
                    type="number"
                    value={adjustTarget}
                    onChange={setAdjustTarget}
                    style={{ fontSize: '16px' }}
                  />
                  <div className="field-hint">
                    当前库存：{adjustProduct.stock_quantity ?? 0}，输入调整后的目标数量
                  </div>
                </div>

                <div className="form-field">
                  <label className="field-label">库位</label>
                  <div className="location-input-row">
                    <Input
                      placeholder="选择或输入库位"
                      value={adjustLocation}
                      onChange={setAdjustLocation}
                      style={{ flex: 1 }}
                    />
                    <Button
                      color="primary"
                      onClick={() => openLocationPicker('adjust')}
                    >
                      📍 选择
                    </Button>
                  </div>
                </div>

                <div className="form-field">
                  <label className="field-label">调整原因</label>
                  <Input
                    placeholder="请输入调整原因（可选）"
                    value={adjustReason}
                    onChange={setAdjustReason}
                  />
                </div>

                <div className="form-actions">
                  <Button
                    block
                    color="primary"
                    size="large"
                    loading={submitting}
                    onClick={handleAdjustSubmit}
                  >
                    ✓ 确认调整
                  </Button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {activeSection === 'location' && (
        <div className="location-page">
          {!locationProduct && (
            <>
              <div className="location-search-section">
                <SearchBar
                  placeholder="🔍 搜索商品名称/货号"
                  value={locationKeyword}
                  onChange={setLocationKeyword}
                  onClear={() => setLocationKeyword('')}
                />
              </div>
              
              {locationLoading && (
                <div className="location-grid">
                  {[...Array(6)].map((_, i) => (
                    <div key={i} className="location-skeleton">
                      <div className="skeleton-block" style={{ height: 140 }} />
                      <div className="skeleton-line" />
                      <div className="skeleton-line short" />
                    </div>
                  ))}
                </div>
              )}
              
              {!locationLoading && groupedLocationList.length === 0 && (
                <div className="empty-state">
                  <div className="empty-icon">📍</div>
                  <div className="empty-text">未找到商品</div>
                  <div className="empty-hint">试试搜索其他关键词</div>
                </div>
              )}
              
              {!locationLoading && groupedLocationList.length > 0 && (
                <div className="location-grid">
                  {groupedLocationList.map((group) => {
                    const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
                    const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
                    const hasMultiple = group.items.length > 1
                    const currentLocation = group.items[0]?.storage_location
                    const hasLocation = currentLocation && currentLocation !== '-'
                    return (
                      <button
                        key={group.key}
                        type="button"
                        className={`location-product-card ${!hasLocation ? 'no-location' : ''}`}
                        onClick={() => (hasMultiple ? openLocationSpecPicker(group) : setLocationProduct(group.items[0]))}
                      >
                        <div className="location-card-thumb">
                          {imageSrc ? (
                            <SmartImage src={imageSrc} alt={group.name} />
                          ) : (
                            <div className="product-placeholder">📷</div>
                          )}
                          {hasMultiple && (
                            <div className="location-multi-badge">多规格</div>
                          )}
                          {!hasLocation && (
                            <div className="location-warning-badge">⚠️ 未设置</div>
                          )}
                        </div>
                        <div className="location-card-body">
                          <div className="location-card-title">{group.name}</div>
                          <div className="location-card-code">货号：{group.productCode || '-'}</div>
                          <div className="location-card-position">
                            <span className="position-icon">📍</span>
                            <span className={`position-text ${!hasLocation ? 'empty' : ''}`}>
                              {hasLocation ? currentLocation : '未设置库位'}
                            </span>
                          </div>
                        </div>
                        <div className="location-card-action">
                          <span className="action-icon">📝</span>
                          <span className="action-text">更新库位</span>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </>
          )}
          
          {locationProduct && (
            <div className="location-form-section">
              <div className="location-product-info">
                <div className="location-info-thumb">
                  {resolveImageUrl(locationProduct.image_url || locationProduct.image) ? (
                    <SmartImage 
                      src={resolveImageUrl(locationProduct.image_url || locationProduct.image)} 
                      alt={locationProduct.name} 
                    />
                  ) : (
                    <div className="product-placeholder">📷</div>
                  )}
                </div>
                <div className="location-info-text">
                  <div className="location-info-name">{locationProduct.name}</div>
                  <div className="location-info-code">货号：{locationProduct.product_code || '-'}</div>
                  <div className="location-info-current">
                    <span className="current-label">当前库位：</span>
                    <span className={`current-value ${!locationProduct.storage_location || locationProduct.storage_location === '-' ? 'empty' : ''}`}>
                      {locationProduct.storage_location || '未设置'}
                    </span>
                  </div>
                </div>
                <Button size="small" fill="outline" onClick={() => setLocationProduct(null)}>
                  更换
                </Button>
              </div>

              <div className="location-form">
                <div className="form-field">
                  <label className="field-label required">新库位</label>
                  <div className="location-input-row">
                    <Input 
                      placeholder="选择或输入新库位" 
                      value={locationValue} 
                      onChange={setLocationValue}
                      style={{ flex: 1, fontSize: '16px' }}
                    />
                    <Button 
                      color="primary"
                      onClick={() => openLocationPicker('location')}
                    >
                      📍 选择
                    </Button>
                  </div>
                  <div className="field-hint">
                    点击"📍 选择"按钮可视化选择库位
                  </div>
                </div>

                <div className="form-actions">
                  <Button 
                    block 
                    color="warning" 
                    size="large"
                    loading={submitting} 
                    onClick={handleLocationSubmit}
                  >
                    ✓ 确认更新库位
                  </Button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      <Popup
        visible={locationSpecPopupOpen}
        onMaskClick={() => setLocationSpecPopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">选择规格</div>
          <div className="muted">{locationSpecTitle}</div>
          <div className="spec-list">
            {locationSpecOptions.map((item) => (
              <button
                key={item.id || item.product_code || item.name}
                type="button"
                className="spec-item"
                onClick={() => {
                  setLocationProduct(item)
                  setLocationSpecPopupOpen(false)
                }}
              >
                <div>
                  <div className="spec-item-title">{item.specification || '标准规格'}</div>
                  <div className="spec-item-meta">
                    货号：{item.product_code || '-'} | 库存：{item.stock_quantity ?? '-'}
                  </div>
                </div>
                <div className="spec-item-price">{formatCurrency(item.price)}</div>
              </button>
            ))}
          </div>
        </div>
      </Popup>

      <Popup
        visible={adjustSpecPopupOpen}
        onMaskClick={() => setAdjustSpecPopupOpen(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">选择规格</div>
          <div className="muted">{adjustSpecTitle}</div>
          <div className="spec-list">
            {adjustSpecOptions.map((item) => (
              <button
                key={item.id || item.product_code || item.name}
                type="button"
                className="spec-item"
                onClick={() => {
                  setAdjustProduct(item)
                  setAdjustSpecPopupOpen(false)
                }}
              >
                <div>
                  <div className="spec-item-title">{item.specification || '标准规格'}</div>
                  <div className="spec-item-meta">
                    货号：{item.product_code || '-'} | 库存：{item.stock_quantity ?? '-'}
                  </div>
                </div>
                <div className="spec-item-price">{formatCurrency(item.price)}</div>
              </button>
            ))}
          </div>
        </div>
      </Popup>

      {activeSection === 'inboundList' && (
        <Card className="card">
          <div className="section-row">
            <div className="card-title">入库列表</div>
            <Button size="mini" onClick={() => setActiveSection('')}>返回</Button>
          </div>
          <div className="stock-popup">
          <Input
            type="date"
            value={inboundRecordDate}
            onChange={(value) => {
              setInboundRecordDate(value)
              loadInboundRecords(value)
            }}
          />
          {inboundRecordLoading && <div className="empty-state">加载中...</div>}
          {!inboundRecordLoading && inboundRecords.length === 0 && (
            <div className="empty-state">暂无记录</div>
          )}
          {!inboundRecordLoading && inboundRecords.length > 0 && (
            <div className="mobile-move-list">
              {groupMovesByDate(inboundRecords).map(([date, items]) => (
                <div key={date || 'unknown'}>
                  <div className="muted">{date || '未知日期'}</div>
                  {items.map((move) => (
                    <div className="mobile-move-card" key={move.id}>
                      <div className="list-item-title">{move.product_name}</div>
                      <div className="list-item-subtitle">
                        数量：{move.quantity} | 库存：{move.before_stock} → {move.after_stock}
                      </div>
                      {(move.purchase_order_ref || move.purchase_item_display) && (
                        <div className="list-item-purchase-ref">
                          📦 关联采购：{move.purchase_order_ref || ''} {move.purchase_item_display || ''}
                        </div>
                      )}
                      <div className="list-item-subtitle">
                        {formatDateTime(move.created_at)} | {move.created_by_name || move.created_by || '-'}
                      </div>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          )}
          </div>
        </Card>
      )}

      {activeSection === 'outboundList' && (
        <Card className="card">
          <div className="section-row">
            <div className="card-title">出库列表</div>
            <Button size="mini" onClick={() => setActiveSection('')}>返回</Button>
          </div>
          <div className="stock-popup">
          <Input
            type="date"
            value={outboundRecordDate}
            onChange={(value) => {
              setOutboundRecordDate(value)
              loadOutboundRecords(value)
            }}
          />
          {outboundRecordLoading && <div className="empty-state">加载中...</div>}
          {!outboundRecordLoading && outboundRecords.length === 0 && (
            <div className="empty-state">暂无记录</div>
          )}
          {!outboundRecordLoading && outboundRecords.length > 0 && (
            <div className="mobile-move-list">
              {groupMovesByDate(outboundRecords).map(([date, items]) => (
                <div key={date || 'unknown'}>
                  <div className="muted">{date || '未知日期'}</div>
                  {items.map((move) => (
                    <div className="mobile-move-card" key={move.id}>
                      <div className="list-item-title">{move.product_name}</div>
                      <div className="list-item-subtitle">
                        数量：{move.quantity} | 库存：{move.before_stock} → {move.after_stock}
                      </div>
                      <div className="list-item-subtitle">
                        {formatDateTime(move.created_at)} | {move.created_by_name || move.created_by || '-'}
                      </div>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          )}
          </div>
        </Card>
      )}

      <Popup
        visible={detailVisible}
        onMaskClick={closeMoveDetail}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">出入库详情</div>
          {activeMove ? (
            <div className="detail-grid">
              <div className="detail-image clickable" onClick={openImagePreview}>
                {resolveImageUrl(previewImages[0]) ? (
                  <SmartImage src={previewImages[0]} alt={activeMove.product_name} />
                ) : (
                  <div className="product-placeholder">暂无图片</div>
                )}
              </div>
              <div>
                <div className="detail-label">时间</div>
                <div>{formatDateTime(activeMove.created_at)}</div>
              </div>
              <div>
                <div className="detail-label">商品</div>
                <div>{activeMove.product_name}</div>
              </div>
              <div>
                <div className="detail-label">货号</div>
                <div>{activeMove.product_code}</div>
              </div>
              <div>
                <div className="detail-label">类型</div>
                <div>{ACTION_LABELS[activeMove.move_type] || activeMove.move_type}</div>
              </div>
              <div>
                <div className="detail-label">数量</div>
                <div>{activeMove.quantity}</div>
              </div>
              <div>
                <div className="detail-label">库存变化</div>
                <div>{activeMove.before_stock} → {activeMove.after_stock}</div>
              </div>
              <div>
                <div className="detail-label">库位</div>
                <div>{activeMove.location || '-'}</div>
              </div>
              <div>
                <div className="detail-label">备注</div>
                <div>{activeMove.note || '-'}</div>
              </div>
              <div>
                <div className="detail-label">操作人</div>
                <div>{activeMove.created_by_name || activeMove.created_by || '-'}</div>
              </div>
              {(activeMove.purchase_order_ref || activeMove.purchase_item_display) && (
                <div>
                  <div className="detail-label">关联采购</div>
                  <div>{activeMove.purchase_order_ref || ''} {activeMove.purchase_item_display || ''}</div>
                </div>
              )}
            </div>
          ) : (
            <div className="empty-state">未找到记录</div>
          )}
          <Button block onClick={closeMoveDetail}>关闭</Button>
        </div>
      </Popup>

      <Popup
        visible={imagePreviewVisible}
        onMaskClick={closeImagePreview}
        bodyStyle={{ background: 'transparent' }}
      >
        <div className="image-preview">
          {previewUrl && resolveImageUrl(previewUrl) ? (
            <div className="image-preview-body">
              <button className="image-preview-btn" onClick={goPrev} aria-label="prev">
                ‹
              </button>
              <div className="image-preview-stage">
                <img
                  src={resolveImageUrl(previewUrl)}
                  alt={activeMove?.product_name || 'preview'}
                  style={{
                    transform: `translate(${previewOffset.x}px, ${previewOffset.y}px) scale(${previewScale})`
                  }}
                  onWheel={handlePreviewWheel}
                  onDoubleClick={handlePreviewDoubleClick}
                  onTouchStart={handleTouchStart}
                  onTouchMove={handleTouchMove}
                  onTouchEnd={handleTouchEnd}
                  onMouseDown={handleMouseDown}
                  onMouseMove={handleMouseMove}
                  onMouseUp={handleMouseUp}
                  onMouseLeave={handleMouseUp}
                />
                <div className="image-preview-index">
                  {previewImages.length > 0 ? `${previewIndex + 1} / ${previewImages.length}` : '0 / 0'}
                </div>
              </div>
              <button className="image-preview-btn" onClick={goNext} aria-label="next">
                ›
              </button>
            </div>
          ) : (
            <div className="product-placeholder">暂无图片</div>
          )}
        </div>
        {previewImages.length > 1 && (
          <div className="image-preview-footer">
            <Button size="small" onClick={() => setAutoPlay((prev) => !prev)}>
              {autoPlay ? '暂停轮播' : '自动轮播'}
            </Button>
            <Button size="small" onClick={() => setPreviewScale(1)}>
              还原
            </Button>
          </div>
        )}
      </Popup>

      <Popup
        visible={popupVisible}
        onMaskClick={() => setPopupVisible(false)}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="stock-popup">
          <div className="page-title">{ACTION_LABELS[actionType]}登记</div>
          {activeProduct && (
            <div className="stock-product-summary">
              <div className="list-item-title">{activeProduct.name}</div>
              <div className="list-item-subtitle">
                货号：{activeProduct.product_code || '-'} | 规格：{activeProduct.specification || '-'}
              </div>
            </div>
          )}
          <Form
            layout="horizontal"
            onFinish={handleSubmit}
            footer={
              <Button block type="submit" color="primary" loading={submitting}>
                确认{ACTION_LABELS[actionType]}
              </Button>
            }
          >
            <Form.Item
              name="quantity"
              label="数量"
              rules={[{ required: true, message: '请输入数量' }]}
            >
              <Input placeholder="填写数量" />
            </Form.Item>
            <Form.Item name="location" label="库位">
              <Input placeholder="如 A-01" />
            </Form.Item>
            <Form.Item name="note" label="备注">
              <Input placeholder="说明/原因" />
            </Form.Item>
          </Form>
        </div>
      </Popup>

      {/* 库位选择器 */}
      <LocationPicker
        visible={locationPickerVisible}
        onClose={() => {
          setLocationPickerVisible(false)
          setLocationPickerTarget('')
        }}
        onSelect={handleLocationSelect}
        value={
          locationPickerTarget === 'inbound' ? inboundLocation :
          locationPickerTarget === 'outbound' ? outboundLocation :
          locationPickerTarget === 'adjust' ? adjustLocation :
          locationPickerTarget === 'location' ? locationValue :
          locationPickerTarget === 'newProduct' ? newProductLocation : ''
        }
      />
    </div>
  )
}

