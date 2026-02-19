<template>
  <div class="mobile-products">
    <!-- 搜索栏 -->
    <van-sticky>
      <van-search
        v-model="searchText"
        placeholder="搜索商品名称、货号"
        @search="handleSearch"
        @clear="handleClear"
      />
      <!-- 筛选标签 -->
      <div class="filter-tabs">
        <van-tabs v-model:active="activeCategory" @change="handleCategoryChange" shrink>
          <van-tab title="全部" name="all" />
          <van-tab 
            v-for="cat in categories" 
            :key="cat.id" 
            :title="cat.name" 
            :name="cat.id" 
          />
        </van-tabs>
      </div>
    </van-sticky>

    <!-- 排序和视图切换 -->
    <div class="sort-bar">
      <van-dropdown-menu>
        <van-dropdown-item v-model="sortBy" :options="sortOptions" @change="loadProducts" />
      </van-dropdown-menu>
      <div class="view-toggle">
        <van-icon 
          :name="viewMode === 'grid' ? 'apps-o' : 'bars'" 
          size="20" 
          @click="toggleViewMode" 
        />
      </div>
    </div>

    <!-- 商品列表 - 网格视图 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <van-list
        v-model:loading="loading"
        :finished="finished"
        finished-text="没有更多了"
        @load="onLoad"
      >
        <!-- 网格视图 -->
        <div class="product-grid" v-if="viewMode === 'grid'">
          <div 
            class="product-card" 
            v-for="product in products" 
            :key="product.id"
            @click="goToDetail(product.id)"
          >
            <div class="product-image">
              <!-- 使用原生 img 确保图片加载 -->
              <img 
                v-if="product.image_url || product.image"
                :src="product.image_url || product.image"
                :alt="product.name"
                class="product-img"
                @error="handleImageError($event, product)"
                @load="handleImageLoad($event, product)"
                loading="lazy"
              />
              <div v-else class="image-error">
                <van-icon name="photo-o" size="36" />
                <span class="no-image-text">暂无图片</span>
              </div>
              <van-tag 
                v-if="product.stock_quantity === 0" 
                type="danger" 
                class="stock-tag"
              >
                缺货
              </van-tag>
              <van-tag 
                v-else-if="product.stock_quantity < 10" 
                type="warning" 
                class="stock-tag"
              >
                库存紧张
              </van-tag>
            </div>
            <div class="product-info">
              <div class="product-name">{{ product.name }}</div>
              <div class="product-spec" v-if="product.specification">{{ product.specification }}</div>
              <div class="product-bottom">
                <span class="product-price">¥{{ product.price }}</span>
                <span class="product-stock">库存: {{ product.stock_quantity }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 列表视图 -->
        <div class="product-list" v-else>
          <van-swipe-cell v-for="product in products" :key="product.id">
            <van-cell 
              :title="product.name"
              :label="`${product.product_code} | ${product.specification || '无规格'}`"
              is-link
              @click="goToDetail(product.id)"
            >
              <template #icon>
                <van-image
                  width="60"
                  height="60"
                  :src="product.image_url || product.image"
                  fit="cover"
                  radius="8"
                  class="list-image"
                >
                  <template v-slot:error>
                    <div class="list-image-error">
                      <van-icon name="photo-o" />
                    </div>
                  </template>
                </van-image>
              </template>
              <template #value>
                <div class="list-value">
                  <span class="price">¥{{ product.price }}</span>
                  <span class="stock" :class="{ warning: product.stock_quantity < 10 }">
                    库存: {{ product.stock_quantity }}
                  </span>
                </div>
              </template>
            </van-cell>
            <template #right>
              <van-button square type="primary" text="编辑" @click="editProduct(product)" />
              <van-button square type="danger" text="删除" @click="deleteProduct(product)" />
            </template>
          </van-swipe-cell>
        </div>
      </van-list>
    </van-pull-refresh>

    <!-- 空状态 -->
    <van-empty v-if="!loading && !products.length" description="暂无商品数据" />

    <!-- 添加按钮 -->
    <div class="add-btn" @click="goToAdd">
      <van-icon name="plus" size="24" color="#fff" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import productAPI from '@/api/product.js'
import categoriesAPI from '@/api/categories.js'

const router = useRouter()

// 状态
const searchText = ref('')
const activeCategory = ref('all')
const viewMode = ref('grid')
const sortBy = ref('default')
const products = ref([])
const categories = ref([])
const loading = ref(false)
const finished = ref(false)
const refreshing = ref(false)
const page = ref(1)
const pageSize = 20

// 排序选项
const sortOptions = [
  { text: '默认排序', value: 'default' },
  { text: '价格从低到高', value: 'price' },
  { text: '价格从高到低', value: '-price' },
  { text: '库存从多到少', value: '-stock_quantity' },
  { text: '最新上架', value: '-created_at' }
]

// 加载分类
const loadCategories = async () => {
  try {
    const res = await categoriesAPI.getCategoryTree()
    categories.value = res.data || []
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

// 加载商品
const loadProducts = async (reset = false) => {
  if (reset) {
    page.value = 1
    products.value = []
    finished.value = false
  }

  loading.value = true

  try {
    const params = {
      page: page.value,
      page_size: pageSize,
      search: searchText.value || undefined,
      category: activeCategory.value !== 'all' ? activeCategory.value : undefined,
      ordering: sortBy.value !== 'default' ? sortBy.value : undefined
    }

    const res = await productAPI.getProducts(params)
    const newProducts = res.data.products || []

    if (reset) {
      products.value = newProducts
    } else {
      products.value.push(...newProducts)
    }

    if (newProducts.length < pageSize) {
      finished.value = true
    } else {
      page.value++
    }
  } catch (error) {
    console.error('加载商品失败:', error)
    showToast('加载失败')
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

// 搜索
const handleSearch = () => {
  loadProducts(true)
}

const handleClear = () => {
  searchText.value = ''
  loadProducts(true)
}

// 分类切换
const handleCategoryChange = () => {
  loadProducts(true)
}

// 切换视图模式
const toggleViewMode = () => {
  viewMode.value = viewMode.value === 'grid' ? 'list' : 'grid'
}

// 图片加载成功
const handleImageLoad = (event, product) => {
  console.log('✅ 图片加载成功:', product.name, product.image_url)
}

// 图片加载失败
const handleImageError = (event, product) => {
  console.error('❌ 图片加载失败:', product.name, product.image_url || product.image)
  // 显示占位图
  event.target.style.display = 'none'
  // 显示错误提示
  const parent = event.target.parentElement
  if (parent && !parent.querySelector('.image-error-msg')) {
    const errorDiv = document.createElement('div')
    errorDiv.className = 'image-error-msg'
    errorDiv.innerHTML = '<span>图片加载失败</span>'
    parent.appendChild(errorDiv)
  }
}

// 下拉刷新
const onRefresh = () => {
  loadProducts(true)
}

// 加载更多
const onLoad = () => {
  if (!finished.value) {
    loadProducts()
  }
}

// 跳转详情
const goToDetail = (id) => {
  router.push(`/m/products/${id}`)
}

// 跳转添加
const goToAdd = () => {
  router.push('/m/products/add')
}

// 编辑商品
const editProduct = (product) => {
  router.push(`/m/products/edit/${product.id}`)
}

// 删除商品
const deleteProduct = async (product) => {
  try {
    await showConfirmDialog({
      title: '确认删除',
      message: `确定要删除商品 "${product.name}" 吗？`
    })
    
    await productAPI.deleteProduct(product.id)
    showToast('删除成功')
    loadProducts(true)
  } catch (error) {
    if (error !== 'cancel') {
      showToast('删除失败')
    }
  }
}

onMounted(() => {
  loadCategories()
  loadProducts(true)
})
</script>

<style scoped>
.mobile-products {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 80px;
}

/* 筛选标签 */
.filter-tabs {
  background: #fff;
  padding: 0 8px;
}

:deep(.van-tabs__nav) {
  background: transparent;
}

/* 排序栏 */
.sort-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 16px;
  background: #fff;
  border-bottom: 1px solid #ebedf0;
}

.view-toggle {
  padding: 8px;
  color: #646566;
}

/* 商品网格 */
.product-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  padding: 12px;
}

.product-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.product-image {
  position: relative;
  width: 100%;
  height: 140px;
  background: #f7f8fa;
  overflow: hidden;
}

.product-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.stock-tag {
  position: absolute;
  top: 8px;
  left: 8px;
  z-index: 10;
}

.image-error {
  width: 100%;
  height: 140px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
  color: #dcdee0;
}

.no-image-text {
  font-size: 12px;
  margin-top: 8px;
}

.image-error-msg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
  color: #969799;
  font-size: 12px;
}

.product-info {
  padding: 12px;
}

.product-name {
  font-size: 14px;
  color: #323233;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 40px;
}

.product-spec {
  font-size: 12px;
  color: #969799;
  margin-top: 4px;
}

.product-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.product-price {
  font-size: 16px;
  font-weight: 600;
  color: #ee0a24;
}

.product-stock {
  font-size: 12px;
  color: #969799;
}

/* 列表视图 */
.product-list {
  background: #fff;
}

.list-image {
  margin-right: 12px;
}

.list-image-error {
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
  border-radius: 8px;
  margin-right: 12px;
  color: #dcdee0;
}

.list-value {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.list-value .price {
  font-size: 16px;
  font-weight: 600;
  color: #ee0a24;
}

.list-value .stock {
  font-size: 12px;
  color: #969799;
  margin-top: 4px;
}

.list-value .stock.warning {
  color: #ff976a;
}

/* 添加按钮 */
.add-btn {
  position: fixed;
  right: 20px;
  bottom: 80px;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
  z-index: 100;
}

.add-btn:active {
  transform: scale(0.95);
}
</style>

