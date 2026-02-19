<template>
  <div class="product-management">
    <!-- 页面标题和操作栏 -->
    <div class="page-header">
      <div class="header-left">
        <h1>商品管理</h1>
        <p>管理所有商品信息、库存和价格</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="showQuickAddDialog = true" :icon="Plus">
          添加商品
        </el-button>
        <el-button @click="handleExport" :icon="Download">
          导出数据
        </el-button>
        <el-button @click="showCategoryManager = true" :icon="Folder">
          分类管理
        </el-button>
      </div>
    </div>

    <!-- 快速添加商品对话框 -->
    <el-dialog
      v-model="showQuickAddDialog"
      title="添加商品"
      width="600px"
      :before-close="handleQuickAddClose"
    >
      <div class="quick-add-dialog">
        <el-form :model="quickAddForm" label-width="100px">
          <el-form-item label="商品名称" required>
            <el-autocomplete
              v-model="quickAddForm.name"
              :fetch-suggestions="searchProducts"
              placeholder="输入商品名称搜索或创建新商品"
              :trigger-on-focus="false"
              @select="handleProductSelect"
              @blur="generateProductCode"
              class="product-autocomplete"
            >
              <template #default="{ item }">
                <div class="product-suggestion-item">
                  <img
                    v-if="item.image_url"
                    :src="item.image_url"
                    :alt="item.name"
                    class="suggestion-image"
                  />
                  <div v-else class="suggestion-image-placeholder">
                    <el-icon><Picture /></el-icon>
                  </div>
                  <div class="suggestion-info">
                    <div class="suggestion-name">{{ item.name }}</div>
                    <div class="suggestion-details">
                      <span class="suggestion-code">货号: {{ item.product_code }}</span>
                      <span class="suggestion-price">¥{{ item.price }}</span>
                      <span class="suggestion-stock">库存: {{ item.stock_quantity }}</span>
                    </div>
                  </div>
                </div>
              </template>
            </el-autocomplete>
            <div class="form-tip">输入商品名称搜索现有商品，如果没有匹配结果将创建新商品</div>
          </el-form-item>

          <el-form-item label="商品货号">
            <el-input
              v-model="quickAddForm.product_code"
              placeholder="自动生成货号"
              readonly
            />
          </el-form-item>

          <!-- 选中商品信息 -->
          <el-alert
            v-if="selectedExistingProduct"
            title="将编辑现有商品"
            type="info"
            :closable="false"
            show-icon
            class="selected-product-alert"
          >
            <div class="alert-content">
              <p>商品: {{ selectedExistingProduct.name }}</p>
              <p>货号: {{ selectedExistingProduct.product_code }}</p>
              <p>价格: ¥{{ selectedExistingProduct.price }} | 库存: {{ selectedExistingProduct.stock_quantity }}{{ selectedExistingProduct.unit }}</p>
            </div>
          </el-alert>

          <!-- 新商品提示 -->
          <el-alert
            v-else-if="quickAddForm.name && !selectedExistingProduct"
            title="将创建新商品"
            type="success"
            :closable="false"
            show-icon
            class="new-product-alert"
          >
            <div class="alert-content">
              <p>商品: {{ quickAddForm.name }}</p>
              <p>货号: {{ quickAddForm.product_code }}</p>
              <p>请输入其他商品信息完成创建</p>
            </div>
          </el-alert>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="handleQuickAddClose">取消</el-button>
          <el-button
            type="primary"
            @click="handleConfirmAdd"
            :disabled="!quickAddForm.name"
            :loading="confirmLoading"
          >
            {{ selectedExistingProduct ? '编辑商品' : '创建商品' }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 搜索和筛选栏 -->
    <div class="search-filter-bar">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-autocomplete
            v-model="searchQuery"
            :fetch-suggestions="searchProductsForFilter"
            placeholder="搜索商品名称、货号..."
            :trigger-on-focus="false"
            @select="handleSearchSelect"
            @keyup.enter="handleSearch"
            class="search-autocomplete"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #default="{ item }">
              <div class="search-suggestion-item">
                <img
                  v-if="item.image_url"
                  :src="item.image_url"
                  :alt="item.name"
                  class="suggestion-image"
                />
                <div v-else class="suggestion-image-placeholder">
                  <el-icon><Picture /></el-icon>
                </div>
                <div class="suggestion-info">
                  <div class="suggestion-name">{{ item.name }}</div>
                  <div class="suggestion-details">
                    <span class="suggestion-code">货号: {{ item.product_code }}</span>
                    <span class="suggestion-price">¥{{ item.price }}</span>
                    <span class="suggestion-stock" :class="getStockStatusClass(item.stock_quantity)">
                      {{ getStockStatusText(item.stock_quantity) }}
                    </span>
                  </div>
                </div>
              </div>
            </template>
          </el-autocomplete>
        </el-col>
        <el-col :span="4">
          <el-select
            v-model="filterCategory"
            placeholder="选择分类"
            clearable
            @change="handleFilter"
          >
            <el-option label="全部分类" value="" />
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.full_path"
              :value="category.id"
            />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select
            v-model="filterBrand"
            placeholder="选择品牌"
            clearable
            @change="handleFilter"
          >
            <el-option label="全部品牌" value="" />
            <el-option
              v-for="brand in brands"
              :key="brand"
              :label="brand"
              :value="brand"
            />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select
            v-model="filterStatus"
            placeholder="商品状态"
            clearable
            @change="handleFilter"
          >
            <el-option label="全部状态" value="" />
            <el-option label="已上架" value="true" />
            <el-option label="已下架" value="false" />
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

    <!-- 搜索结果统计 -->
    <div class="search-stats" v-if="hasSearchFilter">
      <el-tag type="info">
        搜索结果: {{ pagination.total_count }} 个商品
        <span v-if="searchQuery"> - 关键词: "{{ searchQuery }}"</span>
        <span v-if="filterCategory"> - 分类: {{ getCategoryName(filterCategory) }}</span>
        <span v-if="filterBrand"> - 品牌: {{ filterBrand }}</span>
        <span v-if="filterStatus"> - 状态: {{ filterStatus === 'true' ? '已上架' : '已下架' }}</span>
        <el-button type="text" @click="handleReset" style="margin-left: 8px;">清除筛选</el-button>
      </el-tag>
    </div>

    <!-- 商品网格 -->
    <div class="product-grid">
      <div
        v-for="product in products"
        :key="product.id"
        class="product-card"
        :class="{ 'out-of-stock': product.stock_quantity === 0 }"
      >
        <!-- 商品图片和价格标签 -->
        <div class="product-image-container">
          <img
            v-if="product.image_url"
            :src="product.image_url"
            :alt="product.name"
            class="product-image"
            @click="handleViewProduct(product)"
            @error="handleImageError"
          />
          <div v-else class="product-image-placeholder">
            <el-icon size="40"><Picture /></el-icon>
            <span>暂无图片</span>
          </div>

          <!-- 价格标签 -->
          <div class="price-tag">
            ¥{{ product.price }}
          </div>

          <!-- 库存状态标签 -->
          <div class="stock-tag" :class="getStockStatusClass(product.stock_quantity)">
            {{ getStockStatusText(product.stock_quantity) }}
          </div>
        </div>

        <!-- 商品信息 -->
        <div class="product-info">
          <h3 class="product-name" :title="product.name">
            {{ product.name }}
          </h3>
          <p class="product-spec" v-if="product.specification">
            {{ product.specification }}
          </p>
          <div class="product-meta">
            <span class="product-code">货号: {{ product.product_code }}</span>
            <span class="product-category">{{ product.category_full_path || product.category_name || '未分类' }}</span>
          </div>
          <div class="product-stats">
            <span class="stock">库存: {{ product.stock_quantity }}{{ product.unit }}</span>
            <span class="brand" v-if="product.brand">{{ product.brand }}</span>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="product-actions">
          <el-button
            size="small"
            :type="product.is_active ? 'warning' : 'success'"
            @click="handleToggleStatus(product)"
          >
            {{ product.is_active ? '下架' : '上架' }}
          </el-button>
          <el-button
            size="small"
            @click="handleEdit(product)"
            :icon="Edit"
          >
            编辑
          </el-button>
          <el-button
            size="small"
            type="danger"
            @click="handleDelete(product)"
            :icon="Delete"
          >
            删除
          </el-button>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div class="pagination-container" v-if="pagination.total_count > 0">
      <el-pagination
        v-model:current-page="pagination.current_page"
        v-model:page-size="pagination.page_size"
        :page-sizes="[12, 24, 48, 96]"
        :total="pagination.total_count"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- 空状态 -->
    <div class="empty-state" v-if="products.length === 0 && !loading">
      <el-empty :description="hasSearchFilter ? '没有找到符合条件的商品' : '暂无商品数据'">
        <el-button type="primary" @click="showQuickAddDialog = true">
          添加第一个商品
        </el-button>
        <el-button v-if="hasSearchFilter" @click="handleReset">
          清除搜索条件
        </el-button>
      </el-empty>
    </div>

    <!-- 加载状态 -->
    <div class="loading-state" v-if="loading">
      <el-skeleton :rows="6" animated />
    </div>

    <!-- 分类管理对话框 -->
    <CategoryManager
      v-model="showCategoryManager"
      @refresh="loadCategories"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus,
  Download,
  Folder,
  Search,
  Edit,
  Delete,
  Picture,
  Refresh
} from '@element-plus/icons-vue'
import productAPI from '@/api/product.js'
import categoriesAPI from '@/api/categories.js'
import CategoryManager from '@/components/CategoryManager.vue'

