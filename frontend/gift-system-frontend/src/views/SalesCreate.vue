<template>
  <div class="sales-create-modern">
    <!-- 顶部标题栏 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">🛒 创建销售订单</h1>
          <p class="page-subtitle">为客户选择商品并创建销售订单</p>
        </div>
        <div class="header-actions">
          <el-button
            type="primary"
            :icon="DocumentAdd"
            @click="saveSession"
            :loading="savingSession"
            class="action-btn"
          >
            保存会话
          </el-button>
          <el-button
            :icon="Refresh"
            @click="resetForm"
            :disabled="loading"
            class="action-btn"
          >
            重置
          </el-button>
        </div>
      </div>
    </div>

    <!-- 主要内容区 -->
    <div class="main-content">
      <el-row :gutter="24">
        <!-- 左侧表单 -->
        <el-col :xs="24" :lg="16">
          <!-- 客户信息卡片 -->
          <el-card class="form-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><User /></el-icon>
                  <span class="card-title">客户信息</span>
                </div>
                <el-tag v-if="customerExists" type="success" size="small">老客户</el-tag>
              </div>
            </template>

            <div class="customer-form">
              <el-row :gutter="20">
                <el-col :xs="24" :md="12">
                  <el-form-item label="客户昵称" class="modern-form-item">
                    <el-input
                      v-model="customerForm.nickname"
                      placeholder="请输入客户昵称"
                      @blur="checkCustomerExists"
                      size="large"
                      :prefix-icon="User"
                    >
                    </el-input>
                  </el-form-item>
                </el-col>
                <el-col :xs="24" :md="12">
                  <el-form-item label="联系电话" class="modern-form-item">
                    <el-input
                      v-model="customerForm.phone"
                      placeholder="请输入联系电话"
                      @blur="checkCustomerExists"
                      size="large"
                      :prefix-icon="Phone"
                    >
                    </el-input>
                  </el-form-item>
                </el-col>
              </el-row>

              <el-row :gutter="20">
                <el-col :xs="24" :md="12">
                  <el-form-item label="客户类型" class="modern-form-item">
                    <el-select
                      v-model="customerForm.customer_type"
                      placeholder="请选择客户类型"
                      size="large"
                      class="full-width"
                    >
                      <el-option label="散客" value="retail"></el-option>
                      <el-option label="VIP客户" value="vip"></el-option>
                      <el-option label="企业客户" value="enterprise"></el-option>
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :xs="24" :md="12">
                  <el-form-item label="发货方式" class="modern-form-item">
                    <el-select
                      v-model="customerForm.shipping_method"
                      placeholder="请选择发货方式"
                      size="large"
                      class="full-width"
                    >
                      <el-option label="到店自提" value="pickup"></el-option>
                      <el-option label="配送上门" value="delivery"></el-option>
                    </el-select>
                  </el-form-item>
                </el-col>
              </el-row>

              <el-form-item label="客户地址" class="modern-form-item">
                <el-input
                  v-model="customerForm.address"
                  type="textarea"
                  :rows="2"
                  placeholder="请输入客户地址"
                  :prefix-icon="Location"
                ></el-input>
              </el-form-item>
            </div>
          </el-card>

          <!-- 商品搜索卡片 -->
          <el-card class="search-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><Search /></el-icon>
                  <span class="card-title">商品搜索</span>
                </div>
                <div class="search-filters">
                  <el-checkbox v-model="inStockOnly">仅显示有库存</el-checkbox>
                  <el-select
                    v-model="selectedCategory"
                    placeholder="全部分类"
                    clearable
                    size="small"
                  >
                    <el-option
                      v-for="category in categories"
                      :key="category.id"
                      :label="category.name"
                      :value="category.id"
                    ></el-option>
                  </el-select>
                </div>
              </div>
            </template>

            <div class="search-section">
              <el-autocomplete
                v-model="searchKeyword"
                :fetch-suggestions="querySearch"
                placeholder="请输入商品名称、货号、规格搜索..."
                @select="handleSelect"
                class="modern-search-input"
                size="large"
                :trigger-on-focus="false"
                clearable
              >
                <template #suffix>
                  <el-icon class="search-icon" @click="handleSearch">
                    <Search />
                  </el-icon>
                </template>
                <template #default="{ item }">
                  <div class="search-result-item">
                    <div class="product-image">
                      <img
                        :src="getProductImageUrl(item)"
                        :alt="item.name"
                        @error="handleImageError"
                        loading="lazy"
                      >
                    </div>
                    <div class="product-info">
                      <div class="product-name">{{ item.name }}</div>
                      <div class="product-details">
                        <span class="product-code">{{ item.product_code }}</span>
                        <span class="product-price">¥{{ item.price }}</span>
                      </div>
                      <div class="product-meta">
                        <span class="product-spec" v-if="item.specification">{{ item.specification }}</span>
                        <span class="product-stock" :class="getStockClass(item.stock_quantity)">
                          库存: {{ item.stock_quantity }}
                          <span v-if="item.stock_quantity === 0" class="presale-tag">可预售</span>
                        </span>
                      </div>
                    </div>
                  </div>
                </template>
              </el-autocomplete>
            </div>

            <!-- 推荐商品 -->
            <div class="recommendations-section" v-if="recommendedProducts.length > 0">
              <h4 class="section-title">💡 推荐商品</h4>
              <div class="recommendation-grid">
                <div
                  v-for="product in recommendedProducts"
                  :key="product.id"
                  class="recommendation-card"
                  @click="addToCart(product)"
                >
                  <div class="product-image">
                    <img
                      :src="getProductImageUrl(product)"
                      :alt="product.name"
                      @error="handleImageError"
                      loading="lazy"
                    >
                  </div>
                  <div class="product-content">
                    <div class="product-name">{{ product.name }}</div>
                    <div class="product-price">¥{{ product.price }}</div>
                    <div class="product-stock" :class="getStockClass(product.stock_quantity)">
                      {{ product.stock_quantity }} 库存
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧购物车 -->
        <el-col :xs="24" :lg="8">
          <el-card class="cart-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><ShoppingCart /></el-icon>
                  <span class="card-title">购物车</span>
                </div>
                <el-tag type="primary" size="small">{{ totalQuantity }} 件商品</el-tag>
              </div>
            </template>

            <div class="cart-content">
              <div v-if="cartItems.length === 0" class="empty-cart">
                <el-empty description="购物车为空" :image-size="100">
                  <span class="empty-text">请从左侧搜索添加商品</span>
                </el-empty>
              </div>

              <div v-else class="cart-items">
                <div
                  v-for="item in cartItems"
                  :key="getItemKey(item)"
                  class="cart-item"
                >
                  <div class="item-image">
                    <img
                      :src="getProductImageUrl(item.product)"
                      :alt="item.product.name"
                      @error="handleImageError"
                      loading="lazy"
                    >
                  </div>
                  <div class="item-details">
                    <div class="item-name">{{ item.product.name }}</div>
                    <div class="item-spec" v-if="item.specification">{{ item.specification }}</div>
                    <div class="item-meta">
                      <span class="item-price">¥{{ item.unit_price }}</span>
                      <span class="item-stock" :class="getStockClass(item.product.stock_quantity)">
                        库存: {{ item.product.stock_quantity }}
                      </span>
                    </div>
                  </div>
                  <div class="item-controls">
                    <div class="quantity-control">
                      <el-button
                        :disabled="item.quantity <= 1"
                        @click="decreaseQuantity(item)"
                        circle
                        size="small"
                      >
                        <el-icon><Minus /></el-icon>
                      </el-button>
                      <span class="quantity-display">{{ item.quantity }}</span>
                      <el-button
                        @click="increaseQuantity(item)"
                        circle
                        size="small"
                      >
                        <el-icon><Plus /></el-icon>
                      </el-button>
                    </div>
                    <div class="item-subtotal">¥{{ (item.unit_price * item.quantity).toFixed(2) }}</div>
                    <el-button
                      type="danger"
                      link
                      @click="removeFromCart(item)"
                      class="remove-btn"
                    >
                      <el-icon><Delete /></el-icon>
                    </el-button>
                  </div>
                </div>

                <!-- 订单汇总 -->
                <div class="order-summary">
                  <div class="summary-item">
                    <span class="label">商品数量:</span>
                    <span class="value">{{ totalQuantity }} 件</span>
                  </div>
                  <div class="summary-item">
                    <span class="label">商品总额:</span>
                    <span class="value">¥{{ totalAmount.toFixed(2) }}</span>
                  </div>
                  <div class="summary-item total">
                    <span class="label">订单总额:</span>
                    <span class="value">¥{{ totalAmount.toFixed(2) }}</span>
                  </div>
                </div>

                <!-- 创建订单按钮 -->
                <div class="create-order-btn">
                  <el-button
                    type="primary"
                    size="large"
                    @click="handleCreateOrder"
                    :disabled="!canCreateOrder"
                    :loading="loading"
                    class="submit-btn"
                  >
                    <template #icon>
                      <el-icon><Check /></el-icon>
                    </template>
                    创建订单 (¥{{ totalAmount.toFixed(2) }})
                  </el-button>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User,
  Phone,
  Location,
  Search,
  ShoppingCart,
  Plus,
  Minus,
  Delete,
  Refresh,
  DocumentAdd,
  Check
} from '@element-plus/icons-vue'

