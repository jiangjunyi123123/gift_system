<template>
  <div class="mobile-product-detail">
    <van-nav-bar
      title="商品详情"
      left-arrow
      @click-left="$router.back()"
      fixed
      placeholder
    />

    <!-- 商品图片 -->
    <van-image
      width="100%"
      height="300"
      :src="product.image_url || product.image"
      fit="cover"
    >
      <template v-slot:error>
        <div class="image-error">
          <van-icon name="photo-o" size="64" color="#dcdee0" />
        </div>
      </template>
    </van-image>

    <!-- 商品信息 -->
    <div class="product-info">
      <div class="price-row">
        <span class="price">¥{{ product.price }}</span>
        <van-tag v-if="product.stock_quantity === 0" type="danger">缺货</van-tag>
        <van-tag v-else-if="product.stock_quantity < 10" type="warning">库存紧张</van-tag>
      </div>
      <h1 class="product-name">{{ product.name }}</h1>
      <p class="product-code">货号：{{ product.product_code }}</p>
    </div>

    <!-- 规格信息 -->
    <van-cell-group inset class="info-group">
      <van-cell title="规格" :value="product.specification || '无'" />
      <van-cell title="品牌" :value="product.brand || '无'" />
      <van-cell title="单位" :value="product.unit || '个'" />
      <van-cell title="分类" :value="product.category_full_path || '未分类'" />
      <van-cell title="库存" :value="product.stock_quantity + ' ' + (product.unit || '个')" />
    </van-cell-group>

    <!-- 商品描述 -->
    <van-cell-group inset class="info-group" v-if="product.description">
      <van-cell title="商品描述" />
      <div class="description">{{ product.description }}</div>
    </van-cell-group>

    <!-- 底部操作栏 -->
    <van-action-bar safe-area-inset-bottom>
      <van-action-bar-icon icon="edit" text="编辑" @click="handleEdit" />
      <van-action-bar-icon icon="delete-o" text="删除" @click="handleDelete" />
      <van-action-bar-button type="primary" text="加入开单" @click="handleAddToSale" />
    </van-action-bar>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showConfirmDialog, showSuccessToast } from 'vant'
import productAPI from '@/api/product.js'

const route = useRoute()
const router = useRouter()

const product = ref({})
const loading = ref(true)

// 加载商品详情
const loadProduct = async () => {
  try {
    const res = await productAPI.getProduct(route.params.id)
    product.value = res.data
  } catch (error) {
    showToast('加载失败')
  } finally {
    loading.value = false
  }
}

// 编辑
const handleEdit = () => {
  router.push(`/m/products/edit/${product.value.id}`)
}

// 删除
const handleDelete = async () => {
  try {
    await showConfirmDialog({
      title: '确认删除',
      message: `确定要删除商品 "${product.value.name}" 吗？`
    })
    
    await productAPI.deleteProduct(product.value.id)
    showSuccessToast('删除成功')
    router.back()
  } catch (error) {
    if (error !== 'cancel') {
      showToast('删除失败')
    }
  }
}

// 加入开单
const handleAddToSale = () => {
  // 存储到本地，跳转开单页面
  const saleProduct = {
    id: product.value.id,
    name: product.value.name,
    price: product.value.price,
    image_url: product.value.image_url,
    stock_quantity: product.value.stock_quantity
  }
  localStorage.setItem('saleProduct', JSON.stringify(saleProduct))
  router.push('/m/sale')
  showToast('已添加到开单')
}

onMounted(() => {
  loadProduct()
})
</script>

<style scoped>
.mobile-product-detail {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 60px;
}

.image-error {
  width: 100%;
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
}

.product-info {
  background: #fff;
  padding: 16px;
}

.price-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.price {
  font-size: 28px;
  font-weight: 600;
  color: #ee0a24;
}

.product-name {
  font-size: 18px;
  font-weight: 500;
  color: #323233;
  margin: 0 0 8px;
  line-height: 1.4;
}

.product-code {
  font-size: 14px;
  color: #969799;
  margin: 0;
}

.info-group {
  margin: 12px 16px;
  border-radius: 12px;
  overflow: hidden;
}

.description {
  padding: 12px 16px;
  font-size: 14px;
  color: #646566;
  line-height: 1.6;
  background: #fff;
}

:deep(.van-action-bar) {
  bottom: 50px;
}

:deep(.van-action-bar-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
</style>