const router = useRouter()

// 响应式数据
const products = ref([])
const categories = ref([])
const brands = ref([])
const loading = ref(false)
const confirmLoading = ref(false)
const searchQuery = ref('')
const filterCategory = ref('')
const filterBrand = ref('')
const filterStatus = ref('')
const showCategoryManager = ref(false)
const showQuickAddDialog = ref(false)

// 快速添加表单
const quickAddForm = ref({
  name: '',
  product_code: ''
})

const selectedExistingProduct = ref(null)
const searchResults = ref([])

// 分页数据
const pagination = ref({
  current_page: 1,
  page_size: 12,
  total_count: 0,
  total_pages: 0
})

// 计算属性
const hasSearchFilter = computed(() => {
  return searchQuery.value || filterCategory.value || filterBrand.value || filterStatus.value
})

// 方法
const getSearchParams = () => {
  const params = {
    page: pagination.value.current_page,
    page_size: pagination.value.page_size
  }

  if (searchQuery.value) {
    params.search = searchQuery.value
  }
  if (filterCategory.value) {
    params.category = filterCategory.value
  }
  if (filterBrand.value) {
    params.brand = filterBrand.value
  }
  if (filterStatus.value !== '') {
    params.is_active = filterStatus.value
  }

  return params
}

// 搜索商品建议（用于主搜索框）
const searchProductsForFilter = async (queryString, cb) => {
  if (!queryString || queryString.trim() === '') {
    cb([])
    return
  }

  try {
    const response = await productAPI.getProducts({
      search: queryString,
      page_size: 8 // 搜索框显示较少结果
    })

    let productList = []
    if (response.data) {
      if (Array.isArray(response.data)) {
        productList = response.data
      } else if (response.data.results) {
        productList = response.data.results
      } else if (response.data.products) {
        productList = response.data.products
      } else {
        productList = response.data
      }
    }

    // 格式化建议数据
    const suggestions = productList.map(product => ({
      ...product,
      value: product.name, // el-autocomplete 需要的字段
      image_url: product.image_url || product.image || null
    }))

    cb(suggestions)
  } catch (error) {
    console.error('搜索商品失败:', error)
    cb([])
  }
}

