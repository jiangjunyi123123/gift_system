<template>
  <div class="product-manage">
    <!-- 顶部导航 -->
    <van-nav-bar
      title="商品管理"
      left-arrow
      @click-left="$router.back()"
    >
      <template #right>
        <van-icon name="plus" size="20" @click="addProduct" />
      </template>
    </van-nav-bar>

    <!-- 搜索栏 -->
    <van-search
      v-model="searchText"
      placeholder="搜索商品名称或货号"
      @search="handleSearch"
      @clear="handleClear"
    />

    <!-- 商品列表 - 大图模式 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <van-list
        v-model:loading="loading"
        :finished="finished"
        finished-text="没有更多了"
        @load="loadProducts"
      >
        <div class="product-list">
          <div 
            class="product-item" 
            v-for="product in products" 
            :key="product.id"
            @click="showProductActions(product)"
          >
            <!-- 商品大图 -->
            <div class="product-image-container">
              <img 
                v-if="product.image_url"
                :src="product.image_url"
                class="product-image"
                @error="handleImageError"
              />
              <div v-else class="no-image">
                <van-icon name="photo-o" size="48" />
                <span>点击拍照</span>
              </div>
              
              <!-- 库存标签 -->
              <van-tag 
                :type="getStockType(product.stock_quantity)"
                class="stock-badge"
              >
                库存: {{ product.stock_quantity }}
              </van-tag>
            </div>
            
            <!-- 商品信息 -->
            <div class="product-info">
              <div class="product-name">{{ product.name }}</div>
              <div class="product-code">{{ product.product_code }}</div>
              <div class="product-price">
                <span class="price-label">售价:</span>
                <span class="price-value">¥{{ product.price }}</span>
              </div>
            </div>
            
            <!-- 快捷操作按钮 -->
            <div class="quick-actions">
              <van-button 
                size="small" 
                type="primary" 
                icon="edit"
                @click.stop="editPrice(product)"
              >
                改价
              </van-button>
              <van-button 
                size="small" 
                type="success" 
                icon="plus"
                @click.stop="addStock(product)"
              >
                入库
              </van-button>
              <van-button 
                size="small" 
                type="warning" 
                icon="minus"
                @click.stop="reduceStock(product)"
              >
                出库
              </van-button>
            </div>
          </div>
        </div>
      </van-list>
    </van-pull-refresh>

    <!-- 商品操作弹窗 -->
    <van-action-sheet
      v-model:show="showActions"
      :title="currentProduct?.name"
      :actions="productActions"
      @select="onActionSelect"
      cancel-text="取消"
    />

    <!-- 修改价格弹窗 -->
    <van-dialog
      v-model:show="showPriceDialog"
      title="修改价格"
      show-cancel-button
      @confirm="confirmEditPrice"
    >
      <div class="dialog-content">
        <van-field
          v-model="newPrice"
          type="number"
          label="新价格"
          placeholder="请输入新价格"
        >
          <template #button>
            <span>元</span>
          </template>
        </van-field>
        <div class="current-price">
          当前价格: ¥{{ currentProduct?.price }}
        </div>
      </div>
    </van-dialog>

    <!-- 入库弹窗 -->
    <van-dialog
      v-model:show="showStockInDialog"
      title="商品入库"
      show-cancel-button
      @confirm="confirmStockIn"
    >
      <div class="dialog-content">
        <van-field
          v-model="stockQuantity"
          type="digit"
          label="入库数量"
          placeholder="请输入入库数量"
        />
        <div class="current-stock">
          当前库存: {{ currentProduct?.stock_quantity }}
        </div>
      </div>
    </van-dialog>

    <!-- 出库弹窗 -->
    <van-dialog
      v-model:show="showStockOutDialog"
      title="商品出库"
      show-cancel-button
      @confirm="confirmStockOut"
    >
      <div class="dialog-content">
        <van-field
          v-model="stockQuantity"
          type="digit"
          label="出库数量"
          placeholder="请输入出库数量"
        />
        <div class="current-stock">
          当前库存: {{ currentProduct?.stock_quantity }}
        </div>
      </div>
    </van-dialog>

    <!-- 拍照/选图弹窗 -->
    <van-action-sheet
      v-model:show="showImagePicker"
      :actions="imageActions"
      @select="onImageSelect"
      cancel-text="取消"
    />

    <!-- 底部添加按钮 -->
    <div class="fab-button" @click="addProduct">
      <van-icon name="plus" size="24" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showConfirmDialog } from 'vant'
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera'
import productAPI from '@/api/product.js'