// 使用相对路径导入API，避免路径别名问题
import productAPI from '../api/product.js'
import { createOrder, checkCustomer } from '../api/sales.js'

const router = useRouter()

// 响应式数据
const searchKeyword = ref('')
const products = ref([])
const recommendedProducts = ref([])
const categories = ref([])
const selectedCategory = ref('')
const inStockOnly = ref(false)
const customerExists = ref(false)

const customerForm = ref({
  nickname: '',
  phone: '',
  address: '',
  customer_type: 'retail',
  shipping_method: 'pickup'
})

const cartItems = ref([])
const loading = ref(false)
const savingSession = ref(false)
const sessionId = ref(null)

// 计算属性
const totalQuantity = computed(() => {
  return cartItems.value.reduce((total, item) => total + item.quantity, 0)
})

const totalAmount = computed(() => {
  return cartItems.value.reduce((total, item) => total + (item.unit_price * item.quantity), 0)
})

const canCreateOrder = computed(() => {
  return cartItems.value.length > 0 &&
         customerForm.value.nickname &&
         customerForm.value.phone
})

// 方法
const querySearch = async (queryString, cb) => {
  if (!queryString.trim()) {
    cb([])
    return
  }

  try {
    const params = {
      search: queryString,
      in_stock_only: inStockOnly.value
    }

    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }

    // 调用真实的API搜索商品
    const response = await productAPI.getProducts(params)
    console.log('API完整响应:', response) // 调试日志

    // 修复：正确处理API响应数据
    let searchResults = []

    if (response && response.data) {
      // 如果响应有data字段
      if (Array.isArray(response.data)) {
        searchResults = response.data
      } else if (response.data.results && Array.isArray(response.data.results)) {
        searchResults = response.data.results
      } else if (Array.isArray(response.data.data)) {
        searchResults = response.data.data
      } else if (typeof response.data === 'object') {
        // 如果是对象，尝试提取数组数据
        for (let key in response.data) {
          if (Array.isArray(response.data[key])) {
            searchResults = response.data[key]
            break
          }
        }
      }
    } else if (Array.isArray(response)) {
      // 如果响应本身就是数组
      searchResults = response
    } else if (response && response.results && Array.isArray(response.results)) {
      // 如果响应有results字段
      searchResults = response.results
    }

    console.log('处理后的商品数据:', searchResults) // 调试日志

    // 确保searchResults是数组
    if (!Array.isArray(searchResults)) {
      console.warn('searchResults不是数组，使用空数组:', searchResults)
      searchResults = []
    }

    // 格式化数据以匹配el-autocomplete的要求
    const formattedResults = searchResults.map(product => ({
      ...product,
      value: `${product.name} ${product.specification ? `(${product.specification})` : ''} - ¥${product.price}`,
    }))

    cb(formattedResults)
  } catch (error) {
    console.error('搜索商品失败:', error)
    ElMessage.error('搜索商品失败')
    // 使用模拟数据作为备选
    const mockProducts = [
      {
        id: 1,
        name: '红色水彩花卉手提方盒',
        product_code: 'HX001',
        price: 9.00,
        stock_quantity: 24,
        specification: '小号',
        image: ''
      },
      {
        id: 2,
        name: '红色水彩花卉手提方盒',
        product_code: 'HX001',
        price: 13.00,
        stock_quantity: 0,
        specification: '中号',
        image: ''
      }
    ]
    cb(mockProducts)
  }
}

