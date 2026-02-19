<template>
    <div class="gift-dashboard-modern">
      <!-- 顶部欢迎栏 -->
      <div class="welcome-section">
        <div class="welcome-content">
          <div class="welcome-text">
            <h1 class="welcome-title">🎁 欢迎回来，{{ userStore.userInfo?.username || '伙伴' }}！</h1>
            <p class="welcome-subtitle">今天是{{ currentDate }}，{{ dailyTip }}</p>
          </div>
          <div class="welcome-stats">
            <div class="stat-badge">
              <div class="stat-icon">📦</div>
              <div class="stat-info">
                <div class="stat-value">{{ totalProducts }}</div>
                <div class="stat-label">在售商品</div>
              </div>
            </div>
            <div class="stat-badge">
              <div class="stat-icon">💰</div>
              <div class="stat-info">
                <div class="stat-value">{{ todayOrders }}</div>
                <div class="stat-label">今日订单</div>
              </div>
            </div>
            <div class="stat-badge">
              <div class="stat-icon">📊</div>
              <div class="stat-info">
                <div class="stat-value">¥{{ todayRevenue }}</div>
                <div class="stat-label">今日营收</div>
              </div>
            </div>
          </div>
        </div>
        <el-button type="primary" :icon="Refresh" @click="refreshData" :loading="refreshing" class="refresh-btn">
          刷新数据
        </el-button>
      </div>

      <!-- 主要内容区 -->
      <div class="main-content">
        <el-row :gutter="24">
          <!-- 左侧内容 -->
          <el-col :xs="24" :lg="16">
            <!-- 快捷操作网格 -->
            <el-card class="quick-actions-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <span class="card-title">🚀 快捷操作</span>
                  <span class="card-subtitle">常用功能一键直达</span>
                </div>
              </template>
              <div class="actions-grid">
                <div
                  v-for="action in quickActions"
                  :key="action.name"
                  class="action-card"
                  @click="handleAction(action)"
                  :style="{ '--hover-color': action.color }"
                >
                  <div class="action-bg" :style="{ background: action.color }"></div>
                  <div class="action-content">
                    <div class="action-icon-wrapper">
                      <el-icon class="action-icon"><component :is="action.icon" /></el-icon>
                    </div>
                    <div class="action-details">
                      <div class="action-name">{{ action.name }}</div>
                      <div class="action-desc">{{ action.description }}</div>
                    </div>
                    <div class="action-arrow">
                      <el-icon><ArrowRight /></el-icon>
                    </div>
                  </div>
                </div>
              </div>
            </el-card>

            <!-- 库存预警与热门商品并排 -->
            <el-row :gutter="16" class="combined-section">
              <el-col :xs="24" :lg="12">
                <el-card class="inventory-card" shadow="hover">
                  <template #header>
                    <div class="card-header">
                      <div class="header-left">
                        <el-icon class="header-icon"><Warning /></el-icon>
                        <span class="card-title">库存预警</span>
                      </div>
                      <el-tag type="danger" size="small" v-if="urgentCount > 0">{{ urgentCount }} 个急需处理</el-tag>
                    </div>
                  </template>
                  <div class="inventory-list">
                    <div
                      v-for="item in lowInventoryItems"
                      :key="item.id"
                      class="inventory-item"
                      :class="item.status"
                    >
                      <div class="item-main">
                        <div class="item-name">{{ item.name }}</div>
                        <div class="item-meta">
                          <span class="stock-text">库存: {{ item.currentStock }}</span>
                          <span class="min-stock">安全库存: {{ item.minStock }}</span>
                        </div>
                      </div>
                      <div class="item-status">
                        <el-progress
                          :percentage="Math.min((item.currentStock / item.minStock) * 100, 100)"
                          :show-text="false"
                          :color="getProgressColor(item)"
                        />
                        <el-tag
                          :type="item.status === 'urgent' ? 'danger' : 'warning'"
                          size="small"
                          class="status-tag"
                        >
                          {{ item.status === 'urgent' ? '急需补货' : '需要关注' }}
                        </el-tag>
                      </div>
                    </div>
                    <div class="inventory-empty" v-if="lowInventoryItems.length === 0">
                      <el-icon><CircleCheck /></el-icon>
                      <span>所有商品库存充足</span>
                    </div>
                  </div>
                </el-card>
              </el-col>

              <el-col :xs="24" :lg="12">
                <el-card class="products-card" shadow="hover">
                  <template #header>
                    <div class="card-header">
                      <div class="header-left">
                        <el-icon class="header-icon"><TrendCharts /></el-icon>
                        <span class="card-title">热门商品</span>
                      </div>
                      <el-button
                        type="primary"
                        text
                        size="small"
                        @click="router.push('/products')"
                      >
                        查看全部
                      </el-button>
                    </div>
                  </template>
                  <div class="products-list">
                    <div
                      v-for="(product, index) in hotProducts"
                      :key="product.id"
                      class="product-item"
                    >
                      <div class="product-rank" :class="getRankClass(index + 1)">{{ index + 1 }}</div>
                      <div class="product-info">
                        <div class="product-name">{{ product.name }}</div>
                        <div class="product-sales">
                          <span class="sales-count">{{ product.sales }} 销量</span>
                          <span class="product-trend" :class="product.trend">
                            <el-icon v-if="product.trend === 'up'"><Top /></el-icon>
                            <el-icon v-else><Bottom /></el-icon>
                            {{ product.trend === 'up' ? '上升' : '下降' }}
                          </span>
                        </div>
                      </div>
                      <div class="product-badge" :class="product.trend">
                        {{ product.trend === 'up' ? '热销' : '常规' }}
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </el-col>

          <!-- 右侧边栏 -->
          <el-col :xs="24" :lg="8">
            <!-- 系统状态 -->
            <el-card class="status-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <div class="header-left">
                    <el-icon class="header-icon"><Monitor /></el-icon>
                    <span class="card-title">系统状态</span>
                  </div>
                  <el-tag type="success" size="small">运行正常</el-tag>
                </div>
              </template>
              <div class="status-list">
                <div
                  v-for="status in systemStatus"
                  :key="status.name"
                  class="status-item"
                >
                  <div class="status-icon" :class="status.status">
                    <el-icon><component :is="status.icon" /></el-icon>
                  </div>
                  <div class="status-content">
                    <div class="status-name">{{ status.name }}</div>
                    <div class="status-value" :class="status.status">{{ status.value }}</div>
                  </div>
                  <div class="status-indicator" :class="status.status"></div>
                </div>
              </div>
            </el-card>

            <!-- 最近活动 -->
            <el-card class="activity-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <div class="header-left">
                    <el-icon class="header-icon"><Clock /></el-icon>
                    <span class="card-title">最近活动</span>
                  </div>
                </div>
              </template>
              <div class="activity-list">
                <div
                  v-for="activity in recentActivities"
                  :key="activity.id"
                  class="activity-item"
                >
                  <div class="activity-avatar">
                    <el-avatar :size="32" :src="activity.avatar">
                      {{ activity.user.charAt(0) }}
                    </el-avatar>
                  </div>
                  <div class="activity-content">
                    <div class="activity-text">
                      <span class="user-name">{{ activity.user }}</span>
                      {{ activity.action }}
                    </div>
                    <div class="activity-desc">{{ activity.description }}</div>
                    <div class="activity-time">{{ activity.time }}</div>
                  </div>
                </div>
              </div>
            </el-card>

            <!-- 快捷提示 -->
            <el-card class="tips-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <div class="header-left">
                    <el-icon class="header-icon"><Lightning /></el-icon>
                    <span class="card-title">运营提示</span>
                  </div>
                </div>
              </template>
              <div class="tips-list">
                <div class="tip-item">
                  <el-icon class="tip-icon"><InfoFilled /></el-icon>
                  <span>节假日临近，建议提前备货</span>
                </div>
                <div class="tip-item">
                  <el-icon class="tip-icon"><InfoFilled /></el-icon>
                  <span>检查热门商品库存，避免缺货</span>
                </div>
                <div class="tip-item">
                  <el-icon class="tip-icon"><InfoFilled /></el-icon>
                  <span>及时处理销售订单，提升客户体验</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>
  </template>

  <script setup>
  import { ref, reactive, onMounted, computed } from 'vue'
  import { useRouter } from 'vue-router'
  import { useUserStore } from '@/stores/user'
  import { useAuthStore } from '@/stores/auth'
  import { ElMessage } from 'element-plus'
  import {
    Refresh,
    ShoppingCart,
    Box,
    User,
    Money,
    Plus,
    Edit,
    TrendCharts,
    Setting,
    Top,
    Bottom,
    CircleCheck,
    Warning,
    Monitor,
    Clock,
    Lightning,
    ArrowRight,
    InfoFilled,
    Document,
    DataBoard
  } from '@element-plus/icons-vue'

  const router = useRouter()
  const userStore = useUserStore()
  const authStore = useAuthStore()

  // 响应式数据
  const refreshing = ref(false)
  const totalProducts = ref(89)
  const todayOrders = ref(12)
  const todayRevenue = ref('1,568.00')

  // 计算属性
  const currentDate = computed(() => {
    return new Date().toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      weekday: 'long'
    })
  })

  const dailyTip = computed(() => {
    const tips = [
      '记得及时处理待发货订单哦~',
      '查看一下库存预警，避免缺货影响销售',
      '今日事今日毕，高效工作从整理订单开始',
      '关注热门商品，把握销售机会',
      '优化商品描述，提升客户体验'
    ]
    return tips[new Date().getDate() % tips.length]
  })

  const urgentCount = computed(() => {
    return lowInventoryItems.value.filter(item => item.status === 'urgent').length
  })

  // 库存预警数据
  const lowInventoryItems = ref([
    { id: 1, name: '商务礼品套装', currentStock: 8, minStock: 20, status: 'urgent' },
    { id: 2, name: '定制贺卡', currentStock: 15, minStock: 30, status: 'warning' },
    { id: 3, name: '节日礼篮', currentStock: 5, minStock: 15, status: 'urgent' },
    { id: 4, name: '精品茶叶礼盒', currentStock: 12, minStock: 25, status: 'warning' }
  ])

  // 热门商品数据
  const hotProducts = ref([
    { id: 1, name: '商务礼品套装', sales: 156, trend: 'up' },
    { id: 2, name: '节日礼篮', sales: 142, trend: 'up' },
    { id: 3, name: '定制巧克力礼盒', sales: 128, trend: 'down' },
    { id: 4, name: '精品茶叶', sales: 115, trend: 'up' },
    { id: 5, name: '手工香薰蜡烛', sales: 98, trend: 'up' }
  ])

  // 系统状态数据
  const systemStatus = ref([
    { name: '订单处理', status: 'normal', value: '运行正常', icon: 'ShoppingCart' },
    { name: '库存同步', status: 'normal', value: '已同步', icon: 'Box' },
    { name: '数据备份', status: 'warning', value: '12小时后', icon: 'Document' },
    { name: '系统性能', status: 'normal', value: '优秀', icon: 'DataBoard' }
  ])

  // 最近活动数据 - 更新为销售相关活动
  const recentActivities = ref([
    {
      id: 1,
      user: '销售员A',
      action: '创建了新销售订单',
      description: '订单号: SO-20240120001',
      time: '10:30',
      avatar: ''
    },
    {
      id: 2,
      user: '销售员B',
      action: '完成了订单处理',
      description: '订单: SO-20240120002',
      time: '09:15',
      avatar: ''
    },
    {
      id: 3,
      user: '销售员C',
      action: '添加了新商品',
      description: '商品: 手工香薰蜡烛',
      time: '昨天',
      avatar: ''
    }
  ])

  // 快速操作 - 修正路径指向实际的销售模块
  const quickActions = ref([
    {
      name: '创建订单',
      icon: Plus,
      path: '/sales/create',
      color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      description: '快速创建客户销售订单'
    },
    {
      name: '商品管理',
      icon: Box,
      path: '/products',
      color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      description: '管理商品和库存'
    },
    {
      name: '销售订单',
      icon: ShoppingCart,
      path: '/sales/orders',
      color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      description: '查看和处理销售订单'
    },
    {
      name: '库存总览',
      icon: TrendCharts,
      path: '/inventory/overview',
      color: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
      description: '查看库存统计分析'
    },
    {
      name: '分类管理',
      icon: Document,
      path: '/categories',
      color: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
      description: '管理商品分类'
    },
    {
      name: '系统设置',
      icon: Setting,
      path: '/settings',
      color: 'linear-gradient(135deg, #a8c0ff 0%, #3f2b96 100%)',
      description: '系统配置和管理'
    }
  ])

  // 方法
  const refreshData = async () => {
    refreshing.value = true
    setTimeout(() => {
      ElMessage.success('数据已刷新')
      refreshing.value = false
    }, 1000)
  }

  const handleAction = (action) => {
    if (action.path) {
      router.push(action.path)
    } else {
      ElMessage.info(`功能开发中: ${action.name}`)
    }
  }

  const getProgressColor = (item) => {
    const percentage = (item.currentStock / item.minStock) * 100
    if (percentage < 30) return '#f56c6c'
    if (percentage < 60) return '#e6a23c'
    return '#67c23a'
  }

  const getRankClass = (rank) => {
    if (rank === 1) return 'rank-1'
    if (rank === 2) return 'rank-2'
    if (rank === 3) return 'rank-3'
    return 'rank-other'
  }

  // 初始化
  onMounted(() => {
    if (!userStore.userInfo && !authStore.userInfo) {
      authStore.getUserInfo().catch(console.error)
    }
  })
  </script>

  <style scoped>
  .gift-dashboard-modern {
    padding: 24px;
    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    min-height: 100vh;
  }

  /* 欢迎区域 */
  .welcome-section {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32px;
    padding: 32px;
    background: white;
    border-radius: 20px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .welcome-content {
    display: flex;
    align-items: center;
    gap: 40px;
  }

  .welcome-title {
    font-size: 32px;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 8px 0;
  }

  .welcome-subtitle {
    font-size: 16px;
    color: #718096;
    margin: 0;
  }

  .welcome-stats {
    display: flex;
    gap: 24px;
  }

  .stat-badge {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 20px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.5);
  }

  .stat-icon {
    font-size: 24px;
  }

  .stat-value {
    font-size: 24px;
    font-weight: 700;
    color: #2d3748;
  }

  .stat-label {
    font-size: 14px;
    color: #718096;
  }

  .refresh-btn {
    padding: 12px 24px;
    border-radius: 12px;
    font-weight: 600;
  }

  /* 卡片通用样式 */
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

  .card-subtitle {
    font-size: 14px;
    color: #718096;
  }

  /* 快捷操作卡片 */
  .quick-actions-card {
    margin-bottom: 24px;
    border-radius: 20px;
    border: none;
    overflow: hidden;
  }

  .actions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 16px;
  }

  .action-card {
    position: relative;
    background: white;
    border-radius: 16px;
    padding: 20px;
    cursor: pointer;
    transition: all 0.3s ease;
    border: 1px solid #e2e8f0;
    overflow: hidden;
  }

  .action-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(102, 126, 234, 0.15);
    border-color: var(--hover-color);
  }

  .action-bg {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 4px;
    opacity: 0;
    transition: opacity 0.3s ease;
  }

  .action-card:hover .action-bg {
    opacity: 1;
  }

  .action-content {
    display: flex;
    align-items: center;
    gap: 16px;
    position: relative;
    z-index: 2;
  }

  .action-icon-wrapper {
    width: 56px;
    height: 56px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    color: #667eea;
    font-size: 24px;
  }

  .action-details {
    flex: 1;
  }

  .action-name {
    font-size: 16px;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 4px;
  }

  .action-desc {
    font-size: 12px;
    color: #718096;
  }

  .action-arrow {
    color: #cbd5e0;
    transition: transform 0.3s ease;
  }

  .action-card:hover .action-arrow {
    transform: translateX(4px);
    color: #667eea;
  }

  /* 组合区域 */
  .combined-section {
    margin-bottom: 24px;
  }

  /* 库存预警卡片 */
  .inventory-card,
  .products-card,
  .status-card,
  .activity-card,
  .tips-card {
    border-radius: 20px;
    border: none;
    margin-bottom: 16px;
  }

  .inventory-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 8px;
    transition: all 0.3s ease;
    border: 1px solid transparent;
  }

  .inventory-item:hover {
    background: #f8f9fa;
    border-color: #e2e8f0;
  }

  .inventory-item.urgent {
    background: linear-gradient(135deg, #fff5f5 0%, #fed7d7 100%);
  }

  .inventory-item.warning {
    background: linear-gradient(135deg, #fffaf0 0%, #feebc8 100%);
  }

  .item-main {
    flex: 1;
  }

  .item-name {
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 4px;
  }

  .item-meta {
    display: flex;
    gap: 12px;
    font-size: 12px;
    color: #718096;
  }

  .item-status {
    min-width: 120px;
  }

  .status-tag {
    margin-top: 8px;
  }

  .inventory-empty {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 40px 20px;
    color: #48c78e;
    font-size: 14px;
  }

  /* 热门商品卡片 */
  .products-list {
    padding: 8px 0;
  }

  .product-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    border-radius: 12px;
    transition: all 0.3s ease;
  }

  .product-item:hover {
    background: #f8f9fa;
  }

  .product-rank {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    color: white;
  }

  .rank-1 {
    background: linear-gradient(135deg, #ffd700 0%, #ffb700 100%);
  }

  .rank-2 {
    background: linear-gradient(135deg, #c0c0c0 0%, #a0a0a0 100%);
  }

  .rank-3 {
    background: linear-gradient(135deg, #cd7f32 0%, #b56c2a 100%);
  }

  .rank-other {
    background: #e2e8f0;
    color: #718096;
  }

  .product-info {
    flex: 1;
  }

  .product-name {
    font-weight: 500;
    margin-bottom: 2px;
  }

  .product-sales {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
  }

  .sales-count {
    color: #718096;
  }

  .product-trend {
    display: flex;
    align-items: center;
    gap: 2px;
  }

  .product-trend.up {
    color: #48c78e;
  }

  .product-trend.down {
    color: #f56c6c;
  }

  .product-badge {
    padding: 4px 8px;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 600;
  }

  .product-badge.up {
    background: #48c78e;
    color: white;
  }

  .product-badge.down {
    background: #e2e8f0;
    color: #718096;
  }

  /* 系统状态卡片 */
  .status-list {
    padding: 8px 0;
  }

  .status-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 8px;
    transition: all 0.3s ease;
  }

  .status-item:hover {
    background: #f8f9fa;
  }

  .status-icon {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
  }

  .status-icon.normal {
    background: linear-gradient(135deg, #48c78e 0%, #00a86b 100%);
    color: white;
  }

  .status-icon.warning {
    background: linear-gradient(135deg, #e6a23c 0%, #d9822b 100%);
    color: white;
  }

  .status-content {
    flex: 1;
  }

  .status-name {
    font-weight: 500;
    margin-bottom: 2px;
  }

  .status-value {
    font-size: 12px;
  }

  .status-value.normal {
    color: #48c78e;
  }

  .status-value.warning {
    color: #e6a23c;
  }

  .status-indicator {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }

  .status-indicator.normal {
    background: #48c78e;
  }

  .status-indicator.warning {
    background: #e6a23c;
  }

  /* 最近活动卡片 */
  .activity-list {
    padding: 8px 0;
  }

  .activity-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 16px;
    border-radius: 12px;
    transition: all 0.3s ease;
  }

  .activity-item:hover {
    background: #f8f9fa;
  }

  .activity-content {
    flex: 1;
  }

  .activity-text {
    font-size: 14px;
    color: #2d3748;
    margin-bottom: 4px;
  }

  .user-name {
    font-weight: 600;
    color: #667eea;
  }

  .activity-desc {
    font-size: 12px;
    color: #718096;
    margin-bottom: 4px;
  }

  .activity-time {
    font-size: 11px;
    color: #a0aec0;
  }

  /* 提示卡片 */
  .tips-list {
    padding: 8px 0;
  }

  .tip-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 8px;
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    font-size: 14px;
    color: #2d3748;
  }

  .tip-icon {
    color: #667eea;
    font-size: 16px;
  }

/* ========== 响应式设计 - 移动端优化 ========== */
@media (max-width: 1200px) {
  .welcome-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 20px;
  }

  .welcome-stats {
    width: 100%;
    justify-content: flex-start;
  }
}

@media (max-width: 768px) {
  .gift-dashboard-modern {
    padding: 12px;
    padding-bottom: 80px; /* 底部导航栏空间 */
  }

  /* 欢迎区域 */
  .welcome-section {
    flex-direction: column;
    gap: 16px;
    text-align: center;
    padding: 20px;
    border-radius: 16px;
    margin-bottom: 20px;
  }
  
  .welcome-content {
    width: 100%;
  }
  
  .welcome-text {
    text-align: center;
    margin-bottom: 16px;
  }
  
  .welcome-title {
    font-size: 22px;
    margin-bottom: 4px;
  }
  
  .welcome-subtitle {
    font-size: 13px;
  }

  .welcome-stats {
    justify-content: space-around;
    gap: 12px;
    flex-wrap: wrap;
  }
  
  .stat-badge {
    padding: 12px 14px;
    border-radius: 12px;
    flex: 1;
    min-width: 90px;
    max-width: 110px;
  }
  
  .stat-icon {
    font-size: 20px;
  }
  
  .stat-value {
    font-size: 18px;
  }
  
  .stat-label {
    font-size: 12px;
  }
  
  .refresh-btn {
    width: 100%;
    border-radius: 10px;
  }

  /* 快捷操作网格 */
  .quick-actions-card {
    border-radius: 16px;
    margin-bottom: 16px;
  }
  
  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }
  
  .action-card {
    padding: 14px;
    border-radius: 12px;
  }
  
  .action-content {
    flex-direction: column;
    text-align: center;
    gap: 10px;
  }
  
  .action-icon-wrapper {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    font-size: 20px;
    margin: 0 auto;
  }
  
  .action-details {
    text-align: center;
  }
  
  .action-name {
    font-size: 14px;
  }
  
  .action-desc {
    font-size: 11px;
    display: none; /* 移动端隐藏描述 */
  }
  
  .action-arrow {
    display: none; /* 移动端隐藏箭头 */
  }

  /* 组合区域 */
  .combined-section .el-col {
    margin-bottom: 16px;
  }

  /* 库存卡片 */
  .inventory-card,
  .products-card,
  .status-card,
  .activity-card,
  .tips-card {
    border-radius: 16px;
    margin-bottom: 12px;
  }
  
  .card-header {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .card-title {
    font-size: 16px;
  }

  .inventory-item {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
    padding: 12px;
    border-radius: 10px;
  }

  .item-status {
    min-width: auto;
  }
  
  .item-name {
    font-size: 14px;
  }
  
  .item-meta {
    font-size: 11px;
  }
  
  /* 热门商品 */
  .product-item {
    padding: 10px 12px;
  }
  
  .product-rank {
    width: 24px;
    height: 24px;
    font-size: 11px;
    border-radius: 6px;
  }
  
  .product-name {
    font-size: 13px;
  }
  
  .product-sales {
    font-size: 11px;
  }
  
  .product-badge {
    padding: 3px 6px;
    font-size: 9px;
  }
  
  /* 系统状态 */
  .status-item {
    padding: 12px;
  }
  
  .status-icon {
    width: 36px;
    height: 36px;
    font-size: 16px;
  }
  
  .status-name {
    font-size: 13px;
  }
  
  .status-value {
    font-size: 11px;
  }
  
  /* 最近活动 */
  .activity-item {
    padding: 12px;
  }
  
  .activity-text {
    font-size: 13px;
  }
  
  .activity-desc {
    font-size: 11px;
  }
  
  .activity-time {
    font-size: 10px;
  }
  
  /* 提示卡片 */
  .tip-item {
    padding: 10px 12px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .gift-dashboard-modern {
    padding: 10px;
  }

  .welcome-section {
    padding: 16px;
  }
  
  .welcome-title {
    font-size: 20px;
  }

  .welcome-stats {
    justify-content: center;
  }

  .stat-badge {
    flex-direction: column;
    text-align: center;
    gap: 6px;
    padding: 10px 12px;
    min-width: 80px;
  }
  
  .stat-icon {
    font-size: 18px;
  }
  
  .stat-value {
    font-size: 16px;
  }
  
  .stat-label {
    font-size: 11px;
  }
  
  /* 快捷操作更紧凑 */
  .actions-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  
  .action-card {
    padding: 12px 8px;
  }
  
  .action-icon-wrapper {
    width: 38px;
    height: 38px;
    font-size: 18px;
  }
  
  .action-name {
    font-size: 12px;
  }
  
  /* 库存预警简化 */
  .inventory-item {
    padding: 10px;
  }
  
  .item-name {
    font-size: 13px;
  }
  
  .status-tag {
    font-size: 10px;
    padding: 2px 6px;
  }
  
  /* 隐藏部分内容 */
  .inventory-empty span {
    font-size: 12px;
  }
  
  .product-trend {
    display: none;
  }
}
  </style>