const router = useRouter()

// 数据
const products = ref([])
const searchText = ref('')
const loading = ref(false)
const finished = ref(false)
const refreshing = ref(false)
const page = ref(1)
const pageSize = 10

// 当前操作的商品
const currentProduct = ref(null)
const showActions = ref(false)
const showPriceDialog = ref(false)
const showStockInDialog = ref(false)
const showStockOutDialog = ref(false)
const showImagePicker = ref(false)

// 输入值
const newPrice = ref('')
const stockQuantity = ref('')

// 操作菜单
const productActions = [
  { name: '📷 更换图片', action: 'changeImage' },
  { name: '💰 修改价格', action: 'editPrice' },
  { name: '📦 入库', action: 'stockIn' },
  { name: '📤 出库', action: 'stockOut' },
  { name: '✏️ 编辑详情', action: 'edit' },
  { name: '🗑️ 删除商品', action: 'delete', color: '#ee0a24' }
]

// 图片选择菜单
const imageActions = [
  { name: '📷 拍照', action: 'camera' },
  { name: '🖼️ 从相册选择', action: 'gallery' }
]

// 获取库存状态类型
const getStockType = (quantity) => {
  if (quantity <= 0) return 'danger'
  if (quantity <= 10) return 'warning'
  return 'success'
}

// 图片错误处理
const handleImageError = (e) => {
  e.target.style.display = 'none'
}

