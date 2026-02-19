<template>
  <div class="mobile-sale">
    <!-- 客户信息 -->
    <van-cell-group inset title="客户信息" class="customer-section">
      <van-field
        v-model="customerName"
        label="客户姓名"
        placeholder="请输入客户姓名"
        required
        clearable
      />
      <van-field
        v-model="customerPhone"
        label="联系电话"
        type="tel"
        placeholder="请输入手机号"
        required
        clearable
      />
      <van-field
        v-model="weddingLocation"
        label="婚礼地点"
        placeholder="请输入婚礼地点"
        clearable
      />
    </van-cell-group>

    <!-- 合同照片 -->
    <van-cell-group inset title="合同照片" class="contract-section">
      <div class="contract-image-box" @click="takeContractPhoto">
        <img v-if="contractImage" :src="contractImage" class="contract-image" />
        <div v-else class="contract-placeholder">
          <van-icon name="photograph" size="48" />
          <span>点击拍照合同</span>
        </div>
      </div>
    </van-cell-group>

    <!-- 发货时间 -->
    <van-cell-group inset title="订单信息" class="order-info-section">
      <van-field
        v-model="deliveryDate"
        label="发货时间"
        placeholder="请选择发货时间"
        readonly
        is-link
        @click="showDeliveryDatePicker = true"
      />
    </van-cell-group>

    <!-- 搜索添加商品 -->
    <van-cell-group inset title="添加商品" class="search-section">
      <van-search
        v-model="searchText"
        placeholder="搜索商品名称或货号"
        @search="handleSearch"
        show-action
      >
        <template #action>
          <van-button size="small" type="primary" @click="handleSearch">搜索</van-button>
        </template>
      </van-search>
    </van-cell-group>

    <!-- 搜索结果 -->
    <div class="search-results" v-if="searchResults.length">
      <van-cell-group inset>
        <van-cell
          v-for="product in searchResults"
          :key="product.id"
          :title="product.name"
          @click="handleProductClick(product)"
        >
          <template #icon>
            <van-image
              width="48"
              height="48"
              :src="product.image_url"
              fit="cover"
              radius="6"
              class="search-image"
            />
          </template>
          <template #label>
            <div class="product-label">
              <div class="label-line">
                <span v-if="product.specification" class="spec-tag">
                  <van-tag type="primary" size="small">{{ product.specification }}</van-tag>
                </span>
                <span class="stock-info">库存: {{ product.stock_quantity }}</span>
                <span v-if="product.stock_quantity === 0" class="presale-tag">
                  <van-tag type="warning" size="small">可预售</van-tag>
                </span>
              </div>
              <div class="price-info">¥{{ product.price }}</div>
            </div>
          </template>
          <template #right-icon>
            <van-icon name="add-o" size="24" color="#667eea" />
          </template>
        </van-cell>
      </van-cell-group>
    </div>

    <!-- 商品规格选择弹窗 -->
    <van-popup 
      v-model:show="showVariantPicker" 
      round 
      position="bottom"
      :style="{ height: '60%' }"
      closeable
      close-icon-position="top-right"
    >
      <div class="variant-picker">
        <div class="variant-header">
          <div class="header-content">
            <h3>{{ currentProduct?.name }}</h3>
            <p class="header-subtitle">请选择规格</p>
          </div>
        </div>
        <div class="variant-list" v-if="availableVariants.length > 0">
          <div 
            class="variant-item"
            v-for="variant in availableVariants"
            :key="variant.id"
            @click="selectVariant(variant)"
          >
            <div class="variant-info">
              <div class="variant-spec-wrapper">
                <span class="variant-spec">{{ variant.specification }}</span>
                <van-tag v-if="variant.is_default" type="primary" size="small">默认</van-tag>
              </div>
              <span class="variant-price">¥{{ variant.price }}</span>
            </div>
            <div class="variant-stock">
              <van-tag :type="variant.stock_quantity > 0 ? 'success' : 'danger'" size="small">
                库存: {{ variant.stock_quantity }}
              </van-tag>
            </div>
          </div>
        </div>
        <van-empty v-else description="暂无可用规格" />
      </div>
    </van-popup>

    <!-- 购物车列表 - 显示套餐组合 -->
    <div class="cart-section">
      <van-cell-group inset :title="`套餐组合 (${cartItems.length}项)`">
        <van-swipe-cell v-for="(item, index) in cartItems" :key="`${item.product.id}-${item.variant?.id || 'default'}-${index}`">
          <van-cell :title="item.product.name">
            <template #icon>
              <van-image
                width="48"
                height="48"
                :src="item.product.image_url"
                fit="cover"
                radius="6"
                class="cart-image"
              />
            </template>
            <template #label>
              <div class="cart-item-spec" v-if="item.variant">
                规格: {{ item.variant.specification }}
              </div>
              <div class="cart-item-price">¥{{ item.variant?.price || item.product.price }}</div>
            </template>
            <template #value>
              <van-stepper 
                v-model="item.quantity" 
                :min="1" 
                :max="item.variant?.stock_quantity || item.product.stock_quantity || 999"
                theme="round"
                button-size="22"
              />
            </template>
          </van-cell>
          <template #right>
            <van-button 
              square 
              type="danger" 
              text="删除" 
              class="delete-btn"
              @click="removeFromCart(index)"
            />
          </template>
        </van-swipe-cell>
        <van-empty v-if="!cartItems.length" description="购物车为空，请添加商品" />
      </van-cell-group>
    </div>

    <!-- 发货时间选择器 -->
    <van-popup v-model:show="showDeliveryDatePicker" round position="bottom">
      <van-date-picker
        v-model="deliveryDateValue"
        title="选择发货时间"
        @confirm="confirmDeliveryDate"
        @cancel="showDeliveryDatePicker = false"
      />
    </van-popup>

    <!-- 底部结算栏 -->
    <van-submit-bar
      :price="totalAmount * 100"
      button-text="提交订单"
      :disabled="!cartItems.length || !customerName || !customerPhone"
      @submit="handleSubmit"
      safe-area-inset-bottom
    >
      <template #tip>
        共 <span class="item-count">{{ totalQuantity }}</span> 件商品
      </template>
    </van-submit-bar>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showConfirmDialog } from 'vant'
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera'
import productAPI from '@/api/product.js'
import { createOrder } from '@/api/sales.js'

