import React, { useEffect, useState } from 'react'
import { Card, Button } from 'antd-mobile'
import * as ReactRouter from 'react-router-dom'
import { fetchProductionOrders } from '../api/inventory.js'

const quickEntries = [
  { key: 'inventory', title: '库存', desc: '图片墙查看库存', path: '/inventory', icon: '📦' },
  { key: 'stock', title: '出入库', desc: '入库/出库记录', path: '/stock-move', icon: '📥' },
  { key: 'sales', title: '销售', desc: '快速开单', path: '/sales', icon: '🧾' },
  { key: 'orders', title: '订单', desc: '订单中心管理', path: '/orders', icon: '📋' },
  { key: 'stock-lock', title: '库存锁定', desc: '按订单锁定库存', path: '/stock-lock', icon: '🔒' },
  { key: 'purchase', title: '采购管理', desc: '采购单与总览', path: '/purchase', icon: '🛒' },
  { key: 'suppliers', title: '供应商', desc: '供应商信息维护', path: '/suppliers', icon: '🏭' },
  { key: 'logistics', title: '物流管理', desc: '物流单号与查询', path: '/logistics', icon: '📦' },
  { key: 'production', title: '生产管理', desc: '备料与组合包装', path: '/production', icon: '🏭' }
]

const futureEntries = [
  { key: 'checkin', title: '员工打卡', desc: '即将上线', icon: '⏱️' },
  { key: 'portfolio', title: '作品集', desc: '即将上线', icon: '🖼️' }
]

export default function Home() {
  const navigate = ReactRouter.useNavigate()
  const [pendingProductionCount, setPendingProductionCount] = useState(0)

  useEffect(() => {
    fetchProductionOrders()
      .then((data) => {
        const list = Array.isArray(data) ? data : []
        setPendingProductionCount(list.filter((x) => x.status === 'pending').length)
      })
      .catch(() => {})
  }, [])

  return (
    <div className="page home-page">
      {pendingProductionCount > 0 && (
        <Card className="card home-production-banner" onClick={() => navigate('/production')}>
          <span className="home-production-banner-icon">📦</span>
          <span className="home-production-banner-text">
            有 <strong>{pendingProductionCount}</strong> 单已到货待备料，请进入生产管理
          </span>
          <Button size="small" color="primary">进入生产管理</Button>
        </Card>
      )}

      <Card className="card home-section">
        <div className="section-row">
          <div className="card-title">常用功能</div>
          <span className="muted">快速进入常用模块</span>
        </div>
        <div className="home-grid home-grid-primary">
          {quickEntries.map((entry) => (
            <button
              key={entry.key}
              type="button"
              className="home-tile"
              onClick={() => navigate(entry.path)}
            >
              <span className="home-icon">{entry.icon}</span>
              <span className="home-title">{entry.title}</span>
              <span className="home-desc">{entry.desc}</span>
            </button>
          ))}
        </div>
      </Card>

      <Card className="card home-section">
        <div className="section-row">
          <div className="card-title">规划功能</div>
          <span className="muted">后续升级</span>
        </div>
        <div className="home-grid home-grid-secondary">
          {futureEntries.map((entry) => (
            <div key={entry.key} className="home-tile disabled">
              <span className="home-icon">{entry.icon}</span>
              <span className="home-title">{entry.title}</span>
              <span className="home-desc">{entry.desc}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