// 加载商品
const loadProducts = async () => {
  if (refreshing.value) return
  
  try {
    const params = {
      page: page.value,
      page_size: pageSize,
      search: searchText.value || undefined
    }
    
    const res = await productAPI.getProducts(params)
    const newProducts = res.data.products || []
    
    if (page.value === 1) {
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
  page.value = 1
  finished.value = false
  products.value = []
  loadProducts()
}

const handleClear = () => {
  searchText.value = ''
  handleSearch()
}

// 下拉刷新
const onRefresh = () => {
  page.value = 1
  finished.value = false
  loadProducts()
}

// 显示商品操作菜单
const showProductActions = (product) => {
  currentProduct.value = product
  showActions.value = true
}

// 处理操作选择
const onActionSelect = (action) => {
  showActions.value = false
  
  switch (action.action) {
    case 'changeImage':
      showImagePicker.value = true
      break
    case 'editPrice':
      newPrice.value = currentProduct.value.price.toString()
      showPriceDialog.value = true
      break
    case 'stockIn':
      stockQuantity.value = ''
      showStockInDialog.value = true
      break
    case 'stockOut':
      stockQuantity.value = ''
      showStockOutDialog.value = true
      break
    case 'edit':
      router.push(`/m/products/edit/${currentProduct.value.id}`)
      break
    case 'delete':
      deleteProduct()
      break
  }
}

// 图片选择处理
const onImageSelect = async (action) => {
  showImagePicker.value = false
  
  try {
    let source = CameraSource.Camera
    if (action.action === 'gallery') {
      source = CameraSource.Photos
    }
    
    const image = await Camera.getPhoto({
      quality: 80,
      allowEditing: true,
      resultType: CameraResultType.Base64,
      source: source
    })
    
    // 上传图片
    await uploadProductImage(image.base64String)
    
  } catch (error) {
    if (error.message !== 'User cancelled photos app') {
      console.error('获取图片失败:', error)
      showToast('获取图片失败')
    }
  }
}

// 上传商品图片
const uploadProductImage = async (base64String) => {
  try {
    showToast({ type: 'loading', message: '上传中...', duration: 0 })
    
    await productAPI.updateProductImage(currentProduct.value.id, {
      image: `data:image/jpeg;base64,${base64String}`
    })
    
    showSuccessToast('图片更新成功')
    
    // 刷新列表
    onRefresh()
    
  } catch (error) {
    console.error('上传图片失败:', error)
    showToast('上传失败')
  }
}

// 快捷操作
const editPrice = (product) => {
  currentProduct.value = product
  newPrice.value = product.price.toString()
  showPriceDialog.value = true
}

const addStock = (product) => {
  currentProduct.value = product
  stockQuantity.value = ''
  showStockInDialog.value = true
}

const reduceStock = (product) => {
  currentProduct.value = product
  stockQuantity.value = ''
  showStockOutDialog.value = true
}

// 确认修改价格
const confirmEditPrice = async () => {
  const price = parseFloat(newPrice.value)
  if (isNaN(price) || price < 0) {
    showToast('请输入有效价格')
    return
  }
  
  try {
    await productAPI.updateProduct(currentProduct.value.id, { price })
    showSuccessToast('价格已更新')
    
    // 更新本地数据
    const index = products.value.findIndex(p => p.id === currentProduct.value.id)
    if (index !== -1) {
      products.value[index].price = price
    }
  } catch (error) {
    console.error('更新价格失败:', error)
    showToast('更新失败')
  }
}

// 确认入库
const confirmStockIn = async () => {
  const quantity = parseInt(stockQuantity.value)
  if (isNaN(quantity) || quantity <= 0) {
    showToast('请输入有效数量')
    return
  }
  
  try {
    const newQuantity = currentProduct.value.stock_quantity + quantity
    await productAPI.updateProduct(currentProduct.value.id, { 
      stock_quantity: newQuantity 
    })
    showSuccessToast(`入库成功，当前库存: ${newQuantity}`)
    
    // 更新本地数据
    const index = products.value.findIndex(p => p.id === currentProduct.value.id)
    if (index !== -1) {
      products.value[index].stock_quantity = newQuantity
    }
  } catch (error) {
    console.error('入库失败:', error)
    showToast('入库失败')
  }
}

// 确认出库
const confirmStockOut = async () => {
  const quantity = parseInt(stockQuantity.value)
  if (isNaN(quantity) || quantity <= 0) {
    showToast('请输入有效数量')
    return
  }
  
  if (quantity > currentProduct.value.stock_quantity) {
    showToast('出库数量不能大于库存')
    return
  }
  
  try {
    const newQuantity = currentProduct.value.stock_quantity - quantity
    await productAPI.updateProduct(currentProduct.value.id, { 
      stock_quantity: newQuantity 
    })
    showSuccessToast(`出库成功，当前库存: ${newQuantity}`)
    
    // 更新本地数据
    const index = products.value.findIndex(p => p.id === currentProduct.value.id)
    if (index !== -1) {
      products.value[index].stock_quantity = newQuantity
    }
  } catch (error) {
    console.error('出库失败:', error)
    showToast('出库失败')
  }
}

// 删除商品
const deleteProduct = async () => {
  try {
    await showConfirmDialog({
      title: '确认删除',
      message: `确定要删除商品 "${currentProduct.value.name}" 吗？`
    })
    
    await productAPI.deleteProduct(currentProduct.value.id)
    showSuccessToast('删除成功')
    
    // 从列表中移除
    products.value = products.value.filter(p => p.id !== currentProduct.value.id)
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      showToast('删除失败')
    }
  }
}

// 添加商品
const addProduct = () => {
  router.push('/m/products/add')
}

onMounted(() => {
  loadProducts()
})
</script>

<style scoped>
.product-manage {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 80px;
}

.product-list {
  padding: 12px;
}

.product-item {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.product-image-container {
  position: relative;
  width: 100%;
  height: 200px;
  background: #f5f5f5;
}

.product-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #c8c9cc;
}

.no-image span {
  margin-top: 8px;
  font-size: 14px;
}

.stock-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
}

.product-info {
  padding: 12px 16px;
}

.product-name {
  font-size: 16px;
  font-weight: 600;
  color: #323233;
  margin-bottom: 4px;
}

.product-code {
  font-size: 12px;
  color: #969799;
  margin-bottom: 8px;
}

.product-price {
  display: flex;
  align-items: center;
}

.price-label {
  font-size: 14px;
  color: #969799;
  margin-right: 4px;
}

.price-value {
  font-size: 20px;
  font-weight: 700;
  color: #ee0a24;
}

.quick-actions {
  display: flex;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid #f5f5f5;
}

.quick-actions .van-button {
  flex: 1;
}

.dialog-content {
  padding: 16px;
}

.current-price,
.current-stock {
  padding: 8px 16px;
  background: #f7f8fa;
  border-radius: 8px;
  margin-top: 12px;
  font-size: 14px;
  color: #646566;
}

.fab-button {
  position: fixed;
  bottom: 80px;
  right: 20px;
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
  z-index: 100;
}

.fab-button:active {
  transform: scale(0.95);
}
</style>





