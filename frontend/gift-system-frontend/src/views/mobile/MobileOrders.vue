<template>
  <div class="mobile-orders">
    <!-- 搜索和筛选 -->
    <van-sticky>
      <van-search
        v-model="searchText"
        placeholder="搜索订单号、客户名"
        @search="handleSearch"
      />
      <van-tabs v-model:active="activeStatus" @change="handleStatusChange">
        <van-tab title="全部" name="all" />
        <van-tab title="待处理" name="confirmed" />
        <van-tab title="已完成" name="completed" />
        <van-tab title="已取消" name="cancelled" />
      </van-tabs>
    </van-sticky>

    <!-- 订单列表 -->
    <van-pull-refresh v-model="refreshing" @refresh="onRefresh">
      <van-list
        v-model:loading="loading"
        :finished="finished"
        finished-text="没有更多了"
        @load="onLoad"
      >
        <div class="order-list">
          <div 
            class="order-card" 
            v-for="order in orders" 
            :key="order.id"
            @click="goToDetail(order.id)"
          >
            <div class="order-header">
              <span class="order-no">订单号: {{ order.order_number }}</span>
              <van-tag :type="getStatusType(order.status)">
                {{ getStatusText(order.status) }}
              </van-tag>
            </div>
            
            <div class="order-customer">
              <van-icon name="user-o" />
              <span>{{ order.customer_info?.nickname || order.customer_name || '散客' }}</span>
              <span class="order-time">{{ formatTime(order.created_at) }}</span>
            </div>

            <div class="order-items" v-if="order.items && order.items.length">
              <div class="item-preview" v-for="item in order.items.slice(0, 3)" :key="item.id">
                <van-image
                  width="48"
                  height="48"
                  :src="item.product_info?.image_url"
                  fit="cover"
                  radius="6"
                />
              </div>
              <div class="item-more" v-if="order.items.length > 3">
                +{{ order.items.length - 3 }}
              </div>
            </div>

            <div class="order-footer">
              <span class="item-count">共 {{ order.items?.length || 0 }} 件商品</span>
              <span class="order-amount">¥{{ order.total_amount }}</span>
            </div>
          </div>
        </div>
      </van-list>
    </van-pull-refresh>

    <!-- 空状态 -->
    <van-empty v-if="!loading && !orders.length" description="暂无订单" />
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getOrders } from '@/api/sales.js'

const router = useRouter()
const route = useRoute()

// 状态
const searchText = ref('')
const activeStatus = ref('all')
const orders = ref([])
const loading = ref(false)
const finished = ref(false)
const refreshing = ref(false)
const page = ref(1)
const pageSize = 10

// 状态映射
const getStatusType = (status) => {
  const map = {
    draft: 'default',
    confirmed: 'primary',
    paid: 'primary',
    delivered: 'success',
    completed: 'success',
    cancelled: 'default',
    // 兼容旧状态
    pending: 'warning',
    processing: 'primary'
  }
  return map[status] || 'default'
}

const getStatusText = (status) => {
  const map = {
    draft: '草稿',
    confirmed: '已确认',
    paid: '已支付',
    delivered: '已发货',
    completed: '已完成',
    cancelled: '已取消',
    // 兼容旧状态
    pending: '待处理',
    processing: '处理中'
  }
  return map[status] || status
}

// 格式化时间
const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
}

// 加载订单
const loadOrders = async (reset = false) => {
  if (reset) {
    page.value = 1
    orders.value = []
    finished.value = false
  }

  loading.value = true

  try {
    const params = {
      page: page.value,
      page_size: pageSize,
      search: searchText.value || undefined,
      status: activeStatus.value !== 'all' ? activeStatus.value : undefined
    }

    const res = await getOrders(params)
    console.log('📋 订单 API 响应:', res.data)
    // 修复：API 返回的是 results 而不是 orders
    const newOrders = res.data.results || res.data.orders || []
    console.log('📋 解析后的订单数量:', newOrders.length)

    if (reset) {
      orders.value = newOrders
    } else {
      orders.value.push(...newOrders)
    }

    if (newOrders.length < pageSize) {
      finished.value = true
    } else {
      page.value++
    }
  } catch (error) {
    console.error('加载订单失败:', error)
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

// 搜索
const handleSearch = () => {
  loadOrders(true)
}

// 状态筛选
const handleStatusChange = () => {
  loadOrders(true)
}

// 下拉刷新
const onRefresh = () => {
  loadOrders(true)
}

// 加载更多
const onLoad = () => {
  if (!finished.value) {
    loadOrders()
  }
}

// 跳转详情
const goToDetail = (id) => {
  router.push(`/m/orders/${id}`)
}

// 监听路由变化，如果有 refresh 参数则刷新
watch(() => route.query.refresh, (refresh) => {
  if (refresh === 'true') {
    loadOrders(true)
    // 清除 query 参数
    router.replace({ path: route.path })
  }
})

onMounted(() => {
  // 如果从开单页面跳转过来，自动刷新
  if (route.query.refresh === 'true') {
    loadOrders(true)
    router.replace({ path: route.path })
  } else {
    loadOrders(true)
  }
})
</script>

<style scoped>
.mobile-orders {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 60px;
}

.order-list {
  padding: 12px;
}

.order-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.order-no {
  font-size: 14px;
  color: #323233;
  font-weight: 500;
}

.order-customer {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #646566;
  margin-bottom: 12px;
}

.order-time {
  margin-left: auto;
  color: #969799;
}

.order-items {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebedf0;
}

.item-more {
  width: 48px;
  height: 48px;
  background: #f7f8fa;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #969799;
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.item-count {
  font-size: 13px;
  color: #969799;
}

.order-amount {
  font-size: 18px;
  font-weight: 600;
  color: #ee0a24;
}
</style>

