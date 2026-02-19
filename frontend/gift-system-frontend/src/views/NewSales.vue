

<template>
  <div class="new-sales">
    <div class="page-title">销售</div>
    <div class="function-grid">
      <div class="function-card-large" @click="handleCreateSale">
        <div class="card-icon-circle">
          <el-icon :size="48" color="#fff">
            <EditPen />
          </el-icon>
        </div>
        <div class="card-title-large">销售</div>
      </div>
      <div class="function-card-large" @click="handleSalesList">
        <div class="card-icon-circle">
          <el-icon :size="48" color="#fff">
            <Document />
          </el-icon>
        </div>
        <div class="card-title-large">销售列表</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { EditPen, Document } from '@element-plus/icons-vue'

const router = useRouter()

const handleCreateSale = () => {
  // 跳转到销售商品列表
  router.push('/sales/products')
}

const handleSalesList = () => {
  router.push('/sales/orders')
}
</script>

<style scoped>
.new-sales {
  padding: 40px;
  background: #fff;
  min-height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.page-title {
  font-size: 32px;
  font-weight: 600;
  color: #333;
  margin-bottom: 40px;
  text-align: center;
}

.function-grid {
  display: flex;
  gap: 40px;
  justify-content: center;
  flex-wrap: wrap;
}

.function-card-large {
  width: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
}

.function-card-large:hover {
  transform: translateY(-4px);
}

.card-icon-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: #4caf50;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
  transition: all 0.3s ease;
}

.function-card-large:hover .card-icon-circle {
  transform: scale(1.05);
  box-shadow: 0 6px 16px rgba(76, 175, 80, 0.4);
}

.card-title-large {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

@media (max-width: 768px) {
  .new-sales {
    padding: 24px;
  }
  
  .function-grid {
    gap: 24px;
  }
  
  .function-card-large {
    width: 160px;
    height: 160px;
  }
}
</style>

