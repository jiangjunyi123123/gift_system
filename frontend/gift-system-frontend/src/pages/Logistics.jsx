import React, { useEffect, useState } from 'react'
import { Button, Card, Toast, Input, Popup } from 'antd-mobile'
import { fetchPurchaseOrders, updatePurchaseItemTracking, queryTracking } from '../api/inventory.js'
import { uploadShipmentPhoto } from '../api/suppliers.js'
import { getKuaidi100Url, EXPRESS_OPTIONS } from '../utils/express.js'
import { normalizeList } from '../utils/format.js'
import { resolveImageUrl } from '../utils/imageUrl.js'
import SmartImage from '../components/SmartImage.jsx'

/** 在系统浏览器或新标签页打开链接；返回 true 表示成功，false 表示需要用户手动复制链接 */
async function openTrackingUrl(url) {
  if (!url) return false
  try {
    if (typeof window !== 'undefined' && window.__TAURI__) {
      const { openUrl } = await import('@tauri-apps/plugin-opener')
      await openUrl(url)
      return true
    }
    const w = window.open(url, '_blank', 'noopener,noreferrer')
    return !!w
  } catch (e) {
    console.error('openTrackingUrl', e)
    return false
  }
}

/** 复制链接到剪贴板 */
async function copyTrackingUrl(url) {
  if (!url) return false
  try {
    await navigator.clipboard.writeText(url)
    return true
  } catch {
    return false
  }
}

