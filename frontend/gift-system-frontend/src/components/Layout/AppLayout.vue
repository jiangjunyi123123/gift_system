<template>
  <div class="app-layout" :class="{ 'mobile-layout': isMobile }">
    <!-- 移动端侧边菜单遮罩 -->
    <div
      class="mobile-overlay"
      :class="{ 'visible': sidebarOpen }"
      @click="closeSidebar"
    ></div>

    <!-- 移动端侧边菜单 -->
    <div class="mobile-sidebar" :class="{ 'open': sidebarOpen }">
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <el-icon size="24"><Goods /></el-icon>
          <span>礼品销售系统</span>
        </div>
        <el-button :icon="Close" circle @click="closeSidebar" class="close-btn" />
      </div>
      <div class="sidebar-menu">
        <div
          v-for="item in menuItems"
          :key="item.path"
          class="menu-item"
          :class="{ 'active': isActiveRoute(item.path) }"
          @click="navigateTo(item.path)"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.title }}</span>
        </div>
      </div>
      <div class="sidebar-footer">
        <div class="user-info-mobile">
          <el-avatar :size="40">{{ userInitials }}</el-avatar>
          <div class="user-details">
            <span class="user-name">{{ userDisplayName }}</span>
            <span class="user-role">{{ userRole }}</span>
          </div>
        </div>
        <el-button type="danger" @click="handleLogout" class="logout-btn-mobile">
          <el-icon><SwitchButton /></el-icon>
          退出登录
        </el-button>
      </div>
    </div>

    <!-- 顶部导航 -->
    <AppHeader
      class="layout-header"
      @toggle-sidebar="toggleSidebar"
      :is-mobile="isMobile"
    />

    <!-- 主内容区域 -->
    <div
      class="layout-main"
      ref="mainContainer"
      @wheel="handleWheel"
      @scroll="handleScroll"
    >
      <!-- 页面内容 -->
      <div class="layout-content">
        <router-view v-slot="{ Component }">
          <transition name="fade-transform" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>

      <!-- 自定义滚动条指示器 -->
      <div class="scroll-indicator" :class="{ 'visible': showScrollIndicator }">
        <div class="scroll-progress" :style="{ height: scrollProgress + '%' }"></div>
      </div>

      <!-- 滚动到顶部按钮 -->
      <div
        class="scroll-to-top"
        :class="{ 'visible': showScrollToTop }"
        @click="scrollToTop"
      >
        <el-icon><ArrowUp /></el-icon>
      </div>
    </div>

    <!-- 移动端底部导航栏 -->
    <div class="mobile-bottom-nav" v-if="isMobile">
      <div
        v-for="item in bottomNavItems"
        :key="item.path"
        class="nav-item"
        :class="{ 'active': isActiveRoute(item.path) }"
        @click="navigateTo(item.path)"
      >
        <el-icon><component :is="item.icon" /></el-icon>
        <span>{{ item.title }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import {
  ArrowUp,
  HomeFilled,
  Goods,
  ShoppingCart,
  User,
  Setting,
  Close,
  SwitchButton,
  Box,
  Document,
  DataBoard
} from '@element-plus/icons-vue'
import AppHeader from './AppHeader.vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 获取主容器引用
const mainContainer = ref(null)

// 移动端相关
const isMobile = ref(false)
const sidebarOpen = ref(false)

// 响应式数据
const showScrollIndicator = ref(false)
const showScrollToTop = ref(false)
const scrollProgress = ref(0)
const isScrolling = ref(false)
const scrollTimeout = ref(null)

// 菜单项配置
const menuItems = ref([
  { path: '/dashboard', title: '工作台', icon: 'HomeFilled' },
  { path: '/products', title: '商品管理', icon: 'Box' },
  { path: '/categories', title: '分类管理', icon: 'Document' },
  { path: '/sales/orders', title: '销售订单', icon: 'ShoppingCart' },
  { path: '/sales/create', title: '新建销售', icon: 'Goods' },
  { path: '/inventory/overview', title: '库存总览', icon: 'DataBoard' },
  { path: '/users', title: '用户管理', icon: 'User' },
  { path: '/settings', title: '系统设置', icon: 'Setting' }
])

// 底部导航项（只显示常用的）
const bottomNavItems = ref([
  { path: '/dashboard', title: '首页', icon: 'HomeFilled' },
  { path: '/products', title: '商品', icon: 'Box' },
  { path: '/sales/create', title: '开单', icon: 'Goods' },
  { path: '/sales/orders', title: '订单', icon: 'ShoppingCart' },
  { path: '/profile', title: '我的', icon: 'User' }
])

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

const userRole = computed(() => {
  const roleMap = {
    owner: '老板',
    manager: '管理员',
    staff: '员工',
    viewer: '查看员'
  }
  return roleMap[authStore.userInfo?.role] || '用户'
})

// 方法
const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
}