const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    querySearch(searchKeyword.value, (results) => {
      products.value = results
    })
  }
}

const handleSelect = (item) => {
  addToCart(item)
  searchKeyword.value = ''
}

const addToCart = (product) => {
  const existingItem = cartItems.value.find(item =>
    item.product.id === product.id &&
    item.specification === (product.specification || '')
  )

  if (existingItem) {
    existingItem.quantity += 1
    ElMessage.success(`已增加 ${product.name} 的数量`)
  } else {
    cartItems.value.push({
      product: {
        id: product.id,
        name: product.name,
        product_code: product.product_code,
        image: product.image,
        stock_quantity: product.stock_quantity
      },
      specification: product.specification || '',
      unit_price: product.price,
      quantity: 1
    })
    ElMessage.success(`${product.name} 已添加到购物车`)
  }

  updateRecommendations()
}

const getItemKey = (item) => {
  return `${item.product.id}_${item.specification}`
}

const increaseQuantity = (item) => {
  item.quantity += 1
  updateRecommendations()
}

const decreaseQuantity = (item) => {
  if (item.quantity > 1) {
    item.quantity -= 1
    updateRecommendations()
  }
}

const removeFromCart = (item) => {
  const index = cartItems.value.indexOf(item)
  if (index > -1) {
    cartItems.value.splice(index, 1)
    ElMessage.success('商品已移除')
    updateRecommendations()
  }
}