const router = useRouter()

// 客户信息
const customerName = ref('')
const customerPhone = ref('')
const weddingLocation = ref('')

// 合同照片
const contractImage = ref('')
const contractImageBase64 = ref('')

// 发货时间
const deliveryDate = ref('')
const deliveryDateValue = ref(['2025', '12', '31'])
const showDeliveryDatePicker = ref(false)

// 搜索
const searchText = ref('')
const searchResults = ref([])

// 规格选择
const currentProduct = ref(null)
const showVariantPicker = ref(false)
const availableVariants = ref([])

// 购物车
const cartItems = ref([])

// 计算属性
const totalAmount = computed(() => {
  return cartItems.value.reduce((sum, item) => {
    const price = item.variant?.price || item.product.price
    return sum + (parseFloat(price) * item.quantity)
  }, 0)
})

const totalQuantity = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + item.quantity, 0)
})

// 搜索商品
const handleSearch = async () => {
  if (!searchText.value.trim()) {
    searchResults.value = []
    return
  }

  try {
    const res = await productAPI.getProducts({ 
      search: searchText.value, 
      page_size: 20 
    })
    const products = res.data.results || res.data.products || []
    
    console.log('🔍 搜索结果数量:', products.length)
    
    // 展开规格变体：将每个规格作为独立的商品项显示（与电脑端一致）
    const expandedProducts = []
    
    for (const product of products) {
      // 如果商品有规格变体，展开为多个商品项
      if (product.variants && product.variants.length > 0) {
        for (const variant of product.variants) {
          if (variant.is_active !== false) {
            // 创建展开后的商品项
            const expandedProduct = {
              ...product,
              // 使用原始商品ID，但添加 variant_id 用于标识
              variant_id: variant.id,
              specification: variant.specification,
              price: variant.price,
              stock_quantity: variant.stock_quantity,
              variant: { ...variant }, // 保存完整的规格对象副本
              // 移除 variants 数组，因为已经展开
              variants: undefined
            }
            expandedProducts.push(expandedProduct)
          }
        }
      } else {
        // 没有规格变体，直接添加
        expandedProducts.push(product)
      }
    }
    
    console.log(`✅ 展开后商品数量: ${expandedProducts.length} (原始: ${products.length})`)
    
    searchResults.value = expandedProducts
  } catch (error) {
    console.error('搜索失败:', error)
    showToast('搜索失败')
  }
}

