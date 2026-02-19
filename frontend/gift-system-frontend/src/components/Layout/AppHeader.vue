<template>
  <div class="app-header">
    <!-- 左侧：汉堡菜单按钮 + 系统标题和面包屑 -->
    <div class="header-left">
      <!-- 移动端汉堡菜单按钮 -->
      <el-button
        v-if="isMobile"
        class="hamburger-btn"
        :icon="Fold"
        @click="$emit('toggle-sidebar')"
        circle
      />
      <div class="system-title" @click="goToDashboard">
        <h2>礼品销售系统</h2>
      </div>
      <el-breadcrumb separator="/" class="breadcrumb">
        <el-breadcrumb-item v-for="item in breadcrumbList" :key="item.path">
          <span @click="handleBreadcrumbClick(item)" class="breadcrumb-link">
            {{ item.meta?.title || item.name }}
          </span>
        </el-breadcrumb-item>
      </el-breadcrumb>
    </div>

    <!-- 右侧：用户信息 -->
    <div class="header-right">
      <!-- 消息通知 -->
      <el-dropdown trigger="click" class="header-action">
        <span class="action-item">
          <el-badge :value="unreadCount" :max="99" :hidden="unreadCount === 0">
            <el-icon size="18"><Bell /></el-icon>
          </el-badge>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item>
              <div class="notification-item">
                <el-icon><InfoFilled /></el-icon>
                <span>您有 {{ unreadCount }} 条未读消息</span>
              </div>
            </el-dropdown-item>
            <el-dropdown divided />
            <el-dropdown-item @click="markAllAsRead">
              <el-icon><Check /></el-icon>
              <span>标记全部已读</span>
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <!-- 用户信息 -->
      <el-dropdown trigger="click" class="user-dropdown">
        <span class="user-info">
          <el-avatar :size="32" :src="userAvatar" class="user-avatar">
            {{ userInitials }}
          </el-avatar>
          <span class="user-name">{{ userDisplayName }}</span>
          <el-icon><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="handleProfile">
              <el-icon><User /></el-icon>
              <span>个人资料</span>
            </el-dropdown-item>
            <el-dropdown-item @click="handleSettings">
              <el-icon><Setting /></el-icon>
              <span>账户设置</span>
            </el-dropdown-item>
            <el-dropdown divided />
            <el-dropdown-item @click="handleLogout" divided class="logout-item">
              <el-icon><SwitchButton /></el-icon>
              <span>退出登录</span>
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import {
  Bell,
  User,
  Setting,
  SwitchButton,
  ArrowDown,
  InfoFilled,
  Check,
  Fold
} from '@element-plus/icons-vue'

// Props
const props = defineProps({
  isMobile: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['toggle-sidebar'])

// Store和路由
const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 响应式数据
const unreadCount = ref(3) // 模拟未读消息数量

// 计算属性
const userDisplayName = computed(() => {
  const user = authStore.userInfo
  if (user?.first_name && user?.last_name) {
    return `${user.first_name} ${user.last_name}`
  }
  return user?.username || '用户'
})

const userInitials = computed(() => {
  const name = userDisplayName.value
  if (name.length >= 2) {
    return name.substring(0, 2).toUpperCase()
  }
  return name.charAt(0).toUpperCase()
})

const userAvatar = computed(() => {
  return authStore.userInfo?.profile?.avatar || ''
})

const breadcrumbList = computed(() => {
  const matched = route.matched.filter(item => item.meta && item.meta.title)
  return matched
})

// 方法
const goToDashboard = () => {
  // 如果已经在工作台页面，不进行跳转
  if (route.path === '/dashboard') {
    return
  }

  // 使用平滑滚动到顶部
  if (window.scrollTo) {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  // 跳转到工作台
  router.push('/dashboard')
  ElMessage.success('返回工作台')
}

const handleBreadcrumbClick = (item) => {
  if (item.path && item.path !== route.path) {
    router.push(item.path)
  }
}

const handleProfile = () => {
  router.push('/profile')
}

const handleSettings = () => {
  router.push('/settings')
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要退出登录吗？',
      '退出确认',
      {
        confirmButtonText: '确定退出',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await authStore.logout()
    ElMessage.success('退出成功')
    router.push('/login')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('退出失败')
    }
  }
}

const markAllAsRead = () => {
  unreadCount.value = 0
  ElMessage.success('已标记所有消息为已读')
}
</script>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 20px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  border-bottom: 1px solid #f0f0f0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.system-title {
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 6px;
  transition: all 0.3s ease;
  user-select: none;
}

.system-title:hover {
  background: linear-gradient(135deg, #ecf5ff, #d9ecff);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
}

.system-title:active {
  transform: translateY(0);
  box-shadow: 0 1px 4px rgba(64, 158, 255, 0.2);
}

.system-title h2 {
  margin: 0;
  color: #409EFF;
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(135deg, #409EFF, #66b1ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  transition: all 0.3s ease;
}

.system-title:hover h2 {
  background: linear-gradient(135deg, #66b1ff, #409EFF);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.breadcrumb .breadcrumb-link {
  cursor: pointer;
  color: #666;
  transition: color 0.3s;
}

.breadcrumb .breadcrumb-link:hover {
  color: #409EFF;
}

:deep(.breadcrumb .el-breadcrumb__inner) {
  color: #666;
}

:deep(.breadcrumb .el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: #409EFF;
  font-weight: 500;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-action .action-item {
  display: flex;
  align-items: center;
  padding: 8px;
  border-radius: 4px;
  cursor: pointer;
  color: #666;
  transition: all 0.3s;
}

.header-action .action-item:hover {
  color: #409EFF;
  background-color: #f5f5f5;
}

.user-dropdown .user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.user-dropdown .user-info:hover {
  background-color: #f5f5f5;
}

.user-avatar {
  background: #409EFF;
  color: #fff;
  font-weight: 500;
}

.user-name {
  color: #333;
  font-size: 14px;
  font-weight: 500;
}

.notification-item {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 200px;
}

.logout-item {
  color: #F56C6C;
}

.logout-item:hover {
  color: #F56C6C;
  background-color: #fff2f0;
}

/* 汉堡菜单按钮 */
.hamburger-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: #fff;
  width: 40px;
  height: 40px;
}

.hamburger-btn:hover {
  background: linear-gradient(135deg, #7c8fef 0%, #8a5db3 100%);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-header {
    padding: 0 12px;
  }

  .header-left {
    gap: 12px;
  }

  .system-title h2 {
    font-size: 16px;
  }

  .system-title {
    padding: 6px 10px;
  }

  .header-left .breadcrumb {
    display: none;
  }

  .user-dropdown .user-info .user-name {
    display: none;
  }
  
  /* 隐藏标题提示 */
  .system-title::after {
    display: none;
  }
}

/* 点击动画效果 */
@keyframes titleClick {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(0.95);
  }
  100% {
    transform: scale(1);
  }
}

.system-title:active {
  animation: titleClick 0.2s ease;
}

/* 添加返回工作台的提示 */
.system-title {
  position: relative;
}

.system-title::after {
  content: '点击返回工作台';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%) translateY(8px);
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  white-space: nowrap;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  pointer-events: none;
  z-index: 1000;
}

.system-title:hover::after {
  opacity: 1;
  visibility: visible;
  transform: translateX(-50%) translateY(4px);
}
</style>
