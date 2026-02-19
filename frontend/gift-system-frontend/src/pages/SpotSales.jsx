import React, { useEffect, useState, useMemo } from 'react'
import { Card, Button, Toast, Input } from 'antd-mobile'
import { fetchSpotSales } from '../api/inventory.js'

function matchKeyword(text, keyword) {
  if (!keyword || !keyword.trim()) return true
  const k = keyword.trim().toLowerCase()
  const t = (text || '').toString().toLowerCase()
  return t.includes(k)
}

function SpotSales() {
  const [lockDays, setLockDays] = useState(10)
  const [loading, setLoading] = useState(true)
  const [data, setData] = useState(null)
  const [onlyRecommend, setOnlyRecommend] = useState(false)
  const [searchKeyword, setSearchKeyword] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      const res = await fetchSpotSales({ lock_days: lockDays })
      setData(res)
    } catch (err) {
      const msg = err?.response?.data?.detail || err?.response?.data?.message || err?.message
      const text = typeof msg === 'string' ? msg : (Array.isArray(msg) ? msg[0] : '加载失败')
      Toast.show({ content: text || '加载失败' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [lockDays])

  const productsRaw = data?.products || []
  const giftBoxesRaw = data?.gift_boxes || []
  const giftBoxesFiltered = onlyRecommend
    ? giftBoxesRaw.filter((b) => (b.recommend_sellable ?? 0) > 0 || (b.stock_quantity ?? 0) > 0)
    : giftBoxesRaw

  const products = useMemo(() => {
    if (!searchKeyword || !searchKeyword.trim()) return productsRaw
    return productsRaw.filter(
      (p) =>
        matchKeyword(p.name, searchKeyword) ||
        matchKeyword(p.product_code, searchKeyword) ||
        matchKeyword(p.category_name, searchKeyword)
    )
  }, [productsRaw, searchKeyword])
  const giftBoxes = useMemo(() => {
    if (!searchKeyword || !searchKeyword.trim()) return giftBoxesFiltered
    return giftBoxesFiltered.filter(
      (b) =>
        matchKeyword(b.name, searchKeyword) ||
        matchKeyword(b.product_code, searchKeyword)
    )
  }, [giftBoxesFiltered, searchKeyword])
  const dateRange = data?.date_range

  return (
    <div className="page spot-sales-page">
      <Card className="card">
        <div className="card-title">🛒 现货销售</div>
        <p className="muted" style={{ marginBottom: 12 }}>
          仅统计未被「近期订单」锁定的库存，可用于现货销售。糖果中约 3 个月内到期的会标出建议优先出清。礼盒按现有库存与组成（BOM）计算可售盒数。
        </p>
        <div className="spot-sales-search" style={{ marginBottom: 12 }}>
          <Input
            placeholder="搜索商品名 / 货号 / 分类，判断是否可用于现货"
            value={searchKeyword}
            onChange={setSearchKeyword}
            clearable
            style={{ '--font-size': '14px' }}
          />
        </div>
        <div className="spot-sales-toolbar">
          <label className="spot-sales-label">
            锁定天数（此天数内发货的订单占用库存，不可用于现货）：
            <Input
              type="number"
              min={1}
              max={365}
              value={String(lockDays)}
              onChange={(v) => {
                const n = parseInt(v, 10)
                if (!Number.isNaN(n)) setLockDays(Math.max(1, Math.min(365, n)))
              }}
              style={{ width: 72, marginLeft: 8, display: 'inline-block' }}
            />
            天
          </label>
          {dateRange && (
            <span className="muted" style={{ marginLeft: 12 }}>
              {dateRange.start} ～ {dateRange.end}
            </span>
          )}
          <Button size="small" color="primary" onClick={load} loading={loading} style={{ marginLeft: 12 }}>
            刷新
          </Button>
        </div>
      </Card>

      {loading && <div className="empty-state">加载中...</div>}

      {!loading && data && (
        <>
          <Card className="card">
            <div className="card-title">礼盒可售推荐</div>
            <p className="muted" style={{ marginBottom: 8 }}>
              根据当前礼盒库存与组成（糖果）可用量计算，最多可推荐销售的盒数。同货号已合并显示；有库存或可推荐的排在前面。
            </p>
            <label className="spot-sales-checkbox" style={{ marginBottom: 8, display: 'flex', alignItems: 'center', gap: 8 }}>
              <input
                type="checkbox"
                checked={onlyRecommend}
                onChange={(e) => setOnlyRecommend(e.target.checked)}
              />
              <span>仅显示有库存或可推荐的礼盒</span>
            </label>
            {giftBoxes.length === 0 ? (
              <div className="empty-state small">
                {onlyRecommend ? '当前没有有库存或可推荐的礼盒' : '暂无「盒子」分类或未配置礼盒组成'}
              </div>
            ) : (
              <div className="spot-sales-table-wrap">
                <table className="spot-sales-table">
                  <thead>
                    <tr>
                      <th>礼盒</th>
                      <th>货号</th>
                      <th>礼盒库存</th>
                      <th>可推荐销售（盒）</th>
                      <th>说明</th>
                    </tr>
                  </thead>
                  <tbody>
                    {giftBoxes.map((row) => (
                      <tr key={row.product_code || row.id}>
                        <td>{row.name}</td>
                        <td>{row.product_code || '—'}</td>
                        <td>{row.stock_quantity ?? 0}</td>
                        <td><strong>{row.recommend_sellable ?? 0}</strong></td>
                        <td>{row.reason || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {giftBoxes.some((b) => (b.components || []).length > 0) && (
                  <details className="spot-sales-details" style={{ marginTop: 12 }}>
                    <summary>礼盒组成明细</summary>
                    {giftBoxes.map((box) => (
                      <div key={box.id} className="spot-sales-components">
                        <strong>{box.name}</strong>
                        <ul>
                          {(box.components || []).map((c, i) => (
                            <li key={i}>
                              {c.component_name}：每盒需 {c.required_per_box}，现货可用 {c.available_spot}，可支撑 {c.max_boxes_from_this} 盒
                            </li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </details>
                )}
              </div>
            )}
          </Card>

          <Card className="card">
            <div className="card-title">商品现货可用量</div>
            <p className="muted" style={{ marginBottom: 8 }}>
              总库存、未来 {data.lock_days} 天内订单锁定数量、可用于现货数量；备注中解析出保质期且 ≤90 天的标为「建议优先出清」。
            </p>
            {searchKeyword.trim() && (
              <p className="muted" style={{ marginBottom: 8 }}>
                已按「{searchKeyword}」筛选，共 {products.length} 条。看「现货可用」列判断是否可用于现货。
              </p>
            )}
            {products.length === 0 ? (
              <div className="empty-state small">
                {searchKeyword.trim() ? `未找到包含「${searchKeyword}」的商品` : '暂无数据'}
              </div>
            ) : (
              <div className="spot-sales-table-wrap">
                <table className="spot-sales-table">
                  <thead>
                    <tr>
                      <th>商品</th>
                      <th>货号</th>
                      <th>分类</th>
                      <th>总库存</th>
                      <th>锁定(未来{data.lock_days}天)</th>
                      <th>现货可用</th>
                      <th>临期/备注</th>
                    </tr>
                  </thead>
                  <tbody>
                    {products.map((row) => (
                      <tr key={row.id} className={row.suggest_priority ? 'suggest-priority' : ''}>
                        <td>{row.name}</td>
                        <td>{row.product_code || '—'}</td>
                        <td>{row.category_name || '—'}</td>
                        <td>{row.stock_quantity ?? 0}</td>
                        <td>{row.locked_next_n_days ?? 0}</td>
                        <td><strong>{row.available_spot ?? 0}</strong></td>
                        <td>{row.expiry_hint ? (row.suggest_priority ? '⚠️ ' : '') + row.expiry_hint : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  )
}

export default SpotSales
