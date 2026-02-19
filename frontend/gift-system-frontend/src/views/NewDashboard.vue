

<template>
  <div class="new-dashboard">
    <!-- 功能卡片区域 -->
    <div class="function-section">
      <div class="section-header">
        <span class="section-title">▼ 出入库</span>
      </div>
      <div class="function-grid">
        <FunctionCard
          title="入库"
          subtitle="库存"
          :icon="Box"
          icon-color="#ff9800"
          icon-bg-color="linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%)"
          path="/inventory/inbound"
        />
        <FunctionCard
          title="出库"
          subtitle="库存"
          :icon="Box"
          icon-color="#4caf50"
          icon-bg-color="linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%)"
          path="/inventory/outbound"
        />
        <FunctionCard
          title="调拨"
          subtitle="库存"
          :icon="Truck"
          icon-color="#4caf50"
          icon-bg-color="linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%)"
          path="/inventory/transfer"
        />
        <FunctionCard
          title="盘点"
          subtitle="库存"
          :icon="Document"
          icon-color="#2196f3"
          icon-bg-color="linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)"
          path="/inventory/stocktake"
        />
        <FunctionCard
          title="锁定出库"
          subtitle="库存"
          :icon="Lock"
          icon-color="#4caf50"
          icon-bg-color="linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%)"
          path="/inventory/lock"
        />
      </div>
    </div>

    <div class="function-section">
      <div class="section-header">
        <span class="section-title">▼ 库存</span>
      </div>
      <div class="function-grid">
        <FunctionCard
          title="仓库"
          subtitle="库存"
          :icon="Shop"
          icon-color="#2196f3"
          icon-bg-color="linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)"
          path="/inventory/warehouse"
        />
        <FunctionCard
          title="库存"
          subtitle="库存"
          :icon="DataBoard"
          icon-color="#9c27b0"
          icon-bg-color="linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)"
          path="/inventory/overview"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { Box, Document, Lock, Shop, DataBoard, Goods } from '@element-plus/icons-vue'
import FunctionCard from '@/components/FunctionCard.vue'

// 使用 Goods 图标作为调拨图标
const Truck = Goods
</script>

<style scoped>
.new-dashboard {
  padding: 24px;
  background: #f5f5f5;
  min-height: 100%;
}

.function-section {
  margin-bottom: 32px;
}

.section-header {
  margin-bottom: 16px;
  padding: 8px 0;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  cursor: pointer;
  user-select: none;
}

.section-title:hover {
  color: #4caf50;
}

.function-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

@media (max-width: 768px) {
  .new-dashboard {
    padding: 16px;
  }
  
  .function-grid {
    grid-template-columns: 1fr;
  }
}
</style>