const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value
}

const closeSidebar = () => {
  sidebarOpen.value = false
}

const navigateTo = (path) => {
  router.push(path)
  closeSidebar()
}

const isActiveRoute = (path) => {
  return route.path === path || route.path.startsWith(path + '/')
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '退出确认', {
      confirmButtonText: '确定退出',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await authStore.logout()
    ElMessage.success('退出成功')
    router.push('/login')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('退出失败')
    }
  }
}

// 鼠标滚轮事件处理
const handleWheel = (event) => {
  // 如果正在滚动动画中，阻止默认行为
  if (isScrolling.value) {
    event.preventDefault()
    return
  }

  // 检查是否按住中键或使用触摸板
  const isMiddleButton = event.buttons === 4
  const isTrackpad = Math.abs(event.deltaY) < 50 && Math.abs(event.deltaX) < 50

  if (isMiddleButton || isTrackpad) {
    // 启用平滑滚动
    event.preventDefault()

    const scrollAmount = event.deltaY * 2 // 增加滚动速度
    const targetScrollTop = mainContainer.value.scrollTop + scrollAmount

    smoothScrollTo(targetScrollTop)
  }
}

// 平滑滚动函数
const smoothScrollTo = (targetScrollTop) => {
  if (!mainContainer.value) return

  const startScrollTop = mainContainer.value.scrollTop
  const distance = targetScrollTop - startScrollTop
  const duration = 800 // 毫秒
  const startTime = performance.now()

  isScrolling.value = true

  const animateScroll = (currentTime) => {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)

    // 使用缓动函数
    const ease = easeOutCubic(progress)
    const newScrollTop = startScrollTop + distance * ease

    if (mainContainer.value) {
      mainContainer.value.scrollTop = newScrollTop
    }

    if (progress < 1) {
      requestAnimationFrame(animateScroll)
    } else {
      isScrolling.value = false
    }
  }

  requestAnimationFrame(animateScroll)
}

// 缓动函数
const easeOutCubic = (x) => {
  return 1 - Math.pow(1 - x, 3)
}

// 滚动事件处理
const handleScroll = () => {
  if (!mainContainer.value) return

  const scrollTop = mainContainer.value.scrollTop
  const scrollHeight = mainContainer.value.scrollHeight
  const clientHeight = mainContainer.value.clientHeight

  // 计算滚动进度
  const progress = (scrollTop / (scrollHeight - clientHeight)) * 100
  scrollProgress.value = Math.min(Math.max(progress, 0), 100)

  // 显示/隐藏滚动指示器和回到顶部按钮
  showScrollIndicator.value = scrollTop > 100
  showScrollToTop.value = scrollTop > 300

  // 防抖处理
  clearTimeout(scrollTimeout.value)
  scrollTimeout.value = setTimeout(() => {
    isScrolling.value = false
  }, 100)
}

// 滚动到顶部
const scrollToTop = () => {
  smoothScrollTo(0)
}

