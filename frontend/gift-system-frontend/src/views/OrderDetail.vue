<template>
  <div class="order-detail">
    <!-- 鍔犺浇鐘舵€?-->
    <div class="loading-state" v-if="loading">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 璁㈠崟澶撮儴淇℃伅 -->
    <div class="detail-header" v-else-if="order.id">
      <div class="header-main">
        <h2 class="order-title">璁㈠崟璇︽儏</h2>
        <div class="order-meta">
          <div class="meta-item">
            <span class="label">璁㈠崟鍙?</span>
            <span class="value">{{ order.order_number }}</span>
          </div>
          <div class="meta-item">
            <span class="label">鍒涘缓鏃堕棿:</span>
            <span class="value">{{ formatTime(order.created_at) }}</span>
          </div>
          <div class="meta-item">
            <span class="label">鏇存柊鏃堕棿:</span>
            <span class="value">{{ formatTime(order.updated_at) }}</span>
          </div>
          <div class="meta-item">
            <span class="label">閿€鍞憳:</span>
            <span class="value">{{ order.created_by_name || '绯荤粺' }}</span>
          </div>
        </div>
      </div>
      <div class="header-status">
        <el-tag :type="getStatusType(order.status)" size="large">
          {{ order.status_display || getStatusText(order.status) }}
        </el-tag>
        <el-tag
          v-if="order.has_inventory_warning"
          type="warning"
          size="large"
          style="margin-left: 8px;"
        >
          搴撳瓨璀﹀憡
        </el-tag>
        <el-tag
          v-if="order.allow_preorder"
          type="info"
          size="large"
          style="margin-left: 8px;"
        >
          鍏佽棰勫敭
        </el-tag>
      </div>
    </div>

    <!-- 瀹㈡埛淇℃伅 -->
    <el-card class="info-card" shadow="never" v-if="order.id">
      <template #header>
        <div class="card-header">
          <el-icon><User /></el-icon>
          <span>瀹㈡埛淇℃伅</span>
          <el-tag
            v-if="order.customer_info"
            type="success"
            size="small"
          >
            宸插叧鑱斿鎴?
          </el-tag>
        </div>
      </template>
      <div class="customer-details">
        <div class="detail-row">
          <div class="detail-item">
            <span class="label">瀹㈡埛鏄电О:</span>
            <span class="value">{{ order.customer_info?.nickname || order.customer_nickname || '鏈～鍐? }}</span>
          </div>
          <div class="detail-item">
            <span class="label">鑱旂郴鐢佃瘽:</span>
            <span class="value">{{ order.customer_info?.phone || order.customer_phone || '鏈～鍐? }}</span>
          </div>
          <div class="detail-item" v-if="order.customer_info">
            <span class="label">瀹㈡埛绫诲瀷:</span>
            <span class="value">
              <el-tag :type="getCustomerTypeTag(order.customer_info.customer_type)" size="small">
                {{ getCustomerTypeText(order.customer_info.customer_type) }}
              </el-tag>
            </span>
          </div>
        </div>
        <div class="detail-row" v-if="order.customer_info?.address || order.customer_info?.shipping_method">
          <div class="detail-item" v-if="order.customer_info.address">
            <span class="label">瀹㈡埛鍦板潃:</span>
            <span class="value">{{ order.customer_info.address }}</span>
          </div>
          <div class="detail-item" v-if="order.customer_info.shipping_method">
            <span class="label">鍙戣揣鏂瑰紡:</span>
            <span class="value">{{ getShippingMethodText(order.customer_info.shipping_method) }}</span>
          </div>
        </div>
        <div class="customer-preferences" v-if="order.customer_info?.preferences">
          <div class="preferences-label">瀹㈡埛鍋忓ソ:</div>
          <div class="preferences-tags">
            <el-tag
              v-for="(value, key) in order.customer_info.preferences"
              :key="key"
              size="small"
              type="info"
            >
              {{ key }}: {{ value }}
            </el-tag>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 璁㈠崟鍟嗗搧 -->
    <el-card class="info-card" shadow="never" v-if="order.id">
      <template #header>
        <div class="card-header">
          <el-icon><ShoppingBag /></el-icon>
          <span>璁㈠崟鍟嗗搧</span>
          <span class="item-count">鍏?{{ getTotalQuantity() }} 浠跺晢鍝?/span>
        </div>
      </template>
      <div class="order-items-detail">
        <div
          v-for="(item, index) in order.items"
          :key="item.id || index"
          class="order-item-detail"
          :class="{
            'has-warning': item.is_out_of_stock || item.is_over_stock,
            'out-of-stock': item.is_out_of_stock,
            'over-stock': item.is_over_stock
          }"
        >
          <div class="item-main">
            <div class="item-image">
              <img
                v-if="item.product_info?.image_url || item.image_url"
                :src="item.product_info?.image_url || item.image_url"
                :alt="item.product_info?.name || item.product_name"
                @error="handleImageError"
              />
              <div v-else class="image-placeholder">
                <el-icon><Picture /></el-icon>
              </div>
            </div>
            <div class="item-info">
              <div class="item-name">{{ item.product_info?.name || item.product_name }}</div>
              <div class="item-spec" v-if="item.specification">
                {{ item.specification }}
              </div>
              <div class="item-code" v-if="item.product_info?.product_code || item.product_code">
                璐у彿: {{ item.product_info?.product_code || item.product_code }}
              </div>
              <div class="item-stock-info" v-if="item.is_out_of_stock || item.is_over_stock">
                <el-tag
                  v-if="item.is_out_of_stock"
                  type="danger"
                  size="small"
                >
                  <el-icon><Warning /></el-icon>
                  缂鸿揣
                </el-tag>
                <el-tag
                  v-else-if="item.is_over_stock"
                  type="warning"
                  size="small"
                >
                  <el-icon><InfoFilled /></el-icon>
                  瓒呭嚭搴撳瓨 (搴撳瓨: {{ item.current_stock }})
                </el-tag>
              </div>
            </div>
            <div class="item-quantity-price">
              <div class="quantity">脳{{ item.quantity }}</div>
              <div class="unit-price">楼{{ item.unit_price }}</div>
            </div>
          </div>
          <div class="item-total">
            楼{{ (item.unit_price * item.quantity).toFixed(2) }}
          </div>
        </div>
      </div>

      <!-- 璁㈠崟姹囨€?-->
      <div class="order-summary-section">
        <div class="summary-row">
          <span class="label">鍟嗗搧鏁伴噺:</span>
          <span class="value">{{ getTotalQuantity() }} 浠?/span>
        </div>
        <div class="summary-row">
          <span class="label">鍟嗗搧鎬婚:</span>
          <span class="value">楼{{ order.total_amount }}</span>
        </div>
        <div class="summary-row total">
          <span class="label">璁㈠崟鎬婚:</span>
          <span class="value total-amount">楼{{ order.total_amount }}</span>
        </div>
      </div>
    </el-card>

    <!-- 搴撳瓨璀﹀憡姹囨€?-->
    <el-card
      v-if="hasInventoryWarning && order.id"
      class="warning-card"
      shadow="never"
    >
      <template #header>
        <div class="card-header">
          <el-icon><Warning /></el-icon>
          <span>搴撳瓨鎻愰啋</span>
        </div>
      </template>
      <div class="warning-content">
        <div class="warning-text">
          姝よ鍗曞寘鍚?{{ outOfStockCount }} 浠剁己璐у晢鍝佸拰 {{ overStockCount }} 浠惰秴搴撳瓨鍟嗗搧
        </div>
        <div class="warning-tip">
          璇峰強鏃跺畨鎺掕ˉ璐ф垨涓庡鎴锋矡閫氳皟鏁磋鍗?
        </div>
        <div class="inventory-stats">
          <div class="stat-item">
            <div class="stat-value">{{ order.items?.length || 0 }}</div>
            <div class="stat-label">鎬诲晢鍝佹暟</div>
          </div>
          <div class="stat-item">
            <div class="stat-value warning">{{ outOfStockCount }}</div>
            <div class="stat-label">缂鸿揣鍟嗗搧</div>
          </div>
          <div class="stat-item">
            <div class="stat-value warning">{{ overStockCount }}</div>
            <div class="stat-label">瓒呭簱瀛樺晢鍝?/div>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 璁㈠崟澶囨敞 -->
    <el-card class="notes-card" shadow="never" v-if="order.notes && order.id">
      <template #header>
        <div class="card-header">
          <el-icon><Comment /></el-icon>
          <span>璁㈠崟澶囨敞</span>
        </div>
      </template>
      <div class="notes-content">
        {{ order.notes }}
      </div>
    </el-card>

    <!-- 璁㈠崟鎿嶄綔璁板綍 -->
    <el-card class="history-card" shadow="never" v-if="orderHistory.length > 0 && order.id">
      <template #header>
        <div class="card-header">
          <el-icon><Clock /></el-icon>
          <span>鎿嶄綔璁板綍</span>
        </div>
      </template>
      <div class="history-list">
        <div
          v-for="record in orderHistory"
          :key="record.id"
          class="history-item"
        >
          <div class="history-content">
            <div class="history-action">{{ record.action }}</div>
            <div class="history-desc" v-if="record.description">
              {{ record.description }}
            </div>
            <div class="history-time">{{ formatTime(record.created_at) }}</div>
          </div>
          <div class="history-operator">
            {{ record.operator }}
          </div>
        </div>
      </div>
    </el-card>

    <!-- 閿欒鐘舵€?-->
    <div class="error-state" v-else-if="error">
      <el-empty description="鍔犺浇璁㈠崟璇︽儏澶辫触">
        <el-button type="primary" @click="loadOrderDetail">
          閲嶆柊鍔犺浇
        </el-button>
      </el-empty>
    </div>

    <!-- 鎿嶄綔鎸夐挳 -->
    <div class="action-buttons" v-if="order.id">
      <el-button
        v-if="canCompleteOrder"
        type="success"
        size="large"
        @click="handleCompleteOrder"
        :icon="CircleCheck"
        :loading="completing"
      >
        鏍囪璁㈠崟瀹屾垚
      </el-button>

      <el-button
        v-if="canCancelOrder"
        type="danger"
        size="large"
        @click="handleCancelOrder"
        :icon="CircleClose"
        :loading="cancelling"
      >
        鍙栨秷璁㈠崟
      </el-button>

      <el-button
        type="primary"
        size="large"
        @click="handleCreateSimilar"
        :icon="CopyDocument"
      >
        鍒涘缓绫讳技璁㈠崟
      </el-button>

      <el-button
        type="info"
        size="large"
        @click="handlePrint"
        :icon="Printer"
      >
        鎵撳嵃璁㈠崟
      </el-button>

      <el-button
        size="large"
        @click="$router.push('/sales/orders')"
      >
        杩斿洖鍒楄〃
      </el-button>
    </div>

    <!-- 瀹屾垚璁㈠崟纭瀵硅瘽妗?-->
    <el-dialog
      v-model="showCompleteDialog"
      title="纭璁㈠崟瀹屾垚"
      width="500px"
      :before-close="handleCompleteClose"
    >
      <div class="confirm-dialog">
        <el-alert
          title="璇风‘璁よ鍗曞凡瀹屾垚鎵€鏈夋祦绋?
          type="success"
          :closable="false"
          show-icon
        >
          <div class="alert-content">
            <p>璁㈠崟瀹屾垚鍚庡皢鏃犳硶淇敼</p>
            <p>璇风‘淇濓細</p>
            <ul>
              <li>鍟嗗搧宸插噯澶囧氨缁?/li>
              <li>瀹㈡埛宸茬‘璁ゆ敹璐?/li>
              <li>娆鹃」宸茬粨娓?/li>
              <li v-if="hasInventoryWarning">搴撳瓨闂宸插Ε鍠勫鐞?/li>
            </ul>
          </div>
        </el-alert>

        <div class="order-preview">
          <h4>璁㈠崟棰勮</h4>
          <div class="preview-content">
            <div class="preview-item">
              <span>璁㈠崟鍙?</span>
              <span>{{ order.order_number }}</span>
            </div>
            <div class="preview-item">
              <span>瀹㈡埛:</span>
              <span>{{ order.customer_info?.nickname || order.customer_nickname || '鏈～鍐? }}</span>
            </div>
            <div class="preview-item">
              <span>鍟嗗搧鏁伴噺:</span>
              <span>{{ getTotalQuantity() }} 浠?/span>
            </div>
            <div class="preview-item">
              <span>瀹炰粯閲戦:</span>
              <span class="preview-amount">楼{{ order.total_amount }}</span>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="showCompleteDialog = false" :disabled="completing">鍙栨秷</el-button>
        <el-button type="success" @click="confirmCompleteOrder" :loading="completing">
          纭瀹屾垚
        </el-button>
      </template>
    </el-dialog>

    <!-- 鍙栨秷璁㈠崟纭瀵硅瘽妗?-->
    <el-dialog
      v-model="showCancelDialog"
      title="鍙栨秷璁㈠崟"
      width="500px"
      :before-close="handleCancelClose"
    >
      <div class="confirm-dialog">
        <el-alert
          title="鍙栨秷璁㈠崟鍚庢棤娉曟仮澶?
          type="warning"
          :closable="false"
          show-icon
        />

        <div class="cancel-reason">
          <h4>鍙栨秷鍘熷洜</h4>
          <el-radio-group v-model="cancelReason">
            <el-radio value="customer">瀹㈡埛鍙栨秷</el-radio>
            <el-radio value="stock">搴撳瓨涓嶈冻</el-radio>
            <el-radio value="price">浠锋牸闂</el-radio>
            <el-radio value="delivery">閰嶉€侀棶棰?/el-radio>
            <el-radio value="other">鍏朵粬鍘熷洜</el-radio>
          </el-radio-group>

          <el-input
            v-if="cancelReason === 'other'"
            v-model="customReason"
            placeholder="璇疯緭鍏ュ叿浣撳師鍥?
            type="textarea"
            :rows="3"
            class="reason-input"
            maxlength="200"
            show-word-limit
          />
        </div>
      </div>

      <template #footer>
        <el-button @click="showCancelDialog = false" :disabled="cancelling">鍙栨秷</el-button>
        <el-button type="danger" @click="confirmCancelOrder" :loading="cancelling">
          纭鍙栨秷
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User,
  ShoppingBag,
  Warning,
  Money,
  Clock,
  CircleCheck,
  CircleClose,
  CopyDocument,
  Printer,
  InfoFilled,
  Picture,
  Comment
} from '@element-plus/icons-vue'
import { getOrder, updateOrder } from '@/api/sales'

const route = useRoute()
const router = useRouter()

// 鍝嶅簲寮忔暟鎹?
const order = ref({})
const loading = ref(false)
const error = ref(false)
const showCompleteDialog = ref(false)
const showCancelDialog = ref(false)
const cancelReason = ref('')
const customReason = ref('')
const completing = ref(false)
const cancelling = ref(false)

// 璁＄畻灞炴€?
const hasInventoryWarning = computed(() => {
  return order.value.has_inventory_warning || outOfStockCount.value > 0 || overStockCount.value > 0
})

const outOfStockCount = computed(() => {
  if (!order.value.items) return 0
  return order.value.items.filter(item => item.is_out_of_stock).length
})

const overStockCount = computed(() => {
  if (!order.value.items) return 0
  return order.value.items.filter(item => item.is_over_stock).length
})

const canCompleteOrder = computed(() => {
  return ['draft', 'confirmed', 'paid', 'delivered'].includes(order.value.status)
})

const canCancelOrder = computed(() => {
  return ['draft', 'confirmed', 'pending'].includes(order.value.status)
})

const orderHistory = computed(() => {
  if (!order.value.id) return []

  const baseHistory = [
    {
      id: 1,
      action: '鍒涘缓璁㈠崟',
      description: `璁㈠崟鍒涘缓锛屾€婚噾棰?楼${order.value.total_amount}`,
      operator: order.value.created_by_name || '绯荤粺',
      created_at: order.value.created_at
    }
  ]

  // 鏍规嵁璁㈠崟鐘舵€佹坊鍔犵浉搴旇褰?
  if (order.value.status === 'completed') {
    baseHistory.push({
      id: 2,
      action: '璁㈠崟瀹屾垚',
      description: '璁㈠崟宸插畬鎴愭墍鏈夋祦绋?,
      operator: order.value.created_by_name || '绯荤粺',
      created_at: order.value.updated_at
    })
  } else if (order.value.status === 'cancelled') {
    baseHistory.push({
      id: 2,
      action: '璁㈠崟鍙栨秷',
      description: order.value.notes || '璁㈠崟宸插彇娑?,
      operator: order.value.created_by_name || '绯荤粺',
      created_at: order.value.updated_at
    })
  }

  return baseHistory
})

// 鏂规硶
const loadOrderDetail = async () => {
  loading.value = true
  error.value = false

  try {
    const orderId = route.params.id
    const response = await getOrder(orderId)

    // 澶勭悊鍝嶅簲鏁版嵁
    if (response && response.data) {
      order.value = response.data
    } else {
      order.value = response
    }

    if (!order.value.id) {
      throw new Error('璁㈠崟鏁版嵁鏍煎紡閿欒')
    }

  } catch (err) {
    console.error('鍔犺浇璁㈠崟璇︽儏澶辫触:', err)
    error.value = true
    ElMessage.error('鍔犺浇璁㈠崟璇︽儏澶辫触')
  } finally {
    loading.value = false
  }
}

const getTotalQuantity = () => {
  if (!order.value.items) return 0
  return order.value.items.reduce((total, item) => total + (item.quantity || 0), 0)
}

const getStatusType = (status) => {
  const types = {
    draft: 'info',
    pending: 'warning',
    confirmed: 'primary',
    paid: 'success',
    delivered: 'success',
    completed: 'success',
    cancelled: 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    draft: '鑽夌',
    pending: '寰呭鐞?,
    confirmed: '宸茬‘璁?,
    paid: '宸叉敮浠?,
    delivered: '宸插彂璐?,
    completed: '宸插畬鎴?,
    cancelled: '宸插彇娑?
  }
  return texts[status] || '鏈煡'
}

const getCustomerTypeText = (type) => {
  const texts = {
    retail: '鏁ｅ',
    vip: 'VIP瀹㈡埛',
    enterprise: '浼佷笟瀹㈡埛'
  }
  return texts[type] || type
}

const getCustomerTypeTag = (type) => {
  const types = {
    retail: '',
    vip: 'warning',
    enterprise: 'success'
  }
  return types[type] || ''
}

const getShippingMethodText = (method) => {
  const methods = {
    pickup: '鍒板簵鑷彁',
    delivery: '閰嶉€佷笂闂?
  }
  return methods[method] || method
}

const formatTime = (timeString) => {
  if (!timeString) return ''
  try {
    return new Date(timeString).toLocaleString('zh-CN')
  } catch (error) {
    return timeString
  }
}

const handleImageError = (event) => {
  event.target.src = '/default-product.png'
}

const handleCompleteOrder = () => {
  showCompleteDialog.value = true
}

const handleCancelOrder = () => {
  showCancelDialog.value = true
}

const handleCreateSimilar = () => {
  router.push({
    path: '/sales/create',
    query: {
      similar: order.value.id
    }
  })
}

const handlePrint = () => {
  // 绠€鍗曠殑鎵撳嵃鍔熻兘
  const printContent = document.querySelector('.order-detail').innerHTML
  const printWindow = window.open('', '_blank')
  printWindow.document.write(`
    <!DOCTYPE html>
    <html>
      <head>
        <title>璁㈠崟鎵撳嵃 - ${order.value.order_number}</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 20px; }
          .print-header { text-align: center; margin-bottom: 20px; }
          .print-section { margin: 15px 0; }
          table { width: 100%; border-collapse: collapse; }
          th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
          th { background-color: #f5f5f5; }
        </style>
