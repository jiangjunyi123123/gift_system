import React, { useEffect, useMemo, useState } from 'react'
import { Button, Card, Popup, SearchBar, Toast } from 'antd-mobile'
import categoriesAPI from '../api/categories.js'
import { fetchProducts } from '../api/products.js'
import { formatCurrency, normalizeList } from '../utils/format.js'
import useIsDesktop from '../utils/useIsDesktop.js'
import SmartImage from '../components/SmartImage.jsx'
import { resolveImageUrl } from '../utils/imageUrl.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'

export default function Inventory() {
  const [keyword, setKeyword] = useState('')
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [totalCount, setTotalCount] = useState(0)
  const [specPopupOpen, setSpecPopupOpen] = useState(false)
  const [specGroup, setSpecGroup] = useState(null)
  const [specLoading, setSpecLoading] = useState(false)
  const [categories, setCategories] = useState([])
  const [categoryLoading, setCategoryLoading] = useState(true)
  const [activeCategory, setActiveCategory] = useState('')
  const [detailPopupOpen, setDetailPopupOpen] = useState(false)
  const [detailGroup, setDetailGroup] = useState(null)
  const [detailTab, setDetailTab] = useState('info')
  const [stockMoves, setStockMoves] = useState([])
  const [movesLoading, setMovesLoading] = useState(false)
  const isDesktop = useIsDesktop()
  const refreshKey = useRefreshSignal()

  const params = useMemo(() => {
    const payload = { page, page_size: 100 }
    if (keyword) payload.search = keyword
    if (activeCategory) payload.category = activeCategory
    return payload
  }, [keyword, activeCategory, page])

  useEffect(() => {
    let timer = null
    setCategoryLoading(true)
    timer = setTimeout(async () => {
      try {
        const response = await categoriesAPI.getCategories()
        const list = normalizeList(response?.data || response)
        setCategories(list)
      } catch (error) {
        Toast.show({ content: '加载分类失败' })
      } finally {
        setCategoryLoading(false)
      }
    }, 200)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [refreshKey])

  useEffect(() => {
    setPage(1)
  }, [keyword, activeCategory, refreshKey])

  useEffect(() => {
    let timer = null
    setLoading(true)
    timer = setTimeout(async () => {
      try {
        const data = await fetchProducts(params)
        const list = normalizeList(data)
        setProducts(list)
        
        // 计算商品组数量
        const groupsMap = new Map()
        list.forEach((product) => {
          const key = product.product_code || (product.name || '').trim()
          if (!groupsMap.has(key)) {
            groupsMap.set(key, true)
          }
        })
        const groupCount = groupsMap.size
        
        // 使用商品组数量来计算分页
        const totalGroups = groupCount * (data?.pagination?.total_pages || 1)
        const calculatedPages = Math.ceil(totalGroups / 18)
        
        setTotalCount(totalGroups)
        setTotalPages(calculatedPages > 0 ? calculatedPages : 1)
      } catch (error) {
        Toast.show({ content: '加载库存失败' })
      } finally {
        setLoading(false)
      }
    }, 300)

    return () => {
      if (timer) clearTimeout(timer)
    }
  }, [params, page, refreshKey])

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
    // 限制每页只显示18个商品组
    return Array.from(groups.values()).slice(0, 18)
  }, [products])

  const openSpecPicker = async (group) => {
    if (!group) return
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
      const filtered = list.filter((item) =>
        group.productCode ? item.product_code === group.productCode : (item.name || '').trim() === (group.name || '').trim()
      )
      const deduped = Array.from(new Map(
        filtered.map((item) => {
          const specKey = `${item.specification || ''}::${item.price}`
          return [specKey, item]
        })
      ).values())
      setSpecGroup((prev) => (prev ? { ...prev, items: deduped } : prev))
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

  const openProductDetail = async (group) => {
    if (!group) return
    setDetailGroup(group)
    setDetailPopupOpen(true)
    setDetailTab('info')
    // 加载出入库记录
    loadStockMoves(group)
  }

  const closeProductDetail = () => {
    setDetailPopupOpen(false)
    setDetailGroup(null)
    setStockMoves([])
    setMovesLoading(false)
  }

  const loadStockMoves = async (group) => {
    setMovesLoading(true)
    try {
      const response = await fetch(`/api/stock-moves/?product_code=${encodeURIComponent(group.productCode || '')}&page_size=50`)
      const data = await response.json()
      setStockMoves(normalizeList(data))
    } catch (error) {
      console.error('加载出入库记录失败:', error)
      setStockMoves([])
    } finally {
      setMovesLoading(false)
    }
  }

  const renderGrid = () => {
    if (loading) {
      return (
        <div className={`product-grid ${isDesktop ? 'desktop' : ''}`}>
          {Array.from({ length: 6 }).map((_, idx) => (
            <div className="product-card skeleton-card" key={`skeleton-${idx}`}>
              <div className="product-thumb skeleton-block" />
              <div className="product-meta">
                <div className="skeleton-line" />
                <div className="skeleton-line short" />
                <div className="skeleton-line tiny" />
              </div>
            </div>
          ))}
        </div>
      )
    }
    if (products.length === 0) return <div className="empty-state">未找到相关商品</div>
    return (
      <div className={`product-grid ${isDesktop ? 'desktop' : ''}`}>
        {groupedProducts.map((group) => {
          const imageItem = group.items.find((item) => resolveImageUrl(item.image_url || item.image))
          const imageSrc = imageItem ? resolveImageUrl(imageItem.image_url || imageItem.image) : ''
          const hasMultiple = group.items.length > 1
          const prices = group.items.map((item) => Number(item.price || 0)).sort((a, b) => a - b)
          const priceText = hasMultiple
            ? `${formatCurrency(prices[0])} ~ ${formatCurrency(prices[prices.length - 1])}`
            : formatCurrency(prices[0] || 0)
          const locations = Array.from(new Set(
            group.items.map((item) => (item.storage_location || '').trim()).filter(Boolean)
          ))
          const locationText = locations.length ? locations.join(' / ') : '-'
          return (
            <div className="product-card" key={group.key}>
              <button
                type="button"
                className="product-thumb"
                onClick={() => openProductDetail(group)}
              >
                {imageSrc ? (
                  <SmartImage src={imageSrc} alt={group.name} />
                ) : (
                  <span className="product-placeholder">暂无图片</span>
                )}
              </button>
              <div className="product-meta">
                <div className="product-title">{group.name}</div>
                <div className="product-sub">
                  货号：{group.productCode || '-'}
                  {hasMultiple ? ' · 多规格' : ''}
                </div>
                <div className="product-sub">
                  库位：{locationText}
                </div>
                <div className="product-foot">
                  <span className="product-stock">
                    库存：{group.items.reduce((sum, item) => sum + Number(item.stock_quantity || 0), 0)}
                  </span>
                  <span className="product-price">{priceText}</span>
                </div>
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  const totalStock = useMemo(() => {
    return products.reduce((sum, item) => sum + Number(item.stock_quantity || 0), 0)
  }, [products])

  return (
    <div className="page">
      <Card className="card">
        <SearchBar
          placeholder="搜索商品名称、货号"
          value={keyword}
          onChange={setKeyword}
          onClear={() => setKeyword('')}
        />
        <div className="filter-row">
          <button
            type="button"
            className={`filter-chip ${!activeCategory ? 'active' : ''}`}
            onClick={() => setActiveCategory('')}
          >
            全部
          </button>
          {categories.map((category) => (
            <button
              key={category.id}
              type="button"
              className={`filter-chip ${activeCategory === String(category.id) ? 'active' : ''}`}
              onClick={() =>
                setActiveCategory((prev) =>
                  prev === String(category.id) ? '' : String(category.id)
                )
              }
              disabled={categoryLoading}
            >
              {category.name}
            </button>
          ))}
        </div>
      </Card>

      <Card className="card">
        <div className="section-row">
          <div className="card-title">库存列表</div>
          <span className="muted">共 {totalCount || groupedProducts.length} 款 · 库存 {totalStock}</span>
        </div>
        {renderGrid()}
        {totalPages > 1 && (
          <div className="pagination-container">
            <Button
              size="small"
              disabled={page <= 1}
              onClick={() => setPage((prev) => Math.max(1, prev - 1))}
            >
              上一页
            </Button>
            <span className="pagination-info">
              {page} / {totalPages}
            </span>
            <Button
              size="small"
              disabled={page >= totalPages}
              onClick={() => setPage((prev) => Math.min(totalPages, prev + 1))}
            >
              下一页
            </Button>
          </div>
        )}
      </Card>

      <Popup
        visible={specPopupOpen}
        onMaskClick={closeSpecPicker}
        bodyStyle={{ borderTopLeftRadius: 16, borderTopRightRadius: 16 }}
      >
        <div className="spec-popup">
          <div className="spec-header">
            <div>
              <div className="spec-title">{specGroup?.name || '商品规格'}</div>
              <div className="muted">点击规格查看价格</div>
            </div>
            <Button size="mini" onClick={closeSpecPicker}>关闭</Button>
          </div>
          {specGroup?.items?.length > 1 && (
            <div className="spec-summary">
              共 {specGroup.items.length} 个规格 · 库存
              {' '}
              {specGroup.items.reduce((sum, item) => sum + Number(item.stock_quantity || 0), 0)}
            </div>
          )}
          {specGroup?.items?.length > 0 && (
            <div className="spec-image">
              <SmartImage
                src={resolveImageUrl(
                  specGroup.items.find((item) => resolveImageUrl(item.image_url || item.image))?.image_url ||
                  specGroup.items.find((item) => resolveImageUrl(item.image_url || item.image))?.image
                )}
                alt={specGroup.name}
              />
            </div>
          )}
          <div className="spec-list">
            {specLoading && <div className="empty-state">加载规格中...</div>}
            {!specLoading && (specGroup?.items || []).length === 0 && (
              <div className="empty-state">暂无规格信息</div>
            )}
            {!specLoading && (specGroup?.items || []).map((item) => (
              <div
                key={item.id || `${item.product_code}-${item.specification}`}
                className="spec-item"
              >
                <span className="spec-item-name">{item.specification || '标准规格'}</span>
                <span className="spec-item-meta">
                  货号：{item.product_code || '-'} · 库存：{item.stock_quantity ?? '-'}
                </span>
                <span className="spec-item-price">{formatCurrency(item.price)}</span>
              </div>
            ))}
          </div>
        </div>
      </Popup>

      {/* 产品详情弹窗 */}
      <Popup
        visible={detailPopupOpen}
        onMaskClick={closeProductDetail}
        bodyStyle={{ borderTopLeftRadius: 20, borderTopRightRadius: 20, minHeight: '60vh', maxHeight: '70vh' }}
      >
        <div className="product-detail-popup">
          <div className="detail-header">
            <div className="detail-title-row">
              <div className="detail-title">{detailGroup?.name || '商品详情'}</div>
              <button className="detail-close-btn" onClick={closeProductDetail}>×</button>
            </div>
            <div className="detail-subtitle">货号：{detailGroup?.productCode || '-'}</div>
          </div>

          {/* Tab 切换 */}
          <div className="detail-tabs">
            <button
              className={`detail-tab ${detailTab === 'info' ? 'active' : ''}`}
              onClick={() => setDetailTab('info')}
            >
              信息
            </button>
            <button
              className={`detail-tab ${detailTab === 'stock' ? 'active' : ''}`}
              onClick={() => setDetailTab('stock')}
            >
              库存
            </button>
            <button
              className={`detail-tab ${detailTab === 'history' ? 'active' : ''}`}
              onClick={() => setDetailTab('history')}
            >
              出入库
            </button>
          </div>

          {/* Tab 内容 */}
          <div className="detail-content">
            {/* 信息Tab */}
            {detailTab === 'info' && (
              <div className="detail-info-tab">
                {/* 商品图片 */}
                {detailGroup?.items?.length > 0 && (
                  <div className="detail-image-section">
                    <SmartImage
                      src={resolveImageUrl(
                        detailGroup.items.find((item) => resolveImageUrl(item.image_url || item.image))?.image_url ||
                        detailGroup.items.find((item) => resolveImageUrl(item.image_url || item.image))?.image
                      )}
                      alt={detailGroup.name}
                    />
                  </div>
                )}

                {/* 基本信息 */}
                <div className="detail-info-section">
                  <div className="info-row">
                    <span className="info-label">产品名称</span>
                    <span className="info-value">{detailGroup?.name || '-'}</span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">货号</span>
                    <span className="info-value">{detailGroup?.productCode || '-'}</span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">规格数量</span>
                    <span className="info-value">{detailGroup?.items?.length || 0} 个规格</span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">总库存</span>
                    <span className="info-value highlight">
                      {detailGroup?.items?.reduce((sum, item) => sum + Number(item.stock_quantity || 0), 0) || 0}
                    </span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">价格区间</span>
                    <span className="info-value">
                      {(() => {
                        const prices = (detailGroup?.items || []).map((item) => Number(item.price || 0)).sort((a, b) => a - b)
                        return prices.length > 0
                          ? prices.length === 1 || prices[0] === prices[prices.length - 1]
                            ? formatCurrency(prices[0])
                            : `${formatCurrency(prices[0])} ~ ${formatCurrency(prices[prices.length - 1])}`
                          : '-'
                      })()}
                    </span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">库位</span>
                    <span className="info-value">
                      {(() => {
                        const locations = Array.from(new Set(
                          (detailGroup?.items || []).map((item) => (item.storage_location || '').trim()).filter(Boolean)
                        ))
                        return locations.length ? locations.join(' / ') : '-'
                      })()}
                    </span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">生产日期</span>
                    <span className="info-value">
                      {(() => {
                        const dates = Array.from(new Set(
                          (detailGroup?.items || []).map((item) => item.production_date).filter(Boolean)
                        ))
                        return dates.length ? dates.join(' / ') : '-'
                      })()}
                    </span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">保质期</span>
                    <span className="info-value">
                      {(() => {
                        const shelfLives = Array.from(new Set(
                          (detailGroup?.items || []).map((item) => item.shelf_life).filter(Boolean)
                        ))
                        return shelfLives.length ? shelfLives.map(sl => `${sl}天`).join(' / ') : '-'
                      })()}
                    </span>
                  </div>
                  <div className="info-row">
                    <span className="info-label">入库日期</span>
                    <span className="info-value">
                      {(() => {
                        const createdDates = (detailGroup?.items || [])
                          .map((item) => item.created_at ? new Date(item.created_at).toLocaleDateString('zh-CN') : null)
                          .filter(Boolean)
                        const uniqueDates = Array.from(new Set(createdDates))
                        return uniqueDates.length ? uniqueDates.join(' / ') : '-'
                      })()}
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* 库存Tab */}
            {detailTab === 'stock' && (
              <div className="detail-stock-tab">
                {(detailGroup?.items || []).length === 0 && (
                  <div className="empty-state">暂无库存信息</div>
                )}
                {(detailGroup?.items || []).map((item, index) => (
                  <div key={item.id || index} className="stock-spec-card">
                    <div className="stock-spec-header">
                      <span className="stock-spec-name">
                        {item.specification || '标准规格'}
                      </span>
                      <span className={`stock-spec-qty ${Number(item.stock_quantity || 0) <= 0 ? 'out-of-stock' : ''}`}>
                        {item.stock_quantity || 0}
                      </span>
                    </div>
                    <div className="stock-spec-details">
                      <div className="stock-spec-row">
                        <span className="stock-label">售价</span>
                        <span className="stock-value">{formatCurrency(item.price)}</span>
                      </div>
                      <div className="stock-spec-row">
                        <span className="stock-label">库位</span>
                        <span className="stock-value">{item.storage_location || '-'}</span>
                      </div>
                      {item.production_date && (
                        <div className="stock-spec-row">
                          <span className="stock-label">生产日期</span>
                          <span className="stock-value">{item.production_date}</span>
                        </div>
                      )}
                      {item.shelf_life && (
                        <div className="stock-spec-row">
                          <span className="stock-label">保质期</span>
                          <span className="stock-value">{item.shelf_life}天</span>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* 出入库Tab */}
            {detailTab === 'history' && (
              <div className="detail-history-tab">
                {movesLoading && (
                  <div className="empty-state">加载中...</div>
                )}
                {!movesLoading && stockMoves.length === 0 && (
                  <div className="empty-state">暂无出入库记录</div>
                )}
                {!movesLoading && stockMoves.length > 0 && (
                  <div className="history-list">
                    {stockMoves.map((move) => (
                      <div key={move.id} className={`history-card ${move.move_type === 'inbound' ? 'inbound' : 'outbound'}`}>
                        <div className="history-header">
                          <span className={`history-type ${move.move_type === 'inbound' ? 'inbound' : 'outbound'}`}>
                            {move.move_type === 'inbound' ? '📥 入库' : '📤 出库'}
                          </span>
                          <span className="history-time">{new Date(move.created_at).toLocaleString('zh-CN')}</span>
                        </div>
                        <div className="history-body">
                          <div className="history-row">
                            <span className="history-label">规格</span>
                            <span className="history-value">{move.specification || '-'}</span>
                          </div>
                          <div className="history-row">
                            <span className="history-label">数量</span>
                            <span className={`history-qty ${move.move_type === 'inbound' ? 'positive' : 'negative'}`}>
                              {move.move_type === 'inbound' ? '+' : '-'}{Math.abs(move.quantity || 0)}
                            </span>
                          </div>
                          <div className="history-row">
                            <span className="history-label">库位</span>
                            <span className="history-value">{move.location || '-'}</span>
                          </div>
                          {move.note && (
                            <div className="history-row">
                              <span className="history-label">备注</span>
                              <span className="history-value">{move.note}</span>
                            </div>
                          )}
                          <div className="history-row">
                            <span className="history-label">操作员</span>
                            <span className="history-value">{move.created_by_name || move.created_by || '-'}</span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </Popup>
    </div>
  )
}