const updateRecommendations = async () => {
  try {
    // 获取真实的推荐商品
    const response = await productAPI.getProducts({ page_size: 4 })
    console.log('推荐商品API响应:', response)

    let recommendations = []

    if (response && response.data) {
      if (Array.isArray(response.data)) {
        recommendations = response.data
      } else if (response.data.results && Array.isArray(response.data.results)) {
        recommendations = response.data.results
      } else if (Array.isArray(response.data.data)) {
        recommendations = response.data.data
      } else if (typeof response.data === 'object') {
        for (let key in response.data) {
          if (Array.isArray(response.data[key])) {
            recommendations = response.data[key]
            break
          }
        }
      }
    } else if (Array.isArray(response)) {
      recommendations = response
    } else if (response && response.results && Array.isArray(response.results)) {
      recommendations = response.results
    }

    if (!Array.isArray(recommendations)) {
      recommendations = []
    }

    recommendedProducts.value = recommendations
  } catch (error) {
    console.error('获取推荐商品失败:', error)
    // 如果API调用失败，使用模拟数据作为备选
    const mockRecommendations = [
      {
        id: 4,
        name: '精美礼品包装纸',
        product_code: 'BZ001',
        price: 5.00,
        stock_quantity: 50,
        image: ''
      },
      {
        id: 5,
        name: '丝带装饰',
        product_code: 'SD001',
        price: 3.00,
        stock_quantity: 30,
        image: ''
      }
    ]
    recommendedProducts.value = mockRecommendations
  }
}