// 键盘快捷键支持
const handleKeyDown = (event) => {
  if (!mainContainer.value) return

  // Space: 向下滚动一屏
  if (event.code === 'Space' && !event.ctrlKey && !event.altKey && !event.metaKey) {
    event.preventDefault()
    const clientHeight = mainContainer.value.clientHeight
    const targetScrollTop = mainContainer.value.scrollTop + clientHeight * 0.8
    smoothScrollTo(targetScrollTop)
  }

  // Home: 滚动到顶部
  if (event.code === 'Home') {
    event.preventDefault()
    scrollToTop()
  }

  // End: 滚动到底部
  if (event.code === 'End') {
    event.preventDefault()
    smoothScrollTo(mainContainer.value.scrollHeight)
  }

  // PageUp: 向上滚动一屏
  if (event.code === 'PageUp') {
    event.preventDefault()
    const clientHeight = mainContainer.value.clientHeight
    const targetScrollTop = mainContainer.value.scrollTop - clientHeight * 0.8
    smoothScrollTo(targetScrollTop)
  }

  // PageDown: 向下滚动一屏
  if (event.code === 'PageDown') {
    event.preventDefault()
    const clientHeight = mainContainer.value.clientHeight
    const targetScrollTop = mainContainer.value.scrollTop + clientHeight * 0.8
    smoothScrollTo(targetScrollTop)
  }
}

// 初始化滚动容器样式
const initScrollContainer = () => {
  nextTick(() => {
    if (mainContainer.value) {
      // 确保容器可以滚动
      mainContainer.value.style.overflow = 'auto'
      mainContainer.value.style.scrollBehavior = 'auto' // 禁用默认平滑滚动
    }
  })
}

// 生命周期
onMounted(() => {
  initScrollContainer()
  document.addEventListener('keydown', handleKeyDown)
  
  // 检测移动端
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('resize', checkMobile)
  clearTimeout(scrollTimeout.value)
})
</script>

<style scoped>
.app-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

.layout-header {
  flex-shrink: 0;
}

.layout-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  position: relative;
  overflow: hidden;
}

.layout-content {
  flex: 1;
  padding: 20px;
  overflow: auto;
  background: #f5f7fa;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE and Edge */
}

/* 隐藏默认滚动条 */
.layout-content::-webkit-scrollbar {
  display: none; /* Chrome, Safari and Opera */
}

/* 自定义滚动条指示器 */
.scroll-indicator {
  position: fixed;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  width: 6px;
  height: 120px;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 3px;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
  z-index: 1000;
  backdrop-filter: blur(10px);
}

.scroll-indicator.visible {
  opacity: 1;
  visibility: visible;
}

.scroll-progress {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  background: linear-gradient(135deg, #409eff, #66b1ff);
  border-radius: 3px;
  transition: height 0.1s ease;
  box-shadow: 0 0 10px rgba(64, 158, 255, 0.5);
}

/* 滚动到顶部按钮 */
.scroll-to-top {
  position: fixed;
  right: 24px;
  bottom: 24px;
  width: 48px;
  height: 48px;
  background: #409eff;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  visibility: hidden;
  transform: translateY(20px);
  transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  box-shadow: 0 4px 20px rgba(64, 158, 255, 0.4);
  z-index: 1000;
  border: 2px solid rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
}

.scroll-to-top:hover {
  background: #66b1ff;
  transform: translateY(-2px);
  box-shadow: 0 6px 25px rgba(64, 158, 255, 0.6);
}

.scroll-to-top.visible {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.scroll-to-top .el-icon {
  font-size: 20px;
  font-weight: bold;
}

/* 页面切换动画 */
.fade-transform-leave-active,
.fade-transform-enter-active {
  transition: all 0.3s ease;
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

/* ========== 移动端侧边菜单 ========== */
.mobile-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  z-index: 999;
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s ease;
}

.mobile-overlay.visible {
  opacity: 1;
  visibility: visible;
}

.mobile-sidebar {
  position: fixed;
  top: 0;
  left: -280px;
  width: 280px;
  height: 100%;
  background: #fff;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  transition: transform 0.3s ease;
  box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1);
}

.mobile-sidebar.open {
  transform: translateX(280px);
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
}

.close-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: #fff;
}

