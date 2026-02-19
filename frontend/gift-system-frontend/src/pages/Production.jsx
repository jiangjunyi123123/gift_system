import React, { useEffect, useState } from 'react'
import { Button, Card, Toast, Dialog, Popup, Input } from 'antd-mobile'
import * as ReactRouter from 'react-router-dom'
import { fetchProductionOrders, updateProductionOrder } from '../api/inventory.js'
import { normalizeList } from '../utils/format.js'

const STATUS_MAP = {
  pending: '待备料',
  preparing: '备料中',
  producing: '生产中',
  completed: '已完成'
}

const STATUS_COLORS = {
  pending: '#ff8c00',
  preparing: '#1677ff',
  producing: '#722ed1',
  completed: '#52c41a'
}

function Production() {
  const navigate = ReactRouter.useNavigate()
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeId, setActiveId] = useState(null)
  const [editPopup, setEditPopup] = useState({ visible: false, damageNote: '', damageQty: '', emptyNote: '', emptyQty: '' })

  const load = async () => {
    setLoading(true)
    try {
      const data = await fetchProductionOrders()
      const arr = normalizeList(data)
      setList(arr)
    } catch {
      Toast.show({ content: '加载失败' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const active = list.find((x) => x.id === activeId)

  const setStatus = async (id, status) => {
    try {
      const updated = await updateProductionOrder(id, { status })
      setList((prev) => prev.map((o) => (o.id === id ? updated : o)))
      if (activeId === id) setActiveId(id)
      Toast.show({ content: `已更新为「${STATUS_MAP[status]}」` })
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '更新失败' })
    }
  }

  const openDamageEmpty = (item) => {
    setActiveId(item.id)
    setEditPopup({
      visible: true,
      damageNote: item.damage_note || '',
      damageQty: item.damage_qty ?? '',
      emptyNote: item.empty_note || '',
      emptyQty: item.empty_qty ?? ''
    })
  }

  const saveDamageEmpty = async () => {
    if (!activeId) return
    try {
      const payload = {
        damage_note: (editPopup.damageNote || '').trim(),
        damage_qty: Math.max(0, parseInt(editPopup.damageQty, 10) || 0),
        empty_note: (editPopup.emptyNote || '').trim(),
        empty_qty: Math.max(0, parseInt(editPopup.emptyQty, 10) || 0)
      }
      const updated = await updateProductionOrder(activeId, payload)
      setList((prev) => prev.map((o) => (o.id === activeId ? updated : o)))
      setEditPopup({ ...editPopup, visible: false })
      Toast.show({ content: '已保存' })
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '保存失败' })
    }
  }

  return (
    <div className="page production-page">
      <Card className="card">
        <div className="card-title">🏭 生产管理</div>
        <p className="muted" style={{ marginBottom: 8 }}>
          采购全部到货后在此进入备料与组合包装。可登记生产过程中的损坏与空包，完成后请仓管做该单出库及库存调整。
        </p>
        <Button size="small" fill="outline" onClick={() => navigate('/spot-sales')}>
          🛒 现货销售（可用量 / 临期 / 礼盒推荐）
        </Button>
      </Card>

      {loading && <div className="empty-state">加载中...</div>}

      {!loading && list.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">📦</div>
          <div className="empty-text">暂无已到货的采购单</div>
          <p className="muted" style={{ marginTop: 8 }}>采购单全部到货后会自动出现在此</p>
        </div>
      )}

      {!loading && list.length > 0 && (
        <div className="production-list">
          {list.map((item) => (
            <Card key={item.id} className={`card production-card ${item.status === 'completed' ? 'completed' : ''}`}>
              <div className="production-header">
                <div className="production-number">{item.purchase_number}</div>
                <span className="production-status-tag" style={{ background: STATUS_COLORS[item.status] || '#999' }}>
                  {item.status_display || STATUS_MAP[item.status]}
                </span>
              </div>
              {item.order_number_ref && (
                <div className="production-ref">
                  关联订单：{item.order_number_ref}
                  {item.order_customer_name && <span className="production-customer">{item.order_customer_name}</span>}
                </div>
              )}
              {(item.damage_qty > 0 || item.damage_note || item.empty_qty > 0 || item.empty_note) && (
                <div className="production-damage-empty">
                  {item.damage_qty > 0 && <span>损坏 {item.damage_qty} {item.damage_note && ` · ${item.damage_note}`}</span>}
                  {(item.damage_qty > 0 && (item.empty_qty > 0 || item.empty_note)) && ' | '}
                  {item.empty_qty > 0 && <span>空包 {item.empty_qty} {item.empty_note && ` · ${item.empty_note}`}</span>}
                  {item.damage_qty === 0 && item.empty_qty === 0 && (item.damage_note || item.empty_note) && (
                    <span>{item.damage_note || item.empty_note}</span>
                  )}
                </div>
              )}

              {item.status === 'completed' && (
                <Card className="card production-reminder">
                  <div className="production-reminder-title">⚠️ 请仓管处理</div>
                  <p>本单生产已完成。点击下方按钮进入<strong>出库</strong>页面，按本单物料逐项出库即可<strong>扣减库存</strong>。</p>
                  <Button
                    size="small"
                    color="primary"
                    onClick={() => navigate('/stock-move', {
                      state: {
                        fromProduction: true,
                        purchaseNumber: item.purchase_number,
                        items: item.items || []
                      }
                    })}
                  >
                    本单出库（扣减库存）
                  </Button>
                </Card>
              )}

              {item.status !== 'completed' && (
                <div className="production-actions">
                  {item.status === 'pending' && (
                    <Button size="small" color="primary" onClick={() => setStatus(item.id, 'preparing')}>
                      开始备料
                    </Button>
                  )}
                  {item.status === 'preparing' && (
                    <Button size="small" color="primary" onClick={() => setStatus(item.id, 'producing')}>
                      开始生产
                    </Button>
                  )}
                  {(item.status === 'preparing' || item.status === 'producing') && (
                    <Button size="small" fill="outline" onClick={() => openDamageEmpty(item)}>
                      登记损坏/空包
                    </Button>
                  )}
                  {item.status === 'producing' && (
                    <Button
                      size="small"
                      color="success"
                      onClick={() => Dialog.confirm({
                        content: '确认本单生产已完成？完成后将提醒仓管做出库与库存调整。',
                        confirmText: '完成',
                        cancelText: '取消',
                        onConfirm: () => setStatus(item.id, 'completed')
                      })}
                    >
                      完成生产
                    </Button>
                  )}
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      <Popup
        visible={editPopup.visible}
        onMaskClick={() => setEditPopup({ ...editPopup, visible: false })}
        bodyStyle={{ borderTopLeftRadius: 12, borderTopRightRadius: 12 }}
      >
        <div className="production-edit-popup">
          <div className="production-edit-title">登记损坏与空包</div>
          <div className="production-edit-field">
            <label>损坏数量</label>
            <Input type="number" min={0} placeholder="0" value={editPopup.damageQty} onChange={(v) => setEditPopup((p) => ({ ...p, damageQty: v }))} />
          </div>
          <div className="production-edit-field">
            <label>损坏说明</label>
            <Input placeholder="可选" value={editPopup.damageNote} onChange={(v) => setEditPopup((p) => ({ ...p, damageNote: v }))} />
          </div>
          <div className="production-edit-field">
            <label>空包数量</label>
            <Input type="number" min={0} placeholder="0" value={editPopup.emptyQty} onChange={(v) => setEditPopup((p) => ({ ...p, emptyQty: v }))} />
          </div>
          <div className="production-edit-field">
            <label>空包说明</label>
            <Input placeholder="可选" value={editPopup.emptyNote} onChange={(v) => setEditPopup((p) => ({ ...p, emptyNote: v }))} />
          </div>
          <div className="production-edit-actions">
            <Button block fill="outline" onClick={() => setEditPopup({ ...editPopup, visible: false })}>取消</Button>
            <Button block color="primary" onClick={saveDamageEmpty}>保存</Button>
          </div>
        </div>
      </Popup>
    </div>
  )
}

export default Production
