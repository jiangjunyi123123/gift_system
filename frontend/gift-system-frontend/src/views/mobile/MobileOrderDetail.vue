<template>
  <div class="mobile-order-detail">
    <van-nav-bar
      title="订单详情"
      left-arrow
      @click-left="$router.back()"
      fixed
      placeholder
    />

    <!-- 订单状态 -->
    <div class="status-card" :class="order.status">
      <van-icon :name="getStatusIcon(order.status)" size="32" />
      <div class="status-info">
        <span class="status-text">{{ getStatusText(order.status) }}</span>
        <span class="status-time">{{ formatTime(order.created_at) }}</span>
      </div>
    </div>

    <!-- 销售员信息 -->
    <van-cell-group inset class="info-group">
      <van-cell title="销售员" :value="order.created_by_name || '系统'" icon="manager-o" />
    </van-cell-group>

    <!-- 客户信息 -->
    <van-cell-group inset class="info-group">
      <van-cell title="客户姓名" :value="customerName" icon="user-o" />
      <van-cell 
        v-if="customerPhone" 
        title="联系电话" 
        :value="customerPhone" 
        icon="phone-o"
        is-link
        @click="callCustomer"
      />
      <van-cell 
        v-if="order.wedding_location" 
        title="婚礼地点" 
        :value="order.wedding_location" 
        icon="location-o"
      />
    </van-cell-group>

    <!-- 合同照片 -->
    <van-cell-group inset class="info-group" v-if="order.contract_image_url">
      <van-cell title="合同照片" />
      <div class="contract-image-container">
        <van-image
          :src="order.contract_image_url"
          fit="contain"
          @click="showContractImage = true"
        >
          <template #loading>
            <van-loading type="spinner" />
          </template>
        </van-image>
      </div>
    </van-cell-group>

    <!-- 发货时间 -->
    <van-cell-group inset class="info-group" v-if="order.delivery_date">
      <van-cell 
        title="发货时间" 
        :value="formatDate(order.delivery_date)" 
        icon="calendar-o"
      />
    </van-cell-group>

    <!-- 套餐组合 -->
    <van-cell-group inset class="info-group">
      <van-cell title="套餐组合" />
      <div class="package-combination">
        <div 
          class="package-item" 
          v-for="(item, index) in packageItems" 
          :key="index"
        >
          <div class="package-header">
            <span class="package-name">{{ item.product_name || item.name }}</span>
            <span class="package-price">¥{{ item.price }}</span>
          </div>
          <div class="package-spec" v-if="item.variant_spec || item.specification">
            规格: {{ item.variant_spec || item.specification }}
          </div>
          <div class="package-quantity">
            数量: {{ item.quantity }} 件
          </div>
        </div>
      </div>
    </van-cell-group>

    <!-- 商品明细 -->
    <van-cell-group inset class="info-group">
      <van-cell title="商品明细" />
      <div class="order-items">
        <div class="order-item" v-for="item in order.items" :key="item.id">
          <van-image
            width="64"
            height="64"
            :src="item.product_info?.image_url"
            fit="cover"
            radius="8"
          />
          <div class="item-info">
            <div class="item-name">{{ item.product_info?.name || item.product_name }}</div>
            <div class="item-spec" v-if="item.specification || item.product_info?.specification">
              {{ item.specification || item.product_info?.specification }}
            </div>
            <div class="item-bottom">
              <span class="item-price">¥{{ item.unit_price || item.price }}</span>
              <span class="item-quantity">x{{ item.quantity }}</span>
            </div>
          </div>
        </div>
      </div>
    </van-cell-group>

    <!-- 订单信息 -->
    <van-cell-group inset class="info-group">
      <van-cell title="订单号" :value="order.order_number" />
      <van-cell title="下单时间" :value="formatFullTime(order.created_at)" />
      <van-cell title="商品数量" :value="totalQuantity + ' 件'" />
      <van-cell title="订单金额">
        <template #value>
          <span class="total-amount">¥{{ order.total_amount }}</span>
        </template>
      </van-cell>
    </van-cell-group>

    <!-- 备注 -->
    <van-cell-group inset class="info-group" v-if="order.notes">
      <van-cell title="订单备注" />
      <div class="remark">{{ order.notes }}</div>
    </van-cell-group>

    <!-- 合同照片预览 -->
    <van-image-preview
      v-model:show="showContractImage"
      :images="contractImages"
      :start-position="0"
    />

    <!-- 底部操作 -->
    <van-action-bar v-if="order.status === 'confirmed' || order.status === 'draft'" safe-area-inset-bottom>
      <van-action-bar-icon icon="close" text="取消订单" @click="handleCancel" />
      <van-action-bar-button type="primary" text="确认发货" @click="handleDeliver" />
    </van-action-bar>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showConfirmDialog, showSuccessToast } from 'vant'