// 处理搜索选择
const handleSearchSelect = (item) => {
  // 选择商品后直接搜索该商品
  searchQuery.value = item.name
  handleSearch()
}

// 搜索商品建议（用于添加商品对话框）
const searchProducts = async (queryString, cb) => {
  if (!queryString || queryString.trim() === '') {
    cb([])
    return
  }

  try {
    const response = await productAPI.getProducts({
      search: queryString,
      page_size: 10
    })

    let productList = []
    if (response.data) {
      if (Array.isArray(response.data)) {
        productList = response.data
      } else if (response.data.results) {
        productList = response.data.results
      } else if (response.data.products) {
        productList = response.data.products
      } else {
        productList = response.data
      }
    }

    // 格式化建议数据
    const suggestions = productList.map(product => ({
      ...product,
      value: product.name,
      image_url: product.image_url || product.image || null
    }))

    searchResults.value = productList
    cb(suggestions)
  } catch (error) {
    console.error('搜索商品失败:', error)
    cb([])
  }
}

// 处理商品选择
const handleProductSelect = (item) => {
  selectedExistingProduct.value = item
  quickAddForm.value.product_code = item.product_code
}

// 生成货号的方法
const generateProductCode = () => {
  if (!quickAddForm.value.name || quickAddForm.value.name.trim() === '') {
    return
  }

  // 如果已经选择了现有商品，不重新生成货号
  if (selectedExistingProduct.value) {
    return
  }

  try {
    const productName = quickAddForm.value.name.trim()
    let productCode = ''

    if (/[\u4e00-\u9fa5]/.test(productName)) {
      productCode = productName
        .split('')
        .map(char => {
          if (/[\u4e00-\u9fa5]/.test(char)) {
            const pinyinMap = {
              '测试': 'CS', '商品': 'SP', '礼品': 'LP', '食品': 'SP',
              '饮料': 'YL', '玩具': 'WJ', '服装': 'FZ', '电子': 'DZ',
              '家居': 'JJ', '美妆': 'MZ', '图书': 'TS', '运动': 'YD'
            }

            for (const [key, value] of Object.entries(pinyinMap)) {
              if (key.includes(char)) {
                return value.charAt(0)
              }
            }
            return char
          } else {
            return char.toUpperCase()
          }
        })
        .filter(char => /[A-Z0-9]/.test(char))
        .join('')
    } else {
      productCode = productName
        .split(/\s+/)
        .map(word => word.charAt(0).toUpperCase())
        .join('')
    }

    if (!productCode) {
      productCode = 'SP'
    }

    const timestamp = new Date().getTime().toString().slice(-4)
    quickAddForm.value.product_code = `${productCode}${timestamp}`

  } catch (error) {
    console.error('生成货号失败:', error)
    const timestamp = new Date().getTime().toString().slice(-4)
    quickAddForm.value.product_code = `SP${timestamp}`
  }
}