const checkCustomerExists = async () => {
  if (customerForm.value.phone && customerForm.value.phone.length >= 3) {
    try {
      // 调用真实API检查客户是否存在
      const response = await checkCustomer(customerForm.value.phone)
      const customerData = response.data

      if (customerData && customerData.exists) {
        customerForm.value = {
          ...customerForm.value,
          ...customerData.customer_info
        }
        customerExists.value = true
        ElMessage.info(`已加载客户 ${customerData.customer_info.nickname} 的信息`)
      } else {
        customerExists.value = false
      }
    } catch (error) {
      console.error('检查客户失败:', error)
      customerExists.value = false
    }
  }
}

const saveSession = async () => {
  if (cartItems.value.length === 0 && !customerForm.value.nickname) {
    ElMessage.warning('请先添加商品或客户信息')
    return
  }

  try {
    savingSession.value = true

    const sessionData = {
      customer_data: customerForm.value,
      cart_items: cartItems.value.map(item => ({
        product_id: item.product.id,
        specification: item.specification,
        unit_price: item.unit_price,
        quantity: item.quantity
      })),
      total_amount: totalAmount.value
    }

    // 模拟保存会话（实际项目中应该调用API）
    await new Promise(resolve => setTimeout(resolve, 1000))
    sessionId.value = 'session_' + Date.now()

    ElMessage.success('会话已保存')
  } catch (error) {
    console.error('保存会话失败:', error)
    ElMessage.error('保存会话失败')
  } finally {
    savingSession.value = false
  }
}