import { getOrder, updateOrder } from '@/api/sales.js'

const route = useRoute()
const router = useRouter()

const order = ref({})
const loading = ref(true)
const showContractImage = ref(false)

// 客户信息
const customerName = computed(() => {
  return order.value.customer_info?.nickname || 
         order.value.customer_name || 
         '散客'
})

const customerPhone = computed(() => {
  return order.value.customer_info?.phone || 
         order.value.customer_phone || 
         ''
})

// 合同照片
const contractImages = computed(() => {
  if (order.value.contract_image_url) {
    return [order.value.contract_image_url]
  }
  return []
})

// 套餐组合
const packageItems = computed(() => {
  if (order.value.package_combination && order.value.package_combination.length > 0) {
    return order.value.package_combination
  }
  // 如果没有套餐组合数据，从订单商品生成
  return order.value.items?.map(item => ({
    product_name: item.product_info?.name || item.product_name,
    variant_spec: item.specification,
    price: item.unit_price || item.price,
    quantity: item.quantity
  })) || []
})

// 计算商品总数
const totalQuantity = computed(() => {
  return order.value.items?.reduce((sum, item) => sum + item.quantity, 0) || 0
})

// 状态图标
const getStatusIcon = (status) => {
  const map = {
    draft: 'clock-o',
    confirmed: 'checked',
    paid: 'gold-coin-o',
    delivered: 'logistics',
    completed: 'success',
    cancelled: 'close'
  }
  return map[status] || 'clock-o'
}

// 状态文本
const getStatusText = (status) => {
  const map = {
    draft: '草稿',
    confirmed: '已确认',
    paid: '已支付',
    delivered: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}

// 格式化时间
const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
}

// 格式化完整时间
const formatFullTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return ''
  if (typeof date === 'string') {
    return date
  }
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

// 拨打电话
const callCustomer = () => {
  if (customerPhone.value) {
    window.location.href = `tel:${customerPhone.value}`
  }
}

// 取消订单
const handleCancel = async () => {
  try {
    await showConfirmDialog({
      title: '确认取消',
      message: '确定要取消这个订单吗？'
    })
    
    await updateOrder(order.value.id, { status: 'cancelled' })
    showSuccessToast('订单已取消')
    router.back()
  } catch (error) {
    if (error !== 'cancel') {
      showToast('操作失败')
    }
  }
}

// 确认发货
const handleDeliver = async () => {
  try {
    await showConfirmDialog({
      title: '确认发货',
      message: '确定订单已发货吗？'
    })
    
    await updateOrder(order.value.id, { status: 'delivered' })
    showSuccessToast('已标记为已发货')
    loadOrder()
  } catch (error) {
    if (error !== 'cancel') {
      showToast('操作失败')
    }
  }
}

// 加载订单详情
const loadOrder = async () => {
  try {
    loading.value = true
    const res = await getOrder(route.params.id)
    order.value = res.data
    console.log('订单详情:', order.value)
  } catch (error) {
    console.error('加载订单失败:', error)
    showToast('加载失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadOrder()
})
</script>

<style scoped>
.mobile-order-detail {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 60px;
}

.status-card {
  margin: 12px;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.status-text {
  font-size: 18px;
  font-weight: 600;
}

.status-time {
  font-size: 12px;
  opacity: 0.8;
}

.info-group {
  margin: 12px 0;
}

/* 合同照片 */
.contract-image-container {
  padding: 12px;
  background: #fff;
}

.contract-image-container :deep(.van-image) {
  width: 100%;
  border-radius: 8px;
  cursor: pointer;
}

/* 套餐组合 */
.package-combination {
  padding: 12px;
}

.package-item {
  padding: 12px;
  background: #f7f8fa;
  border-radius: 8px;
  margin-bottom: 8px;
}

.package-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.package-name {
  font-size: 16px;
  font-weight: 600;
  color: #323233;
}

.package-price {
  font-size: 18px;
  font-weight: 700;
  color: #ee0a24;
}

.package-spec {
  font-size: 14px;
  color: #646566;
  margin-bottom: 4px;
}

.package-quantity {
  font-size: 14px;
  color: #969799;
}

/* 商品列表 */
.order-items {
  padding: 12px;
}

.order-item {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebedf0;
}

.order-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.item-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.item-name {
  font-size: 16px;
  font-weight: 600;
  color: #323233;
  margin-bottom: 4px;
}

.item-spec {
  font-size: 12px;
  color: #969799;
  margin-bottom: 8px;
}

.item-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.item-price {
  font-size: 16px;
  font-weight: 600;
  color: #ee0a24;
}

.item-quantity {
  font-size: 14px;
  color: #646566;
}

.total-amount {
  font-size: 18px;
  font-weight: 700;
  color: #ee0a24;
}

.remark {
  padding: 12px;
  color: #646566;
  line-height: 1.6;
}
</style>