// 处理商品点击
const handleProductClick = (product) => {
  // 如果商品已经有 variant（已展开），直接添加到购物车
  if (product.variant) {
    // 使用保存的 variant 对象
    addToCart(product, product.variant)
  } else if (product.variant_id && product.specification) {
    // 如果有 variant_id 和 specification，构造 variant 对象
    const variant = {
      id: product.variant_id,
      specification: product.specification,
      price: product.price,
      stock_quantity: product.stock_quantity,
      is_default: false,
      is_active: true
    }
    addToCart(product, variant)
  } else if (product.variants && product.variants.length > 0) {
    // 如果有多个规格，显示选择器
    showProductVariants(product)
  } else {
    // 没有规格，直接添加
    addToCart(product, null)
  }
}

// 显示商品规格选择
const showProductVariants = async (product) => {
  currentProduct.value = product
  
  console.log('📦 商品数据:', product)
  console.log('📦 规格变体:', product.variants)
  console.log('📦 规格数量:', product.variants?.length || 0)
  
  // 如果商品数据中没有 variants，尝试获取商品详情
  let productWithVariants = product
  let isLoading = false
  
  if (!product.variants || product.variants.length === 0) {
    try {
      isLoading = true
      showToast({ type: 'loading', message: '加载规格中...', duration: 0 })
      console.log('🔄 获取商品详情以加载规格变体...')
      const res = await productAPI.getProduct(product.id)
      productWithVariants = res.data
      console.log('✅ 商品详情:', productWithVariants)
      console.log('✅ 规格变体:', productWithVariants.variants)
      isLoading = false
    } catch (error) {
      console.error('❌ 获取商品详情失败:', error)
      isLoading = false
      showToast('加载商品详情失败')
    }
  }
  
  // 如果有规格变体，显示选择器
  if (productWithVariants.variants && productWithVariants.variants.length > 0) {
    availableVariants.value = productWithVariants.variants.filter(v => v.is_active !== false)
    console.log('✅ 显示规格选择器，规格数量:', availableVariants.value.length)
    if (availableVariants.value.length > 0) {
      // 延迟一下确保弹窗能正确显示
      setTimeout(() => {
        showVariantPicker.value = true
      }, isLoading ? 300 : 0)
    } else {
      console.log('⚠️ 所有规格都已禁用，直接添加到购物车')
      addToCart(product, null)
    }
  } else {
    // 没有规格变体，直接添加
    console.log('⚠️ 无规格变体，直接添加到购物车')
    addToCart(product, null)
  }
}

// 选择规格
const selectVariant = (variant) => {
  showVariantPicker.value = false
  addToCart(currentProduct.value, variant)
}

// 添加到购物车
const addToCart = (product, variant) => {
  const cartKey = `${product.id}-${variant?.id || 'default'}`
  const existItem = cartItems.value.find(item => {
    const itemKey = `${item.product.id}-${item.variant?.id || 'default'}`
    return itemKey === cartKey
  })
  
  if (existItem) {
    existItem.quantity++
    showToast('数量+1')
  } else {
    cartItems.value.push({
      product: { ...product },
      variant: variant ? { ...variant } : null,
      quantity: 1
    })
    showToast('已添加到套餐组合')
  }
  
  // 清空搜索结果
  searchResults.value = []
  searchText.value = ''
}

// 从购物车移除
const removeFromCart = (index) => {
  cartItems.value.splice(index, 1)
}

// 拍照合同
const takeContractPhoto = async () => {
  try {
    const image = await Camera.getPhoto({
      quality: 80,
      allowEditing: true,
      resultType: CameraResultType.Base64,
      source: CameraSource.Camera
    })
    
    contractImageBase64.value = image.base64String
    contractImage.value = `data:image/jpeg;base64,${image.base64String}`
    showToast('合同照片已保存')
    
  } catch (error) {
    if (error.message !== 'User cancelled photos app') {
      console.error('拍照失败:', error)
      showToast('拍照失败')
    }
  }
}

