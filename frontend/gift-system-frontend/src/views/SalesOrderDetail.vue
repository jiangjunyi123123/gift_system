<!-- src/views/sales/SalesOrderDetail.vue -->
<template>
  <div class="order-detail-modern">
    <!-- 椤甸潰澶撮儴 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-text">
          <div class="breadcrumb">
            <el-breadcrumb separator="/">
              <el-breadcrumb-item :to="{ path: '/dashboard' }">宸ヤ綔鍙?/el-breadcrumb-item>
              <el-breadcrumb-item :to="{ path: '/sales/orders' }">閿€鍞鍗?/el-breadcrumb-item>
              <el-breadcrumb-item>璁㈠崟璇︽儏</el-breadcrumb-item>
            </el-breadcrumb>
          </div>
          <h1 class="page-title">馃搫 璁㈠崟璇︽儏</h1>
          <p class="page-subtitle">璁㈠崟鍙? {{ orderData.order_number }}</p>
        </div>
        <div class="header-actions">
          <el-button
            :icon="Printer"
            @click="printOrder"
            class="action-btn"
          >
            鎵撳嵃璁㈠崟
          </el-button>
          <el-button
            :icon="Edit"
            @click="editOrder"
            v-if="orderData.status === 'draft'"
            class="action-btn"
          >
            缂栬緫璁㈠崟
          </el-button>
          <el-button
            :icon="Refresh"
            @click="refreshData"
            :loading="loading"
            class="action-btn"
          >
            鍒锋柊
          </el-button>
          <el-button
            :icon="Back"
            @click="goBack"
            class="action-btn"
          >
            杩斿洖
          </el-button>
        </div>
      </div>
    </div>

    <div class="main-content">
      <el-row :gutter="24">
        <!-- 宸︿晶璁㈠崟淇℃伅 -->
        <el-col :xs="24" :lg="16">
          <!-- 璁㈠崟鐘舵€佸崱鐗?-->
          <el-card class="status-card" shadow="hover">
            <div class="status-timeline">
              <div
                v-for="step in orderSteps"
                :key="step.status"
                class="status-step"
                :class="{
                  'active': isStepActive(step.status),
                  'completed': isStepCompleted(step.status)
                }"
              >
                <div class="step-icon">
                  <el-icon v-if="isStepCompleted(step.status)">
                    <CircleCheck />
                  </el-icon>
                  <el-icon v-else-if="isStepActive(step.status)">
                    <Loading />
                  </el-icon>
                  <el-icon v-else>
                    <Clock />
                  </el-icon>
                </div>
                <div class="step-content">
                  <div class="step-title">{{ step.title }}</div>
                  <div class="step-desc">{{ step.description }}</div>
                  <div class="step-time" v-if="step.time">{{ step.time }}</div>
                </div>
              </div>
            </div>

            <!-- 鐘舵€佹搷浣滄寜閽?-->
            <div class="status-actions" v-if="orderData.status !== 'completed' && orderData.status !== 'cancelled'">
              <el-button
                type="primary"
                @click="updateOrderStatus('confirmed')"
                v-if="orderData.status === 'draft'"
                :loading="statusLoading"
              >
                <el-icon><Check /></el-icon>
                纭璁㈠崟
              </el-button>
              <el-button
                type="success"
                @click="updateOrderStatus('paid')"
                v-if="orderData.status === 'confirmed'"
                :loading="statusLoading"
              >
                <el-icon><Money /></el-icon>
                鏍囪宸叉敮浠?
              </el-button>
              <el-button
                type="warning"
                @click="updateOrderStatus('delivered')"
                v-if="orderData.status === 'paid'"
                :loading="statusLoading"
              >
                <el-icon><Van /></el-icon>
                鏍囪宸插彂璐?
              </el-button>
              <el-button
                type="success"
                @click="updateOrderStatus('completed')"
                v-if="orderData.status === 'delivered'"
                :loading="statusLoading"
              >
                <el-icon><CircleCheck /></el-icon>
                瀹屾垚璁㈠崟
              </el-button>
              <el-button
                type="danger"
                @click="updateOrderStatus('cancelled')"
                v-if="orderData.status !== 'cancelled'"
                :loading="statusLoading"
              >
                <el-icon><Close /></el-icon>
                鍙栨秷璁㈠崟
              </el-button>
            </div>
          </el-card>

          <!-- 鍟嗗搧娓呭崟鍗＄墖 -->
          <el-card class="products-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><Box /></el-icon>
                  <span class="card-title">鍟嗗搧娓呭崟</span>
                </div>
                <span class="card-subtitle">鍏?{{ orderData.items?.length || 0 }} 浠跺晢鍝?/span>
              </div>
            </template>

            <div class="products-list">
              <div
                v-for="item in orderData.items"
                :key="item.id"
                class="product-item"
              >
                <div class="product-image">
                  <el-image
                    :src="item.product_info?.image_url || '/default-product.png'"
                    :alt="item.product_info?.name"
                    fit="cover"
                    class="product-img"
                  ></el-image>
                </div>
                <div class="product-details">
                  <div class="product-name">{{ item.product_info?.name }}</div>
                  <div class="product-meta">
                    <span class="product-code">璐у彿: {{ item.product_info?.product_code }}</span>
                    <span class="product-spec" v-if="item.specification">
                      瑙勬牸: {{ item.specification }}
                    </span>
                  </div>
                  <div class="product-stock">
                    搴撳瓨: {{ item.product_info?.stock_quantity }}
                    <el-tag
                      size="small"
                      :type="getStockTagType(item.product_info?.stock_quantity)"
                      class="stock-tag"
                    >
                      {{ getStockStatus(item.product_info?.stock_quantity) }}
                    </el-tag>
                  </div>
                </div>
                <div class="product-pricing">
                  <div class="unit-price">楼{{ item.unit_price }}</div>
                  <div class="quantity">脳 {{ item.quantity }}</div>
                  <div class="subtotal">楼{{ item.subtotal }}</div>
                </div>
              </div>
            </div>

            <!-- 璁㈠崟姹囨€?-->
            <div class="order-summary">
              <div class="summary-row">
                <span class="label">鍟嗗搧鏁伴噺:</span>
                <span class="value">{{ totalQuantity }} 浠?/span>
              </div>
              <div class="summary-row">
                <span class="label">鍟嗗搧鎬婚:</span>
                <span class="value">楼{{ orderData.total_amount }}</span>
              </div>
              <div class="summary-row total">
                <span class="label">璁㈠崟鎬婚:</span>
                <span class="value">楼{{ orderData.total_amount }}</span>
              </div>
            </div>
          </el-card>

          <!-- 璁㈠崟澶囨敞 -->
          <el-card class="notes-card" shadow="hover" v-if="orderData.notes">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><Document /></el-icon>
                  <span class="card-title">璁㈠崟澶囨敞</span>
                </div>
              </div>
            </template>
            <div class="notes-content">
              {{ orderData.notes }}
            </div>
          </el-card>
        </el-col>

        <!-- 鍙充晶淇℃伅闈㈡澘 -->
        <el-col :xs="24" :lg="8">
          <!-- 瀹㈡埛淇℃伅鍗＄墖 -->
          <el-card class="customer-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><User /></el-icon>
                  <span class="card-title">瀹㈡埛淇℃伅</span>
                </div>
                <el-tag :type="getCustomerTypeTag(orderData.customer_info?.customer_type)">
                  {{ getCustomerTypeText(orderData.customer_info?.customer_type) }}
                </el-tag>
              </div>
            </template>

            <div class="customer-info">
              <div class="info-item">
                <el-icon><User /></el-icon>
                <span class="label">瀹㈡埛鏄电О:</span>
                <span class="value">{{ orderData.customer_info?.nickname }}</span>
              </div>
              <div class="info-item">
                <el-icon><Phone /></el-icon>
                <span class="label">鑱旂郴鐢佃瘽:</span>
                <span class="value">{{ orderData.customer_info?.phone }}</span>
              </div>
              <div class="info-item">
                <el-icon><Location /></el-icon>
                <span class="label">瀹㈡埛鍦板潃:</span>
                <span class="value">{{ orderData.customer_info?.address || '鏆傛棤鍦板潃' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Van /></el-icon>
                <span class="label">鍙戣揣鏂瑰紡:</span>
                <span class="value">{{ getShippingMethodText(orderData.customer_info?.shipping_method) }}</span>
              </div>
            </div>

            <div class="customer-actions">
              <el-button type="primary" link @click="viewCustomerHistory">
                鏌ョ湅瀹㈡埛鍘嗗彶璁㈠崟
              </el-button>
            </div>
          </el-card>

          <!-- 璁㈠崟淇℃伅鍗＄墖 -->
          <el-card class="order-info-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><InfoFilled /></el-icon>
                  <span class="card-title">璁㈠崟淇℃伅</span>
                </div>
              </div>
            </template>

            <div class="order-info">
              <div class="info-item">
                <span class="label">璁㈠崟鍙?</span>
                <span class="value">{{ orderData.order_number }}</span>
              </div>
              <div class="info-item">
                <span class="label">璁㈠崟鐘舵€?</span>
                <el-tag :type="getStatusTagType(orderData.status)">
                  {{ getStatusText(orderData.status) }}
                </el-tag>
              </div>
              <div class="info-item">
                <span class="label">鍒涘缓鏃堕棿:</span>
                <span class="value">{{ formatDateTime(orderData.created_at) }}</span>
              </div>
              <div class="info-item">
                <span class="label">鍒涘缓浜哄憳:</span>
                <span class="value">{{ orderData.created_by_name }}</span>
              </div>
              <div class="info-item">
                <span class="label">鏈€鍚庢洿鏂?</span>
                <span class="value">{{ formatDateTime(orderData.updated_at) }}</span>
              </div>
            </div>
          </el-card>

          <!-- 鎿嶄綔璁板綍鍗＄墖 -->
          <el-card class="activity-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <div class="header-left">
                  <el-icon class="header-icon"><Clock /></el-icon>
                  <span class="card-title">鎿嶄綔璁板綍</span>
                </div>
              </div>
            </template>

            <div class="activity-list">
              <div
                v-for="activity in activityLogs"
                :key="activity.id"
                class="activity-item"
              >
                <div class="activity-icon">
                  <el-icon><component :is="activity.icon" /></el-icon>
                </div>
                <div class="activity-content">
                  <div class="activity-text">{{ activity.action }}</div>
                  <div class="activity-time">{{ activity.time }}</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 鎵撳嵃妯℃€佹 -->
    <el-dialog
      v-model="printDialogVisible"
      title="鎵撳嵃璁㈠崟"
      width="800px"
      destroy-on-close
    >
      <div class="print-content" ref="printContent">
        <div class="print-header">
          <h2>閿€鍞鍗?/h2>
          <div class="print-info">
            <p>璁㈠崟鍙? {{ orderData.order_number }}</p>
            <p>鏃ユ湡: {{ formatDateTime(orderData.created_at) }}</p>
          </div>
        </div>

        <div class="print-body">
          <!-- 鎵撳嵃鍐呭 -->
          <div class="print-section">
            <h3>瀹㈡埛淇℃伅</h3>
            <p>濮撳悕: {{ orderData.customer_info?.nickname }}</p>
            <p>鐢佃瘽: {{ orderData.customer_info?.phone }}</p>
            <p>鍦板潃: {{ orderData.customer_info?.address }}</p>
          </div>

          <div class="print-section">
            <h3>鍟嗗搧娓呭崟</h3>
            <table class="print-table">
              <thead>
                <tr>
                  <th>鍟嗗搧鍚嶇О</th>
                  <th>瑙勬牸</th>
                  <th>鍗曚环</th>
                  <th>鏁伴噺</th>
                  <th>灏忚</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in orderData.items" :key="item.id">
                  <td>{{ item.product_info?.name }}</td>
                  <td>{{ item.specification || '-' }}</td>
                  <td>楼{{ item.unit_price }}</td>
                  <td>{{ item.quantity }}</td>
                  <td>楼{{ item.subtotal }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="print-total">
            <strong>璁㈠崟鎬婚: 楼{{ orderData.total_amount }}</strong>
          </div>
        </div>

        <div class="print-footer">
          <p>鎰熻阿鎮ㄧ殑鎯犻【锛?/p>
        </div>
      </div>

      <template #footer>
        <el-button @click="printDialogVisible = false">鍙栨秷</el-button>
        <el-button type="primary" @click="handlePrint">鎵撳嵃</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Printer,
  Edit,
  Refresh,
  Back,
  Check,
  Money,
  Van,
  CircleCheck,
  Close,
  Loading,
  Clock,
  Box,
  Document,
  User,
  Phone,
  Location,
  InfoFilled
} from '@element-plus/icons-vue'

import {
  getOrder,
  updateOrder,
  getCustomerOrderHistory
} from '@/api/sales'

const route = useRoute()
const router = useRouter()

// 鍝嶅簲寮忔暟鎹?
const loading = ref(false)
const statusLoading = ref(false)
const printDialogVisible = ref(false)
const printContent = ref(null)

// 璁㈠崟鏁版嵁
const orderData = reactive({
  id: null,
  order_number: '',
  customer_info: {},
  items: [],
  total_amount: 0,
  status: '',
  notes: '',
  created_by_name: '',
  created_at: '',
  updated_at: ''
})

// 鎿嶄綔璁板綍
const activityLogs = ref([
  {
    id: 1,
    action: '璁㈠崟鍒涘缓',
    time: '鍒氬垰',
    icon: 'Plus'
  }
])

// 璁＄畻灞炴€?
const totalQuantity = computed(() => {
  return orderData.items?.reduce((total, item) => total + item.quantity, 0) || 0
})

const orderSteps = computed(() => {
  const steps = [
    { status: 'draft', title: '璁㈠崟鍒涘缓', description: '璁㈠崟宸插垱寤猴紝绛夊緟纭' },
    { status: 'confirmed', title: '璁㈠崟纭', description: '璁㈠崟宸茬‘璁わ紝绛夊緟鏀粯' },
    { status: 'paid', title: '宸叉敮浠?, description: '璁㈠崟宸叉敮浠橈紝鍑嗗鍙戣揣' },
    { status: 'delivered', title: '宸插彂璐?, description: '鍟嗗搧宸插彂鍑? },
    { status: 'completed', title: '宸插畬鎴?, description: '璁㈠崟宸插畬鎴? }
  ]

  // 璁剧疆鏃堕棿
  steps.forEach(step => {
    if (step.status === 'draft') {
      step.time = formatDateTime(orderData.created_at)
    } else if (step.status === orderData.status) {
      step.time = formatDateTime(orderData.updated_at)
    }
  })

  return steps
})

// 鏂规硶
const loadOrderDetail = async () => {
  try {
    loading.value = true
    const orderId = route.params.id

    const response = await getOrder(orderId)
    Object.assign(orderData, response.data)

    // 妯℃嫙鎿嶄綔璁板綍
    generateActivityLogs()

  } catch (error) {
    console.error('鍔犺浇璁㈠崟璇︽儏澶辫触:', error)
    ElMessage.error('鍔犺浇璁㈠崟璇︽儏澶辫触')
  } finally {
    loading.value = false
  }
}

const generateActivityLogs = () => {
  const logs = [
    {
      id: 1,
      action: `璁㈠崟鍒涘缓 - ${orderData.order_number}`,
      time: formatDateTime(orderData.created_at),
      icon: 'Plus'
    }
  ]

  if (orderData.status !== 'draft') {
    logs.push({
      id: 2,
      action: `璁㈠崟鐘舵€佹洿鏂颁负 ${getStatusText(orderData.status)}`,
      time: formatDateTime(orderData.updated_at),
      icon: 'Edit'
    })
  }

  activityLogs.value = logs
}

const updateOrderStatus = async (newStatus) => {
  try {
    statusLoading.value = true

    await ElMessageBox.confirm(
      `纭畾瑕佸皢璁㈠崟鐘舵€佹洿鏂颁负"${getStatusText(newStatus)}"鍚楋紵`,
      '纭鎿嶄綔',
      {
        type: 'warning',
        confirmButtonText: '纭畾',
        cancelButtonText: '鍙栨秷'
      }
    )

    await updateOrder(orderData.id, { status: newStatus })
    ElMessage.success('璁㈠崟鐘舵€佹洿鏂版垚鍔?)
    await loadOrderDetail()

  } catch (error) {
    if (error !== 'cancel') {
      console.error('鏇存柊璁㈠崟鐘舵€佸け璐?', error)
      ElMessage.error('鏇存柊璁㈠崟鐘舵€佸け璐?)
    }
  } finally {
    statusLoading.value = false
  }
}

const editOrder = () => {
  ElMessage.info('缂栬緫璁㈠崟鍔熻兘寮€鍙戜腑')
}

const printOrder = () => {
  printDialogVisible.value = true
}

const handlePrint = () => {
  const printContentHTML = printContent.value.innerHTML
  const printWindow = window.open('', '_blank')

  printWindow.document.write(`
    <!DOCTYPE html>
    <html>
      <head>
        <title>鎵撳嵃璁㈠崟 - ${orderData.order_number}</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 20px; }
          .print-header { text-align: center; margin-bottom: 20px; border-bottom: 2px solid #333; padding-bottom: 10px; }
          .print-section { margin: 15px 0; }
          .print-table { width: 100%; border-collapse: collapse; margin: 10px 0; }
          .print-table th, .print-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
          .print-table th { background-color: #f5f5f5; }
          .print-total { text-align: right; font-size: 18px; margin-top: 20px; padding-top: 10px; border-top: 2px solid #333; }
          .print-footer { text-align: center; margin-top: 30px; color: #666; }
          @media print {
            body { margin: 0; }
            .no-print { display: none; }
          }
        </style>