// 确认添加/编辑商品
const handleConfirmAdd = async () => {
  if (!quickAddForm.value.name) {
    ElMessage.warning('请输入商品名称')
    return
  }

  confirmLoading.value = true
  try {
    if (selectedExistingProduct.value) {
      // 跳转到编辑现有商品
      router.push(`/products/edit/${selectedExistingProduct.value.id}`)
      ElMessage.success('跳转到商品编辑页面')
    } else {
      // 跳转到创建新商品，传递参数
      router.push({
        path: '/products/create',
        query: {
          name: quickAddForm.value.name,
          product_code: quickAddForm.value.product_code
        }
      })
      ElMessage.success('跳转到商品创建页面')
    }

    showQuickAddDialog.value = false
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error('操作失败')
  } finally {
    confirmLoading.value = false
  }
}

// 关闭快速添加对话框
const handleQuickAddClose = () => {
  showQuickAddDialog.value = false
  quickAddForm.value = {
    name: '',
    product_code: ''
  }
  selectedExistingProduct.value = null
  searchResults.value = []
}

const loadProducts = async () => {
  loading.value = true
  try {
    const params = getSearchParams()

    const response = await productAPI.getProducts(params)

    if (response.data) {
      let productList = []

      if (Array.isArray(response.data)) {
        productList = response.data
      } else if (response.data.results) {
        productList = response.data.results
      } else if (response.data.products) {
        productList = response.data.products
      } else {
        productList = response.data
      }

      products.value = productList.map(product => ({
        ...product,
        image_url: product.image_url || product.image || null,
        category_full_path: product.category_full_path || product.category_name || '未分类'
      }))

      if (response.data.pagination) {
        pagination.value = { ...pagination.value, ...response.data.pagination }
      } else {
        pagination.value.total_count = productList.length
      }

      pagination.value.total_pages = Math.ceil(pagination.value.total_count / pagination.value.page_size)
    }
  } catch (error) {
    console.error('❌ 加载商品失败:', error)
    ElMessage.error('加载商品失败')
    products.value = []
    pagination.value.total_count = 0
    pagination.value.total_pages = 0
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await categoriesAPI.getCategories()
    categories.value = response.data
  } catch (error) {
    console.error('加载分类失败:', error)
    ElMessage.error('加载分类失败')
  }
}

