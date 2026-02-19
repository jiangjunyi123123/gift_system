import React, { useEffect, useState } from 'react'
import { Button, Card, Toast, Dialog, Popup, Input, TextArea } from 'antd-mobile'
import { fetchSuppliers, createSupplier, updateSupplier, deleteSupplier } from '../api/suppliers.js'
import { normalizeList } from '../utils/format.js'

export default function Suppliers() {
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState({ name: '', contact: '', phone: '', address: '', note: '', is_active: true })

  const load = async () => {
    setLoading(true)
    try {
      const data = await fetchSuppliers()
      setList(normalizeList(data))
    } catch {
      Toast.show({ content: '加载失败' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const openAdd = () => {
    setEditing('add')
    setForm({ name: '', contact: '', phone: '', address: '', note: '', is_active: true })
  }

  const openEdit = (item) => {
    setEditing(item)
    setForm({
      name: item.name,
      contact: item.contact || '',
      phone: item.phone || '',
      address: item.address || '',
      note: item.note || '',
      is_active: item.is_active,
    })
  }

  const save = async () => {
    if (!form.name.trim()) {
      Toast.show({ content: '请输入供应商名称' })
      return
    }
    try {
      if (editing === 'add') {
        await createSupplier(form)
        Toast.show({ content: '已添加' })
      } else {
        await updateSupplier(editing.id, form)
        Toast.show({ content: '已保存' })
      }
      setEditing(null)
      load()
    } catch (err) {
      Toast.show({ content: err?.response?.data?.detail || '保存失败' })
    }
  }

  const handleDelete = async (item) => {
    const ok = await Dialog.confirm({
      content: `确定删除供应商「${item.name}」？`,
      confirmText: '删除',
      cancelText: '取消',
    })
    if (!ok) return
    try {
      await deleteSupplier(item.id)
      Toast.show({ content: '已删除' })
      load()
    } catch {
      Toast.show({ content: '删除失败' })
    }
  }

  return (
    <div className="page suppliers-page">
      <Card className="card">
        <div className="card-title">🏭 供应商管理</div>
        <p className="muted" style={{ marginBottom: 12 }}>维护供应商信息，供采购与物流对接使用</p>
        <Button block color="primary" size="middle" onClick={openAdd}>+ 添加供应商</Button>
      </Card>

      {loading && <div className="empty-state">加载中...</div>}
      {!loading && list.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">🏭</div>
          <div className="empty-text">暂无供应商</div>
        </div>
      )}

      {!loading && list.length > 0 && (
        <div className="suppliers-list">
          {list.map((item) => (
            <Card key={item.id} className="card supplier-card">
              <div className="supplier-header">
                <div className="supplier-name">{item.name}</div>
                <span className={`supplier-status ${item.is_active ? 'active' : ''}`}>
                  {item.is_active ? '启用' : '停用'}
                </span>
              </div>
              {(item.contact || item.phone) && (
                <div className="supplier-meta">
                  {item.contact && <span>联系人：{item.contact}</span>}
                  {item.phone && <span>电话：{item.phone}</span>}
                </div>
              )}
              {item.address && <div className="supplier-address">{item.address}</div>}
              {item.note && <div className="supplier-note">{item.note}</div>}
              <div className="supplier-actions">
                <Button size="small" fill="outline" onClick={() => openEdit(item)}>编辑</Button>
                <Button size="small" color="danger" fill="outline" onClick={() => handleDelete(item)}>删除</Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {(editing === 'add' || (editing && editing !== 'add')) && (
        <Dialog
          visible
          title={editing === 'add' ? '添加供应商' : '编辑供应商'}
          content={
            <div className="supplier-form">
              <div className="form-field">
                <label>供应商名称 *</label>
                <Input placeholder="请输入" value={form.name} onChange={(v) => setForm((f) => ({ ...f, name: v }))} />
              </div>
              <div className="form-field">
                <label>联系人</label>
                <Input placeholder="请输入" value={form.contact} onChange={(v) => setForm((f) => ({ ...f, contact: v }))} />
              </div>
              <div className="form-field">
                <label>联系电话</label>
                <Input placeholder="请输入" value={form.phone} onChange={(v) => setForm((f) => ({ ...f, phone: v }))} />
              </div>
              <div className="form-field">
                <label>地址</label>
                <Input placeholder="请输入" value={form.address} onChange={(v) => setForm((f) => ({ ...f, address: v }))} />
              </div>
              <div className="form-field">
                <label>备注</label>
                <TextArea placeholder="请输入" value={form.note} onChange={(v) => setForm((f) => ({ ...f, note: v }))} rows={2} />
              </div>
              {editing !== 'add' && (
                <div className="form-field" style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                  <input
                    type="checkbox"
                    id="supplier-active"
                    checked={form.is_active}
                    onChange={(e) => setForm((f) => ({ ...f, is_active: e.target.checked }))}
                  />
                  <label htmlFor="supplier-active">启用</label>
                </div>
              )}
            </div>
          }
          actions={[
            { key: 'cancel', text: '取消', onClick: () => setEditing(null) },
            { key: 'save', text: '保存', bold: true, onClick: save },
          ]}
        />
      )}
    </div>
  )
}