const handleCreateOrder = async () => {
  try {
    loading.value = true

    // 修复：完全匹配后端期望的数据格式
    const orderData = {
      customer_data: {
        nickname: customerForm.value.nickname,
        phone: customerForm.value.phone,
        address: customerForm.value.address,
        customer_type: customerForm.value.customer_type,
        shipping_method: customerForm.value.shipping_method
      },
      // 关键修复：使用 cart_items 而不是 items
      cart_items: cartItems.value.map(item => ({
        product_id: item.product.id,
        specification: item.specification,
        quantity: item.quantity,
        unit_price: item.unit_price
      }))
      // 移除 total_amount 和 status，后端会自动计算和设置
    }

    console.log('修复后的订单数据:', orderData) // 调试日志

    // 调用真实API创建订单
    const response = await createOrder(orderData)
    console.log('订单创建响应:', response)

    ElMessage.success('订单创建成功！')

    // 重置表单
    resetForm()

    // 跳转到订单详情页
    if (response.data && response.data.id) {
      router.push(`/sales/orders/${response.data.id}`)
    } else {
      router.push('/sales/orders')
    }

  } catch (error) {
    console.error('创建订单失败:', error)
    console.error('错误详情:', error.response?.data) // 调试日志

    // 更详细的错误信息
    let errorMessage = '创建订单失败，请重试'
    if (error.response?.data) {
      if (typeof error.response.data === 'string') {
        errorMessage = error.response.data
      } else if (error.response.data.detail) {
        errorMessage = error.response.data.detail
      } else if (error.response.data.customer_data) {
        errorMessage = `客户信息错误: ${JSON.stringify(error.response.data.customer_data)}`
      } else if (error.response.data.cart_items) {
        errorMessage = `商品信息错误: ${JSON.stringify(error.response.data.cart_items)}`
      } else {
        errorMessage = `服务器错误: ${JSON.stringify(error.response.data)}`
      }
    } else if (error.message) {
      errorMessage = error.message
    }

    ElMessage.error(errorMessage)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  customerForm.value = {
    nickname: '',
    phone: '',
    address: '',
    customer_type: 'retail',
    shipping_method: 'pickup'
  }
  cartItems.value = []
  searchKeyword.value = ''
  recommendedProducts.value = []
  sessionId.value = null
  customerExists.value = false
  ElMessage.info('表单已重置')
}

const getStockClass = (stock) => {
  if (stock === 0) return 'out-of-stock'
  if (stock < 10) return 'low-stock'
  return 'in-stock'
}

// 修复图片URL处理 - 添加图片尺寸限制
const getProductImageUrl = (product) => {
  // 尝试从不同字段获取图片
  const imagePath = product.image || product.image_url || product.thumbnail || ''

  if (!imagePath) {
    return '/default-product.png'
  }

  // 如果是完整URL，直接返回
  if (imagePath.startsWith('http') || imagePath.startsWith('//')) {
    return imagePath
  }

  // 如果是相对路径，添加基础URL
  if (imagePath.startsWith('/')) {
    return `http://localhost:8000${imagePath}`
  }

  // 其他情况返回默认图片
  return '/default-product.png'
}

const handleImageError = (event) => {
  event.target.src = '/default-product.png'
}

// 监听器
watch([selectedCategory, inStockOnly], () => {
  if (searchKeyword.value.trim()) {
    handleSearch()
  }
})

// 生命周期
onMounted(async () => {
  try {
    // 加载分类数据
    const response = await productAPI.getCategories()
    console.log('分类API响应:', response)

    let categoriesData = []

    if (response && response.data) {
      if (Array.isArray(response.data)) {
        categoriesData = response.data
      } else if (response.data.results && Array.isArray(response.data.results)) {
        categoriesData = response.data.results
      } else if (Array.isArray(response.data.data)) {
        categoriesData = response.data.data
      } else if (typeof response.data === 'object') {
        for (let key in response.data) {
          if (Array.isArray(response.data[key])) {
            categoriesData = response.data[key]
            break
          }
        }
      }
    } else if (Array.isArray(response)) {
      categoriesData = response
    } else if (response && response.results && Array.isArray(response.results)) {
      categoriesData = response.results
    }

    if (!Array.isArray(categoriesData)) {
      categoriesData = []
    }

    categories.value = categoriesData

    // 如果API没有数据，使用模拟数据
    if (categories.value.length === 0) {
      categories.value = [
        { id: 1, name: '礼品盒' },
        { id: 2, name: '包装纸' },
        { id: 3, name: '装饰品' }
      ]
    }
  } catch (error) {
    console.error('加载分类失败:', error)
    // 使用模拟数据作为备选
    categories.value = [
      { id: 1, name: '礼品盒' },
      { id: 2, name: '包装纸' },
      { id: 3, name: '装饰品' }
    ]
  }
})
</script>

<style scoped>
.sales-create-modern {
  padding: 24px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

/* 页面头部 */
.page-header {
  margin-bottom: 32px;
  padding: 24px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 4px 0;
}

.page-subtitle {
  font-size: 14px;
  color: #718096;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  border-radius: 12px;
  font-weight: 600;
}

/* 卡片通用样式 */
.form-card,
.search-card,
.cart-card {
  border-radius: 20px;
  border: none;
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-icon {
  color: #667eea;
  font-size: 18px;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
}

/* 表单样式 */
.modern-form-item {
  margin-bottom: 20px;
}

.modern-form-item :deep(.el-form-item__label) {
  font-weight: 600;
  color: #2d3748;
}

.full-width {
  width: 100%;
}

/* 搜索样式 */
.search-filters {
  display: flex;
  gap: 16px;
  align-items: center;
}

.modern-search-input {
  width: 100%;
}

.search-icon {
  cursor: pointer;
  color: #667eea;
}

.search-result-item {
  display: flex;
  align-items: center;
  padding: 12px;
  cursor: pointer;
  transition: background-color 0.3s;
  border-radius: 8px;
}

.search-result-item:hover {
  background-color: #f8f9fa;
}

/* 修复图片尺寸 - 添加固定尺寸和object-fit */
.product-image {
  width: 50px;
  height: 50px;
  margin-right: 12px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f5f5;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover; /* 确保图片按比例填充 */
  transition: transform 0.3s ease;
}

.product-image img:hover {
  transform: scale(1.05);
}

.product-info {
  flex: 1;
  min-width: 0;
}

.product-name {
  font-weight: 600;
  margin-bottom: 4px;
  color: #2d3748;
  font-size: 14px;
  line-height: 1.4;
}

.product-details {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
  font-size: 12px;
}

.product-code {
  color: #718096;
}

.product-price {
  color: #e74c3c;
  font-weight: 600;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
}

.product-spec {
  color: #409eff;
}

.product-stock {
  color: #718096;
}

.product-stock.in-stock {
  color: #67c23a;
}

.product-stock.low-stock {
  color: #e6a23c;
}

.product-stock.out-of-stock {
  color: #f56c6c;
}

.presale-tag {
  background: #e6a23c;
  color: white;
  padding: 1px 4px;
  border-radius: 4px;
  font-size: 10px;
  margin-left: 4px;
}

/* 推荐商品 */
.recommendations-section {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #e2e8f0;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 16px 0;
}

.recommendation-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 12px;
}

.recommendation-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
  background: white;
}

.recommendation-card:hover {
  border-color: #667eea;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
}

.recommendation-card .product-image {
  width: 60px;
  height: 60px;
  margin: 0 auto 8px;
}

.recommendation-card .product-name {
  font-size: 12px;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.recommendation-card .product-price {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 4px;
}

.recommendation-card .product-stock {
  font-size: 10px;
}

/* 购物车样式 */
.cart-content {
  max-height: 600px;
  overflow-y: auto;
}

.empty-cart {
  padding: 40px 20px;
  text-align: center;
}

.empty-text {
  color: #718096;
  font-size: 14px;
}

.cart-items {
  padding: 8px 0;
}

.cart-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 8px;
  background: #f8f9fa;
  transition: all 0.3s ease;
}

.cart-item:hover {
  background: #e9ecef;
}

/* 修复购物车图片尺寸 */
.item-image {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  background: #f5f5f5;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.item-image img:hover {
  transform: scale(1.05);
}

.item-details {
  flex: 1;
  min-width: 0;
}

.item-name {
  font-weight: 600;
  margin-bottom: 2px;
  color: #2d3748;
  font-size: 14px;
  line-height: 1.4;
}

.item-spec {
  font-size: 12px;
  color: #409eff;
  margin-bottom: 4px;
}

.item-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
}

