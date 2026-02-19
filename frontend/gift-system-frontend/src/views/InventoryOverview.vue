<template>
  <div class="inventory-overview">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-left">
        <h1>库存总览</h1>
        <p>实时监控商品库存状态和预警信息</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="handleStockIn" :icon="Plus">
          入库管理
        </el-button>
        <el-button @click="handleStockOut" :icon="Minus">
          出库管理
        </el-button>
        <el-button @click="handleExport" :icon="Download">
          导出报表
        </el-button>
      </div>
    </div>

    <!-- 库存统计卡片 -->
    <div class="stats-cards">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stat-card total" shadow="hover">
            <div class="stat-content">
              <div class="stat-icon">
                <el-icon><Box /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.totalProducts || 0 }}</div>
                <div class="stat-label">总商品数</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card in-stock" shadow="hover">
            <div class="stat-content">
              <div class="stat-icon">
                <el-icon><Check /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.inStock || 0 }}</div>
                <div class="stat-label">正常库存</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card low-stock" shadow="hover">
            <div class="stat-content">
              <div class="stat-icon">
                <el-icon><Warning /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.lowStock || 0 }}</div>
                <div class="stat-label">库存紧张</div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card out-of-stock" shadow="hover">
            <div class="stat-content">
              <div class="stat-icon">
                <el-icon><Close /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.outOfStock || 0 }}</div>
                <div class="stat-label">缺货商品</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 搜索和筛选 -->
    <div class="search-filter-bar">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-input
            v-model="searchQuery"
            placeholder="搜索商品名称、货号..."
            clearable
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-col>
        <el-col :span="4">
          <el-select
            v-model="filterStockStatus"
            placeholder="库存状态"
            clearable
            @change="handleFilter"
          >
            <el-option label="全部状态" value="" />
            <el-option label="正常库存" value="in_stock" />
            <el-option label="库存紧张" value="low_stock" />
            <el-option label="缺货" value="out_of_stock" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select
            v-model="filterCategory"
            placeholder="商品分类"
            clearable
            @change="handleFilter"
          >
            <el-option label="全部分类" value="" />
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-col>
        <el-col :span="3">
          <el-button type="primary" @click="handleSearch" :icon="Search">
            搜索
          </el-button>
          <el-button @click="handleReset" :icon="Refresh">
            重置
          </el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 库存列表 -->
    <el-card class="inventory-table-card">
      <template #header>
        <div class="card-header">
          <span>库存明细</span>
          <div class="header-actions">
            <el-button @click="handleRefresh" :icon="Refresh">
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        :data="inventoryList"
        v-loading="loading"
        style="width: 100%"
        :default-sort="{ prop: 'current_stock', order: 'ascending' }"
      >
        <el-table-column prop="product_code" label="货号" width="120" fixed="left" />
        <el-table-column prop="name" label="商品名称" min-width="200" fixed="left">
          <template #default="{ row }">
            <div class="product-info">
              <img
                v-if="row.image_url"
                :src="row.image_url"
                :alt="row.name"
                class="product-image"
                @error="handleImageError"
              />
              <div v-else class="image-placeholder">
                <el-icon><Picture /></el-icon>
              </div>
              <div class="product-details">
                <div class="product-name">{{ row.name }}</div>
                <div class="product-spec" v-if="row.specification">
                  {{ row.specification }}
                </div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category_name" label="分类" width="120" />
        <el-table-column prop="brand" label="品牌" width="120" />
        <el-table-column prop="current_stock" label="当前库存" width="100" align="center" sortable>
          <template #default="{ row }">
            <el-tag
              :type="getStockTagType(row.current_stock)"
              effect="light"
            >
              {{ row.current_stock }}{{ row.unit || '个' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="safety_stock" label="安全库存" width="100" align="center" />
        <el-table-column prop="status" label="库存状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag
              :type="getStatusTagType(row.current_stock)"
              effect="light"
            >
              {{ getStatusText(row.current_stock) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="售价" width="100" align="center">
          <template #default="{ row }">
            <span class="price">¥{{ row.price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="last_updated" label="最后更新" width="140" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleViewDetail(row)" :icon="View">
              详情
            </el-button>
            <el-button size="small" type="primary" @click="handleAdjustStock(row)" :icon="Edit">
              调整
            </el-button>
            <el-button size="small" type="warning" @click="handleStockAlert(row)" :icon="Bell">
              预警
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container" v-if="pagination.total_count > 0">
        <el-pagination
          v-model:current-page="pagination.current_page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total_count"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>

      <!-- 空状态 -->
      <template #empty>
        <el-empty :description="hasSearchFilter ? '没有找到符合条件的库存记录' : '暂无库存数据'">
          <el-button type="primary" @click="handleReset">
            {{ hasSearchFilter ? '清除搜索条件' : '去添加商品' }}
          </el-button>
        </el-empty>
      </template>
    </el-card>

    <!-- 功能开发提示 -->
    <el-alert
      title="库存管理功能开发中"
      type="info"
      description="完整的库存监控、预警和报表功能正在积极开发中，当前版本提供基础的库存查看功能。"
      :closable="false"
      show-icon
      style="margin-top: 20px;"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { fetchProducts } from '../api/products.js'
import categoriesAPI from '../api/categories.js'
import {
  Plus,
  Minus,
  Download,
  Search,
  Refresh,
  Box,
  Check,
  Warning,
  Close,
  Picture,
  View,
  Edit,
  Bell
} from '@element-plus/icons-vue'

// 响应式数据
const searchQuery = ref('')
const filterStockStatus = ref('')
const filterCategory = ref('')
const loading = ref(false)
const categories = ref([])

// 库存统计
const stats = ref({
  totalProducts: 0,
  inStock: 0,
  lowStock: 0,
  outOfStock: 0
})

// 库存列表
const inventoryList = ref([])

// 分页数据
const pagination = ref({
  current_page: 1,
  page_size: 20,
  total_count: 0
})

// 计算属性
const hasSearchFilter = computed(() => {
  return searchQuery.value || filterStockStatus.value || filterCategory.value
})

// 方法
const formatDateTime = (value) => {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  const pad = (num) => String(num).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

const normalizeInventoryItem = (product) => {
  const currentStock = Number.isFinite(product.stock_quantity) ? product.stock_quantity : 0
  return {
    ...product,
    current_stock: currentStock,
    safety_stock: product.safety_stock ?? 10,
    last_updated: formatDateTime(product.updated_at || product.created_at)
  }
}

const loadInventoryData = async () => {
  loading.value = true
  try {
    const response = await fetchProducts(getSearchParams())
    const products = response.products || response.results || []
    const paginationData = response.pagination || {}

    inventoryList.value = products.map(normalizeInventoryItem)
    pagination.value = {
      current_page: paginationData.current_page ?? pagination.value.current_page,
      page_size: paginationData.page_size ?? pagination.value.page_size,
      total_count: paginationData.total_count ?? products.length
    }

    const inStock = inventoryList.value.filter(item => item.current_stock >= 10).length
    const lowStock = inventoryList.value.filter(item => item.current_stock > 0 && item.current_stock < 10).length
    const outOfStock = inventoryList.value.filter(item => item.current_stock === 0).length

    stats.value = {
      totalProducts: pagination.value.total_count,
      inStock,
      lowStock,
      outOfStock
    }
  } catch (error) {
    console.error('加载库存数据失败:', error)
    ElMessage.error('加载库存数据失败')
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await categoriesAPI.getCategories()
    const data = response.data || response
    categories.value = data.results || data || []
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

const getSearchParams = () => {
  const params = {
    page: pagination.value.current_page,
    page_size: pagination.value.page_size
  }

  if (searchQuery.value) {
    params.search = searchQuery.value
  }
  if (filterStockStatus.value) {
    params.stock_status = filterStockStatus.value
  }
  if (filterCategory.value) {
    params.category = filterCategory.value
  }

  return params
}

const handleSearch = () => {
  pagination.value.current_page = 1
  loadInventoryData()
}

const handleFilter = () => {
  pagination.value.current_page = 1
  loadInventoryData()
}

const handleReset = () => {
  searchQuery.value = ''
  filterStockStatus.value = ''
  filterCategory.value = ''
  pagination.value.current_page = 1
  loadInventoryData()
}

const handleRefresh = () => {
  loadInventoryData()
}

const handleStockIn = () => {
  ElMessage.info('入库管理功能开发中')
}

const handleStockOut = () => {
  ElMessage.info('出库管理功能开发中')
}

const handleExport = () => {
  ElMessage.info('导出报表功能开发中')
}

const handleViewDetail = (product) => {
  ElMessage.info(`查看商品详情: ${product.name}`)
}

const handleAdjustStock = (product) => {
  ElMessage.info(`调整库存: ${product.name}`)
}

const handleStockAlert = (product) => {
  ElMessage.info(`设置库存预警: ${product.name}`)
}

const getStockTagType = (stock) => {
  if (stock === 0) return 'danger'
  if (stock < 10) return 'warning'
  return 'success'
}

const getStatusTagType = (stock) => {
  if (stock === 0) return 'danger'
  if (stock < 10) return 'warning'
  return 'success'
}

const getStatusText = (stock) => {
  if (stock === 0) return '缺货'
  if (stock < 10) return '紧张'
  return '正常'
}

const handleImageError = (event) => {
  event.target.style.display = 'none'
}

const handleSizeChange = (newSize) => {
  pagination.value.page_size = newSize
  pagination.value.current_page = 1
  loadInventoryData()
}

const handleCurrentChange = (newPage) => {
  pagination.value.current_page = newPage
  loadInventoryData()
}

// 生命周期
onMounted(() => {
  loadInventoryData()
  loadCategories()
})
</script>

<style scoped>
.inventory-overview {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  background: white;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.page-header .header-left h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.page-header .header-left p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.page-header .header-actions {
  display: flex;
  gap: 12px;
}

.stats-cards {
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 8px;
  border: none;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15) !important;
}

.stat-content {
  display: flex;
  align-items: center;
  padding: 10px 0;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  font-size: 24px;
  color: white;
}

.stat-card.total .stat-icon {
  background: linear-gradient(135deg, #409eff, #3375b9);
}

.stat-card.in-stock .stat-icon {
  background: linear-gradient(135deg, #67c23a, #529b2e);
}

.stat-card.low-stock .stat-icon {
  background: linear-gradient(135deg, #e6a23c, #b88230);
}

.stat-card.out-of-stock .stat-icon {
  background: linear-gradient(135deg, #f56c6c, #c45656);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 4px;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.search-filter-bar {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 16px;
}

.inventory-table-card {
  border-radius: 8px;
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.product-info {
  display: flex;
  align-items: center;
}

.product-image {
  width: 40px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
  margin-right: 12px;
}

.image-placeholder {
  width: 40px;
  height: 40px;
  background: #f5f7fa;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  color: #c0c4cc;
}

.product-details {
  flex: 1;
}

.product-name {
  font-weight: 500;
  margin-bottom: 2px;
  line-height: 1.4;
}

.product-spec {
  font-size: 12px;
  color: #909399;
}

.price {
  color: #ff6b6b;
  font-weight: 500;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding: 20px 0;
  background: white;
  border-top: 1px solid #ebeef5;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
  }
  
  .header-actions {
    width: 100%;
    justify-content: flex-start;
  }
  
  .stats-cards .el-col {
    margin-bottom: 16px;
  }
}
</style>