const loadBrands = async () => {
  try {
    const response = await productAPI.getProducts({ page_size: 1000 })
    const allProducts = response.data.results || response.data.products || response.data
    const brandSet = new Set()
    allProducts.forEach(product => {
      if (product.brand) {
        brandSet.add(product.brand)
      }
    })
    brands.value = Array.from(brandSet)
  } catch (error) {
    console.error('加载品牌列表失败:', error)
  }
}

const handleSearch = () => {
  pagination.value.current_page = 1
  loadProducts()
}

const handleFilter = () => {
  pagination.value.current_page = 1
  loadProducts()
}

const handleReset = () => {
  searchQuery.value = ''
  filterCategory.value = ''
  filterBrand.value = ''
  filterStatus.value = ''
  pagination.value.current_page = 1
  loadProducts()
}

const getCategoryName = (categoryId) => {
  const category = categories.value.find(cat => cat.id === categoryId)
  return category ? category.full_path : '未知分类'
}

const handleCreate = () => {
  showQuickAddDialog.value = true
}

const handleEdit = (product) => {
  router.push(`/products/edit/${product.id}`)
}

const handleViewProduct = (product) => {
  ElMessage.info(`查看商品: ${product.name}`)
}

const handleToggleStatus = async (product) => {
  try {
    await productAPI.partialUpdateProduct(product.id, {
      is_active: !product.is_active
    })
    ElMessage.success(`${product.is_active ? '下架' : '上架'}成功`)
    loadProducts()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (product) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除商品 "${product.name}" 吗？此操作不可恢复。`,
      '删除确认',
      {
        type: 'warning',
        confirmButtonText: '确定删除',
        cancelButtonText: '取消'
      }
    )

    await productAPI.deleteProduct(product.id)
    ElMessage.success('删除成功')
    loadProducts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleSizeChange = (newSize) => {
  pagination.value.page_size = newSize
  pagination.value.current_page = 1
  loadProducts()
}

const handleCurrentChange = (newPage) => {
  pagination.value.current_page = newPage
  loadProducts()
}

const handleExport = () => {
  ElMessage.info('导出功能开发中...')
}

const getStockStatusClass = (stock) => {
  if (stock === 0) return 'out-of-stock'
  if (stock < 10) return 'low-stock'
  return 'in-stock'
}

const getStockStatusText = (stock) => {
  if (stock === 0) return '缺货'
  if (stock < 10) return '库存紧张'
  return '有货'
}

// 图片加载错误处理
const handleImageError = (event) => {
  console.log('❌ 图片加载失败:', event.target.src)
  event.target.style.display = 'none'
}

// 生命周期
onMounted(() => {
  loadProducts()
  loadCategories()
  loadBrands()
})
</script>

<style scoped>
.product-management {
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

/* 快速添加对话框样式 */
.quick-add-dialog {
  padding: 10px 0;
}

.product-autocomplete {
  width: 100%;
}

.product-suggestion-item {
  display: flex;
  align-items: center;
  padding: 8px;
  cursor: pointer;
}

.product-suggestion-item:hover {
  background-color: #f5f7fa;
}

.suggestion-image {
  width: 40px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
  margin-right: 12px;
}

.suggestion-image-placeholder {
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

.suggestion-info {
  flex: 1;
}

.suggestion-name {
  font-weight: 500;
  margin-bottom: 4px;
}

.suggestion-details {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.suggestion-code {
  font-family: monospace;
}

.suggestion-price {
  color: #ff6b6b;
  font-weight: 500;
}

.suggestion-stock {
  color: #67c23a;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.selected-product-alert,
.new-product-alert {
  margin-top: 16px;
}

.alert-content {
  font-size: 12px;
  line-height: 1.4;
}

.alert-content p {
  margin: 4px 0;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 搜索自动完成样式 */
.search-autocomplete {
  width: 100%;
}

.search-suggestion-item {
  display: flex;
  align-items: center;
  padding: 8px;
  cursor: pointer;
}

.search-suggestion-item:hover {
  background-color: #f5f7fa;
}

.search-filter-bar {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 16px;
}

.search-stats {
  margin-bottom: 16px;
}

.search-stats .el-tag {
  padding: 8px 12px;
  font-size: 14px;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.product-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  overflow: hidden;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.product-card.out-of-stock {
  opacity: 0.6;
}

.product-card.out-of-stock .product-image-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  z-index: 15;
}

.product-card.out-of-stock .product-image-container::after {
  content: '已售罄';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  z-index: 16;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.product-image-container {
  position: relative;
  height: 200px;
  overflow: hidden;
  background: linear-gradient(45deg, #f5f7fa, #e4e7ed);
  border-bottom: 1px solid #ebeef5;
}

.product-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  cursor: pointer;
  transition: all 0.4s ease;
  background: linear-gradient(45deg, #f8f9fa, #e9ecef);
}

.product-image:hover {
  transform: scale(1.08);
}

.product-image-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #c0c4cc;
  background: linear-gradient(45deg, #f5f7fa, #e4e7ed);
  font-size: 14px;
  transition: all 0.3s ease;
}

.product-image-placeholder:hover {
  background: linear-gradient(45deg, #e9ecef, #dee2e6);
}

.price-tag {
  position: absolute;
  top: 12px;
  left: 12px;
  background: linear-gradient(135deg, #ff6b6b, #ff4757);
  color: white;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 16px;
  font-weight: bold;
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.5);
  z-index: 20;
  min-width: 70px;
  text-align: center;
  border: 2px solid rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(5px);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  font-family: 'Arial', sans-serif;
}

.stock-tag {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 6px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: bold;
  color: white;
  z-index: 20;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
  border: 2px solid rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(5px);
  min-width: 80px;
  text-align: center;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  font-family: 'Arial', sans-serif;
}

.stock-tag.out-of-stock {
  background: linear-gradient(135deg, #909399, #7d7f84);
}

.stock-tag.low-stock {
  background: linear-gradient(135deg, #e6a23c, #d48806);
}

.stock-tag.in-stock {
  background: linear-gradient(135deg, #67c23a, #529b2e);
}

.product-info {
  padding: 16px;
}

.product-name {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-spec {
  margin: 0 0 8px 0;
  color: #606266;
  font-size: 14px;
}

.product-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 12px;
}

.product-code {
  color: #909399;
  font-size: 12px;
}

.product-category {
  color: #409eff;
  font-size: 12px;
  background: #ecf5ff;
  padding: 2px 6px;
  border-radius: 3px;
  display: inline-block;
}

.product-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stock {
  color: #606266;
  font-size: 14px;
  font-weight: 500;
}

.brand {
  color: #909399;
  font-size: 12px;
  background: #f4f4f5;
  padding: 2px 6px;
  border-radius: 3px;
}

.product-actions {
  padding: 16px;
  border-top: 1px solid #ebeef5;
  display: flex;
  gap: 8px;
}

.product-actions .el-button {
  flex: 1;
}

.pagination-container {
  display: flex;
  justify-content: center;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.empty-state,
.loading-state {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  text-align: center;
}

/* ========== 响应式设计 - 移动端优化 ========== */
@media (max-width: 1024px) {
  .product-grid {
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  }
  
  .search-filter-bar .el-row {
    flex-wrap: wrap;
  }
  
  .search-filter-bar .el-col {
    flex: 0 0 50%;
    max-width: 50%;
    margin-bottom: 12px;
  }
}

@media (max-width: 768px) {
  .product-management {
    padding: 12px;
  }
  
  .product-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    padding: 16px;
  }
  
  .page-header .header-left h1 {
    font-size: 20px;
  }

  .header-actions {
    width: 100%;
    display: flex;
    gap: 8px;
  }
  
  .header-actions .el-button {
    flex: 1;
    padding: 8px 12px;
    font-size: 13px;
  }
  
  /* 搜索栏移动端 */
  .search-filter-bar {
    padding: 12px;
  }
  
  .search-filter-bar .el-row {
    flex-direction: column;
  }
  
  .search-filter-bar .el-col {
    flex: 0 0 100%;
    max-width: 100%;
    margin-bottom: 10px;
  }
  
  .search-filter-bar .el-col:last-child {
    display: flex;
    gap: 8px;
  }
  
  .search-filter-bar .el-col:last-child .el-button {
    flex: 1;
  }
  
  /* 商品卡片移动端 */
  .product-card {
    border-radius: 12px;
  }
  
  .product-image-container {
    height: 150px;
  }
  
  .price-tag {
    padding: 4px 8px;
    font-size: 14px;
    top: 8px;
    left: 8px;
    min-width: 60px;
  }
  
  .stock-tag {
    padding: 4px 8px;
    font-size: 10px;
    top: 8px;
    right: 8px;
    min-width: 60px;
  }
  
  .product-info {
    padding: 12px;
  }
  
  .product-name {
    font-size: 14px;
    -webkit-line-clamp: 1;
  }
  
  .product-spec {
    font-size: 12px;
  }
  
  .product-meta {
    font-size: 11px;
  }
  
  .product-actions {
    padding: 10px;
    flex-wrap: wrap;
    gap: 6px;
  }
  
  .product-actions .el-button {
    padding: 6px 10px;
    font-size: 12px;
  }
  
  /* 分页移动端 */
  .pagination-container {
    padding: 12px;
  }
  
  .pagination-container :deep(.el-pagination) {
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
  }
  
  .pagination-container :deep(.el-pagination__sizes) {
    display: none;
  }
  
  .pagination-container :deep(.el-pagination__jump) {
    display: none;
  }
  
  /* 快速添加对话框移动端 */
  :deep(.el-dialog) {
    width: 95% !important;
    max-width: 500px;
    margin: 10vh auto !important;
  }
}

@media (max-width: 480px) {
  .product-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  
  .product-card {
    display: flex;
    flex-direction: row;
    height: auto;
  }
  
  .product-image-container {
    width: 120px;
    height: 120px;
    flex-shrink: 0;
    border-radius: 12px 0 0 12px;
    border-bottom: none;
  }
  
  .product-card.out-of-stock .product-image-container::after {
    font-size: 12px;
    padding: 6px 12px;
  }
  
  .price-tag {
    top: 6px;
    left: 6px;
    font-size: 12px;
    padding: 3px 6px;
    min-width: auto;
  }
  
  .stock-tag {
    top: auto;
    bottom: 6px;
    right: 6px;
    font-size: 9px;
    padding: 2px 6px;
    min-width: auto;
  }
  
  .product-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 10px;
  }
  
  .product-stats {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .product-actions {
    flex-direction: row;
    border-top: none;
    padding: 8px 10px;
    gap: 4px;
    background: #f8f9fa;
    border-radius: 0 0 12px 0;
  }
  
  .product-actions .el-button {
    padding: 4px 8px;
    font-size: 11px;
  }
  
  .header-actions {
    flex-direction: column;
  }
  
  .header-actions .el-button {
    width: 100%;
  }
  
  .search-stats {
    margin-bottom: 12px;
  }
  
  .search-stats .el-tag {
    padding: 6px 10px;
    font-size: 12px;
    white-space: normal;
    line-height: 1.4;
  }
}

.product-image-container > *:not(.product-image):not(.product-image-placeholder) {
  z-index: 20;
}

.product-image[src=""],
.product-image:not([src]) {
  opacity: 0;
}
</style>