.item-price {
  color: #e74c3c;
  font-weight: 600;
}

.item-stock {
  color: #718096;
}

.item-stock.in-stock {
  color: #67c23a;
}

.item-stock.low-stock {
  color: #e6a23c;
}

.item-stock.out-of-stock {
  color: #f56c6c;
}

.item-controls {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}

.quantity-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.quantity-display {
  min-width: 30px;
  text-align: center;
  font-weight: 600;
}

.item-subtotal {
  font-weight: 600;
  color: #e74c6c;
}

.remove-btn {
  color: #f56c6c;
}

/* 订单汇总 */
.order-summary {
  margin-top: 20px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
}

.summary-item.total {
  font-size: 18px;
  font-weight: 700;
  color: #e74c3c;
  border-top: 1px solid #dee2e6;
  padding-top: 8px;
  margin-top: 8px;
}

.create-order-btn {
  margin-top: 20px;
}

.submit-btn {
  width: 100%;
  border-radius: 12px;
  font-weight: 600;
  font-size: 16px;
  padding: 16px;
}

/* ========== 响应式设计 - 移动端优化 ========== */
@media (max-width: 1024px) {
  .sales-create-modern {
    padding: 16px;
  }
}

@media (max-width: 768px) {
  .sales-create-modern {
    padding: 12px;
    padding-bottom: 80px; /* 底部导航栏空间 */
  }

  /* 页面头部 */
  .page-header {
    padding: 16px;
    margin-bottom: 16px;
    border-radius: 16px;
  }

  .header-content {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }

  .page-title {
    font-size: 22px;
  }
  
  .page-subtitle {
    font-size: 13px;
  }
  
  .header-actions {
    width: 100%;
    justify-content: center;
  }
  
  .header-actions .el-button {
    flex: 1;
  }
  
  /* 卡片样式 */
  .form-card,
  .search-card,
  .cart-card {
    border-radius: 16px;
    margin-bottom: 16px;
  }
  
  .card-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  /* 客户表单 */
  .customer-form .el-row {
    margin-bottom: 0;
  }
  
  .customer-form .el-col {
    margin-bottom: 0;
  }
  
  .modern-form-item {
    margin-bottom: 16px;
  }
  
  /* 搜索区域 */
  .search-filters {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
    width: 100%;
  }
  
  .search-filters .el-checkbox {
    margin: 0;
  }
  
  .search-filters .el-select {
    width: 100%;
  }
  
  .modern-search-input :deep(.el-input__wrapper) {
    padding: 12px 16px;
  }

  /* 搜索结果 */
  .search-result-item {
    padding: 10px;
  }
  
  .product-image {
    width: 45px;
    height: 45px;
    margin-right: 10px;
  }
  
  .product-name {
    font-size: 13px;
  }
  
  .product-details {
    font-size: 11px;
    flex-wrap: wrap;
    gap: 6px;
  }
  
  .product-meta {
    font-size: 10px;
    flex-wrap: wrap;
  }
  
  /* 推荐商品 */
  .recommendations-section {
    margin-top: 16px;
    padding-top: 16px;
  }
  
  .recommendation-grid {
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
    gap: 10px;
  }
  
  .recommendation-card {
    padding: 10px;
    border-radius: 10px;
  }
  
  .recommendation-card .product-image {
    width: 50px;
    height: 50px;
    margin: 0 auto 6px;
  }
  
  .recommendation-card .product-name {
    font-size: 11px;
  }
  
  .recommendation-card .product-price {
    font-size: 13px;
  }

  /* 购物车 */
  .cart-content {
    max-height: none;
  }
  
  .cart-item {
    flex-direction: column;
    align-items: stretch;
    padding: 12px;
    border-radius: 10px;
  }
  
  .item-image {
    width: 60px;
    height: 60px;
    margin: 0 auto 10px;
  }
  
  .item-details {
    text-align: center;
    margin-bottom: 10px;
  }
  
  .item-name {
    font-size: 13px;
  }
  
  .item-meta {
    justify-content: center;
    font-size: 11px;
  }

  .item-controls {
    align-items: center;
    flex-direction: row;
    justify-content: space-between;
    gap: 10px;
    padding-top: 10px;
    border-top: 1px dashed #e2e8f0;
  }
  
  .quantity-control {
    gap: 10px;
  }
  
  .quantity-display {
    font-size: 16px;
    min-width: 40px;
  }
  
  .item-subtotal {
    font-size: 16px;
  }

  /* 订单汇总 */
  .order-summary {
    padding: 16px;
    border-radius: 10px;
  }
  
  .summary-item {
    font-size: 13px;
  }
  
  .summary-item.total {
    font-size: 16px;
  }

  /* 创建订单按钮 */
  .submit-btn {
    padding: 14px;
    font-size: 15px;
    border-radius: 10px;
  }
  
  /* 空购物车 */
  .empty-cart {
    padding: 30px 16px;
  }
  
  .empty-text {
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .page-header {
    padding: 14px;
  }
  
  .page-title {
    font-size: 20px;
  }
  
  .header-actions {
    flex-direction: column;
    gap: 8px;
  }
  
  .header-actions .el-button {
    width: 100%;
  }

  .product-details,
  .product-meta {
    flex-direction: column;
    gap: 2px;
    align-items: flex-start;
  }

  .item-meta {
    flex-direction: column;
    gap: 4px;
  }
  
  .recommendation-grid {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .recommendation-card .product-image {
    width: 40px;
    height: 40px;
  }
  
  .recommendation-card .product-name {
    font-size: 10px;
  }
  
  .recommendation-card .product-price {
    font-size: 12px;
  }
  
  .recommendation-card .product-stock {
    font-size: 9px;
  }
  
  /* 购物车浮动显示 */
  .cart-card {
    position: fixed;
    bottom: 70px;
    left: 10px;
    right: 10px;
    max-height: 50vh;
    z-index: 100;
    box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);
    display: none;
  }
  
  .cart-card.show {
    display: block;
  }
}
</style>