.sidebar-menu {
  flex: 1;
  overflow-y: auto;
  padding: 16px 0;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 24px;
  color: #333;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 15px;
}

.menu-item:hover {
  background: #f5f7fa;
  color: #667eea;
}

.menu-item.active {
  background: linear-gradient(135deg, #ecf5ff, #d9ecff);
  color: #409EFF;
  border-right: 3px solid #409EFF;
  font-weight: 600;
}

.menu-item .el-icon {
  font-size: 20px;
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid #f0f0f0;
  background: #fafafa;
}

.user-info-mobile {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.user-details {
  display: flex;
  flex-direction: column;
}

.user-details .user-name {
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.user-details .user-role {
  font-size: 12px;
  color: #909399;
}

.logout-btn-mobile {
  width: 100%;
  border-radius: 8px;
}

/* ========== 移动端底部导航栏 ========== */
.mobile-bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: #fff;
  display: flex;
  justify-content: space-around;
  align-items: center;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
  z-index: 998;
  padding-bottom: env(safe-area-inset-bottom);
}

.mobile-bottom-nav .nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  height: 100%;
  color: #909399;
  font-size: 11px;
  cursor: pointer;
  transition: all 0.3s ease;
  gap: 4px;
}

.mobile-bottom-nav .nav-item .el-icon {
  font-size: 22px;
}

.mobile-bottom-nav .nav-item.active {
  color: #409EFF;
}

.mobile-bottom-nav .nav-item:active {
  background: #f5f7fa;
}

/* 中间开单按钮特殊样式 */
.mobile-bottom-nav .nav-item:nth-child(3) {
  position: relative;
}

.mobile-bottom-nav .nav-item:nth-child(3)::before {
  content: '';
  position: absolute;
  top: -20px;
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  z-index: -1;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.mobile-bottom-nav .nav-item:nth-child(3) .el-icon {
  color: #fff;
  font-size: 26px;
  margin-top: -18px;
}

.mobile-bottom-nav .nav-item:nth-child(3) span {
  color: #667eea;
  font-weight: 600;
  margin-top: 8px;
}

/* ========== 响应式设计 ========== */
@media (max-width: 768px) {
  .layout-content {
    padding: 16px;
    padding-bottom: 80px; /* 为底部导航留出空间 */
  }

  .scroll-indicator {
    right: 4px;
    width: 4px;
    height: 100px;
  }

  .scroll-to-top {
    right: 16px;
    bottom: 80px; /* 调整位置避免遮挡底部导航 */
    width: 44px;
    height: 44px;
  }

  .scroll-to-top .el-icon {
    font-size: 18px;
  }
  
  .mobile-layout .layout-main {
    padding-bottom: 60px; /* 为底部导航留出空间 */
  }
}

/* 触摸设备优化 */
@media (hover: none) and (pointer: coarse) {
  .scroll-indicator {
    display: none;
  }
  
  .menu-item:active {
    background: #ecf5ff;
  }
  
  .nav-item:active {
    transform: scale(0.95);
  }
}

/* 平滑滚动样式 */
.layout-main {
  scroll-behavior: smooth;
}

/* 高性能滚动优化 */
.layout-content {
  -webkit-overflow-scrolling: touch;
  transform: translateZ(0);
  backface-visibility: hidden;
  perspective: 1000;
}

/* 安全区域适配 */
@supports (padding: env(safe-area-inset-bottom)) {
  .mobile-bottom-nav {
    padding-bottom: env(safe-area-inset-bottom);
  }
  
  .layout-content {
    padding-bottom: calc(80px + env(safe-area-inset-bottom));
  }
}
</style>