// 确认发货时间
const confirmDeliveryDate = () => {
  const [year, month, day] = deliveryDateValue.value
  deliveryDate.value = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`
  showDeliveryDatePicker.value = false
}

// 提交订单
const handleSubmit = async () => {
  if (!cartItems.value.length) {
    showToast('请添加商品')
    return
  }

  if (!customerName.value || !customerPhone.value) {
    showToast('请填写客户姓名和电话')
    return
  }

  try {
    await showConfirmDialog({
      title: '确认提交',
      message: `共 ${totalQuantity.value} 件商品，合计 ¥${totalAmount.value.toFixed(2)}`
    })

    // 构建订单数据
    const orderData = {
      customer_data: {
        nickname: customerName.value,
        phone: customerPhone.value,
        customer_type: 'retail',
        shipping_method: 'delivery',
        address: weddingLocation.value || ''
      },
      cart_items: cartItems.value.map(item => ({
        product_id: item.product.id,
        variant_id: item.variant?.id || null,
        specification: item.variant?.specification || item.product.specification || '',
        quantity: item.quantity,
        unit_price: item.variant?.price || item.product.price
      })),
      // 新增字段
      delivery_date: deliveryDate.value || null,
      wedding_location: weddingLocation.value || '',
      package_combination: cartItems.value.map(item => ({
        product_id: item.product.id,
        product_name: item.product.name,
        variant_id: item.variant?.id || null,
        variant_spec: item.variant?.specification || '',
        quantity: item.quantity,
        price: item.variant?.price || item.product.price
      })),
      contract_image_base64: contractImageBase64.value ? `data:image/jpeg;base64,${contractImageBase64.value}` : null
    }

    console.log('📦 提交订单数据:', JSON.stringify(orderData, null, 2))
    
    try {
      const response = await createOrder(orderData)
      console.log('✅ 订单创建成功:', response)
      showSuccessToast('下单成功')
      
      // 清空表单
      cartItems.value = []
      customerName.value = ''
      customerPhone.value = ''
      weddingLocation.value = ''
      deliveryDate.value = ''
      contractImage.value = ''
      contractImageBase64.value = ''
      
      // 跳转到订单列表
      setTimeout(() => {
        router.push({
          path: '/m/orders',
          query: { refresh: 'true' }
        })
      }, 500)
    } catch (apiError) {
      console.error('❌ 订单创建失败:', apiError)
      console.error('❌ 错误详情:', apiError.response?.data || apiError.message)
      const errorMsg = apiError.response?.data?.detail || 
                       apiError.response?.data?.error ||
                       JSON.stringify(apiError.response?.data) ||
                       apiError.message || 
                       '下单失败'
      showToast(errorMsg)
    }

  } catch (error) {
    if (error !== 'cancel') {
      console.error('❌ 其他错误:', error)
      showToast(error.message || '操作失败')
    }
  }
}
</script>

<style scoped>
.mobile-sale {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 100px;
}

.customer-section,
.contract-section,
.order-info-section,
.search-section,
.cart-section {
  margin: 12px 0;
}

/* 合同照片 */
.contract-image-box {
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  margin: 12px;
  min-height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.contract-image {
  width: 100%;
  max-height: 300px;
  object-fit: contain;
  border-radius: 8px;
}

.contract-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #c8c9cc;
  gap: 12px;
}

/* 规格选择器 */
.variant-picker {
  padding: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.variant-header {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}

.header-content h3 {
  margin: 0 0 4px 0;
  font-size: 20px;
  font-weight: 700;
  color: #323233;
}

.header-subtitle {
  margin: 0;
  font-size: 14px;
  color: #969799;
}

.variant-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 4px;
}

.variant-item {
  padding: 16px;
  background: #f7f8fa;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.variant-item:active {
  background: #ebedf0;
  transform: scale(0.98);
}

.variant-item:hover {
  border-color: #667eea;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
}

.variant-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.variant-spec-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.variant-spec {
  font-size: 18px;
  font-weight: 700;
  color: #323233;
}

.variant-price {
  font-size: 22px;
  font-weight: 700;
  color: #ee0a24;
}

.variant-stock {
  display: flex;
  align-items: center;
}

.search-image,
.cart-image {
  margin-right: 12px;
}

/* 商品标签样式 */
.product-label {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label-line {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.spec-tag {
  display: inline-flex;
}

.stock-info {
  font-size: 12px;
  color: #969799;
}

.presale-tag {
  display: inline-flex;
}

.price-info {
  font-size: 16px;
  font-weight: 700;
  color: #ee0a24;
  margin-top: 2px;
}

.cart-item-spec {
  font-size: 12px;
  color: #646566;
  margin-bottom: 4px;
}

.cart-item-price {
  color: #ee0a24;
  font-weight: 600;
}

.delete-btn {
  height: 100%;
}

.item-count {
  color: #ee0a24;
  font-weight: 600;
}

:deep(.van-cell-group__title) {
  padding: 16px 16px 8px;
  font-size: 14px;
  color: #969799;
}

:deep(.van-submit-bar) {
  bottom: 50px;
}

:deep(.van-submit-bar__button) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
</style>