export default function Logistics() {
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [editingItemId, setEditingItemId] = useState(null)
  const [editTrack, setEditTrack] = useState({ tracking_number: '', express_company: '' })
  const [trackingPopup, setTrackingPopup] = useState({ visible: false, url: '', trackingResult: null })

  const load = async () => {
    setLoading(true)
    try {
      const data = await fetchPurchaseOrders({ status: 'ordered' })
      const arr = normalizeList(data)
      setList(arr)
    } catch {
      Toast.show({ content: '加载失败' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const startEditItem = (item) => {
    setEditingItemId(item.id)
    setEditTrack({ tracking_number: item.tracking_number || '', express_company: item.express_company || '' })
  }

  const cancelEditItem = () => {
    setEditingItemId(null)
  }

  const saveItemTracking = async (itemId) => {
    try {
      await updatePurchaseItemTracking(itemId, {
        tracking_number: editTrack.tracking_number?.trim() || '',
        express_company: editTrack.express_company?.trim() || ''
      })
      Toast.show({ content: '已保存' })
      setEditingItemId(null)
      load()
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '保存失败' })
    }
  }

  const getQueryUrlForItem = (item) => {
    const num = editingItemId === item.id
      ? (editTrack.tracking_number || '').trim()
      : (item.tracking_number || '').trim()
    return getKuaidi100Url(num)
  }

  const getTrackingNumAndCompanyForItem = (item) => {
    const num = editingItemId === item.id
      ? (editTrack.tracking_number || '').trim()
      : (item.tracking_number || '').trim()
    const company = editingItemId === item.id
      ? (editTrack.express_company || '').trim()
      : (item.express_company || '').trim()
    return { num, company }
  }

  const triggerPhotoUpload = (poId) => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = 'image/*'
    input.capture = 'environment'
    input.onchange = async (e) => {
      const file = e.target?.files?.[0]
      if (!file) return
      try {
        Toast.show({ content: '上传中...', duration: 0 })
        await uploadShipmentPhoto(poId, file)
        Toast.clear()
        Toast.show({ content: '上传成功' })
        load()
      } catch {
        Toast.clear()
        Toast.show({ content: '上传失败' })
      }
    }
    input.click()
  }

  return (
    <div className="page logistics-page">
      <Card className="card">
        <div className="card-title">📦 物流管理</div>
        <p className="muted" style={{ marginBottom: 12 }}>
          每种缺料对应一个物流单号。采购在「采购管理」标记已下单时可填，或由供应商在此按项填写。点击单项「查询物流」查看进度。
        </p>
      </Card>

      {loading && <div className="empty-state">加载中...</div>}

      {!loading && list.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">📦</div>
          <div className="empty-text">暂无已下单的采购单</div>
        </div>
      )}

      {!loading && list.length > 0 && (
        <div className="logistics-list">
          {list.map((po) => (
            <Card key={po.id} className="card logistics-card">
              <div className="logistics-header">
                <div className="logistics-number">{po.purchase_number}</div>
              </div>

              {(po.items || []).map((item) => (
                <div key={item.id} className="logistics-item-row">
                  <div className="logistics-product-item">
                    <div className="logistics-product-thumb">
                      {item.product_image ? (
                        <SmartImage src={resolveImageUrl(item.product_image)} alt={item.product_name} />
                      ) : (
                        <span className="logistics-product-noimg">📷</span>
                      )}
                    </div>
                    <div className="logistics-product-info">
                      <span className="logistics-product-name">{item.product_name}</span>
                      {item.specification && <span className="logistics-product-spec">{item.specification}</span>}
                      <span className="logistics-product-qty">×{item.required_qty}</span>
                    </div>
                  </div>

                  <div className="logistics-tracking-section">
                    <div className="logistics-label">物流单号 / 快递公司</div>
                    {editingItemId === item.id ? (
                      <div className="logistics-edit-form">
                        <Input
                          placeholder="请输入物流单号"
                          value={editTrack.tracking_number}
                          onChange={(v) => setEditTrack((t) => ({ ...t, tracking_number: v }))}
                          clearable
                        />
                        <select
                          className="logistics-express-select"
                          value={editTrack.express_company}
                          onChange={(e) => setEditTrack((t) => ({ ...t, express_company: e.target.value }))}
                        >
                          {EXPRESS_OPTIONS.map((opt) => (
                            <option key={opt.code || '_'} value={opt.code}>{opt.name}</option>
                          ))}
                        </select>
                        <div className="logistics-edit-actions">
                          <Button size="small" fill="outline" onClick={cancelEditItem}>取消</Button>
                          <Button size="small" color="primary" onClick={() => saveItemTracking(item.id)}>保存</Button>
                        </div>
                      </div>
                    ) : (
                      <div className="logistics-tracking-row">
                        <div className="logistics-tracking-info">
                          <span className="logistics-value">{item.tracking_number || '未填写'}</span>
                          {item.express_company && (
                            <span className="logistics-express">{item.express_company}</span>
                          )}
                        </div>
                        <Button size="mini" fill="outline" onClick={() => startEditItem(item)}>
                          {item.tracking_number ? '修改' : '输入'}
                        </Button>
                      </div>
                    )}
                  </div>

                  <div className="logistics-item-actions">
                    <Button
                      size="small"
                      color="primary"
                      onClick={async () => {
                        const { num, company } = getTrackingNumAndCompanyForItem(item)
                        if (!num) {
                          Toast.show({ content: '请先填写该单项物流单号' })
                          return
                        }
                        const url = getQueryUrlForItem(item)
                        setTrackingPopup({ visible: true, url, trackingResult: null })
                        try {
                          const res = await queryTracking(num, company)
                          if (res && res.result && Array.isArray(res.data)) {
                            setTrackingPopup((prev) => ({ ...prev, trackingResult: res }))
                            Toast.show({ content: '已加载物流进度' })
                          } else {
                            Toast.show({ content: res?.message || '未返回轨迹，请选择快递公司或复制链接到浏览器查看' })
                          }
                        } catch (err) {
                          const msg = err?.response?.data?.message || err?.message || '查询失败'
                          Toast.show({ content: msg })
                        }
                      }}
                    >
                      🔍 查询物流
                    </Button>
                  </div>
                </div>
              ))}

              {(po.shipment_photo_urls || []).length > 0 && (
                <div className="logistics-photos">
                  <span className="logistics-label">发货照片</span>
                  <div className="logistics-photo-grid">
                    {po.shipment_photo_urls.map((url, idx) => (
                      <div key={idx} className="logistics-photo-item">
                        <SmartImage src={url} alt="发货" />
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="logistics-actions">
                <Button size="small" fill="outline" onClick={() => triggerPhotoUpload(po.id)}>
                  📷 拍照/上传
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Popup
        visible={trackingPopup.visible}
        onMaskClick={() => setTrackingPopup({ visible: false, url: '', trackingResult: null })}
        bodyStyle={{ height: '85vh', padding: 0 }}
      >
        <div className="logistics-tracking-popup">
          <div className="logistics-tracking-popup-header">
            <span>物流进度</span>
            <Button size="mini" fill="none" onClick={() => setTrackingPopup({ visible: false, url: '', trackingResult: null })}>关闭</Button>
          </div>
          {trackingPopup.trackingResult?.result && trackingPopup.trackingResult?.data?.length > 0 ? (
            <div className="logistics-tracking-result">
              <div className="logistics-tracking-meta">
                {trackingPopup.trackingResult.nu && <span>单号：{trackingPopup.trackingResult.nu}</span>}
                {trackingPopup.trackingResult.state !== undefined && (
                  <span className="logistics-state-badge">
                    {{
                      0: '在途', 1: '揽收', 2: '疑难', 3: '签收', 4: '退签', 5: '派件',
                      6: '退回', 7: '转投', 8: '清关', 14: '拒签'
                    }[Number(trackingPopup.trackingResult.state)] || `状态${trackingPopup.trackingResult.state}`}
                  </span>
                )}
              </div>
              <ul className="logistics-tracking-timeline">
                {trackingPopup.trackingResult.data.map((item, idx) => (
                  <li key={idx} className="logistics-tracking-item">
                    <div className="logistics-tracking-time">{item.ftime || item.time}</div>
                    <div className="logistics-tracking-context">{item.context}</div>
                    {item.status && <div className="logistics-tracking-status">{item.status}</div>}
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <>
              <iframe
                src={trackingPopup.url}
                title="快递100物流查询"
                className="logistics-tracking-iframe"
              />
              <div className="logistics-tracking-popup-fallback">
                <p className="logistics-tracking-fallback-tip">
                  未通过接口获取到轨迹时，请选择快递公司后重试，或复制链接到浏览器打开查看。
                </p>
                <Button
                  block
                  color="primary"
                  size="middle"
                  onClick={async () => {
                    if (trackingPopup.url) {
                      const ok = await openTrackingUrl(trackingPopup.url)
                      if (ok) Toast.show({ content: '已在系统浏览器中打开' })
                      else Toast.show({ content: '自动打开失败，请使用下方「复制链接」' })
                    }
                  }}
                >
                  在系统浏览器中打开
                </Button>
                {trackingPopup.url && (
                  <Button
                    block
                    size="middle"
                    fill="outline"
                    style={{ marginTop: 8 }}
                    onClick={async () => {
                      const ok = await copyTrackingUrl(trackingPopup.url)
                      if (ok) Toast.show({ content: '链接已复制，请粘贴到浏览器地址栏打开' })
                      else Toast.show({ content: '复制失败，请手动复制下方链接' })
                    }}
                  >
                    📋 复制链接
                  </Button>
                )}
                {trackingPopup.url && (
                  <p className="logistics-tracking-url-text" title={trackingPopup.url}>
                    {trackingPopup.url}
                  </p>
                )}
              </div>
            </>
          )}
          <div className="logistics-tracking-popup-footer">
            <a href={trackingPopup.url} target="_blank" rel="noopener noreferrer">
              在快递100网站打开
            </a>
          </div>
        </div>
      </Popup>
    </div>
  )
}
