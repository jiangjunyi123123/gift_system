import React, { useState } from 'react'
import { Popup, Button } from 'antd-mobile'

// 库位配置
const LOCATION_CONFIG = [
  {
    area: 'A',
    name: '喜糖冷藏库 - 货架A',
    slots: ['A1', 'A2', 'A3', 'A4'],
    description: '冷藏库第1个货架，4层'
  },
  {
    area: 'B',
    name: '喜糖冷藏库 - 货架B',
    slots: ['B1', 'B2', 'B3', 'B4'],
    description: '冷藏库第2个货架，4层'
  },
  {
    area: 'C',
    name: '喜糖冷藏库 - 货架C',
    slots: ['C1', 'C2', 'C3', 'C4'],
    description: '冷藏库第3个货架，4层'
  },
  {
    area: 'D',
    name: '喜糖冷藏库 - 货架D',
    slots: ['D1', 'D2', 'D3', 'D4'],
    description: '冷藏库第4个货架，4层'
  },
  {
    area: 'E',
    name: '喜糖冷藏库 - 货架E',
    slots: ['E1', 'E2', 'E3', 'E4'],
    description: '冷藏库第5个货架，4层'
  },
  {
    area: 'F',
    name: '喜糖冷藏库 - 货架F',
    slots: ['F1', 'F2', 'F3', 'F4'],
    description: '冷藏库第6个货架，4层'
  },
  {
    area: 'G',
    name: '会议室 - 墙面G',
    slots: Array.from({ length: 20 }, (_, i) => `G${i + 1}`),
    description: '会议室第1面墙，20个箱位'
  },
  {
    area: 'H',
    name: '会议室 - 墙面H',
    slots: Array.from({ length: 20 }, (_, i) => `H${i + 1}`),
    description: '会议室第2面墙，20个箱位'
  },
  {
    area: 'I',
    name: '会议室 - 墙面I',
    slots: Array.from({ length: 20 }, (_, i) => `I${i + 1}`),
    description: '会议室第3面墙，20个箱位'
  },
  {
    area: 'J',
    name: '办公室 - 架子J',
    slots: ['J1', 'J2', 'J3', 'J4'],
    description: '办公室第1个架子，4层'
  },
  {
    area: 'K',
    name: '办公室 - 架子K',
    slots: ['K1', 'K2', 'K3', 'K4'],
    description: '办公室第2个架子，4层'
  },
  {
    area: 'L',
    name: '办公室 - 架子L',
    slots: ['L1', 'L2', 'L3', 'L4'],
    description: '办公室第3个架子，4层'
  }
]

export default function LocationPicker({ visible, onClose, onSelect, value }) {
  const [selectedArea, setSelectedArea] = useState('')
  const [selectedSlot, setSelectedSlot] = useState(value || '')

  const handleAreaClick = (area) => {
    setSelectedArea(area === selectedArea ? '' : area)
  }

  const handleSlotClick = (slot) => {
    setSelectedSlot(slot)
  }

  const handleConfirm = () => {
    if (selectedSlot) {
      onSelect(selectedSlot)
      onClose()
    }
  }

  const handleClear = () => {
    setSelectedSlot('')
    setSelectedArea('')
    onSelect('')
    onClose()
  }

  const currentConfig = LOCATION_CONFIG.find(config => config.area === selectedArea)

  return (
    <Popup
      visible={visible}
      onMaskClick={onClose}
      bodyStyle={{ borderTopLeftRadius: 20, borderTopRightRadius: 20, minHeight: '70vh' }}
    >
      <div className="location-picker">
        <div className="location-header">
          <div className="location-title">📍 选择库位</div>
          <button className="location-close-btn" onClick={onClose}>×</button>
        </div>

        {selectedSlot && (
          <div className="location-current">
            当前选择：<strong>{selectedSlot}</strong>
            <button className="location-clear-btn" onClick={handleClear}>清除</button>
          </div>
        )}

        {!selectedArea && (
          <div className="location-areas">
            <div className="location-section-title">请选择区域</div>
            <div className="location-area-grid">
              {LOCATION_CONFIG.map((config) => (
                <button
                  key={config.area}
                  className="location-area-card"
                  onClick={() => handleAreaClick(config.area)}
                >
                  <div className="location-area-icon">{config.area}</div>
                  <div className="location-area-name">{config.name}</div>
                  <div className="location-area-desc">{config.description}</div>
                </button>
              ))}
            </div>
          </div>
        )}

        {selectedArea && currentConfig && (
          <div className="location-slots">
            <div className="location-back-row">
              <button className="location-back-btn" onClick={() => setSelectedArea('')}>
                ← 返回选择区域
              </button>
              <div className="location-area-tag">{currentConfig.name}</div>
            </div>
            <div className="location-slot-grid">
              {currentConfig.slots.map((slot) => (
                <button
                  key={slot}
                  className={`location-slot-btn ${selectedSlot === slot ? 'active' : ''}`}
                  onClick={() => handleSlotClick(slot)}
                >
                  {slot}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="location-footer">
          <Button
            block
            color="primary"
            size="large"
            disabled={!selectedSlot}
            onClick={handleConfirm}
          >
            确定选择
          </Button>
        </div>
      </div>
    </Popup>
  )
}

// 导出库位配置供其他组件使用
export { LOCATION_CONFIG }
