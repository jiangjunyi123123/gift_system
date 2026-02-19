

<template>
  <div class="new-app-header">
    <!-- 左侧：Logo和导航标签 -->
    <div class="header-left">
      <div class="logo-section">
        <div class="logo-icon">🎁</div>
        <span class="logo-text">吾遇有礼</span>
      </div>
      <div class="nav-tabs">
        <div
          v-for="tab in navTabs"
          :key="tab.key"
          class="nav-tab"
          :class="{ active: activeTab === tab.key }"
          @click="handleTabClick(tab)"
        >
          {{ tab.label }}
        </div>
      </div>
    </div>

    <!-- 右侧：工具和用户信息 -->
    <div class="header-right">
      <div class="header-tools">
        <el-icon class="tool-icon" @click="handleGridClick">
          <Grid />
        </el-icon>
        <div class="search-icon" @click="handleSearchClick">
          <el-icon><Search /></el-icon>
          <span class="shortcut-hint">(F1)</span>
        </div>
      </div>
      <div class="user-section">
        <span class="username">{{ userDisplayName }}</span>
        <el-button type="text" class="logout-btn" @click="handleLogout">
          退出
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Grid, Search } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 导航标签配置
const navTabs = ref([
  { key: 'my', label: '我的', path: '/dashboard' },
  { key: 'all', label: '所有', path: '/dashboard' },
  { key: 'sales', label: '销售', path: '/sales' },
  { key: 'inventory', label: '库存', path: '/inventory' },
  { key: 'supply', label: '供应链', path: '/dashboard' },
  { key: 'control', label: '管控', path: '/dashboard' },
  { key: 'system', label: '系统', path: '/settings' }
])

// 当前激活的标签
const activeTab = ref('sales')

// 计算属性
const userDisplayName = computed(() => {
  const user = authStore.userInfo
  if (user?.first_name && user?.last_name) {
    return `${user.first_name}${user.last_name}`
  }
  return user?.username || '用户'
})

// 方法
const handleTabClick = (tab) => {
  activeTab.value = tab.key
  if (tab.path) {
    router.push(tab.path)
  }
}

const handleGridClick = () => {
  ElMessage.info('网格视图功能')
}

const handleSearchClick = () => {
  ElMessage.info('搜索功能 (F1)')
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

// 根据路由更新激活标签
const updateActiveTab = () => {
  const path = route.path
  if (path.startsWith('/sales')) {
    activeTab.value = 'sales'
  } else if (path.startsWith('/inventory') || path.startsWith('/products')) {
    activeTab.value = 'inventory'
  } else if (path.startsWith('/settings')) {
    activeTab.value = 'system'
  } else if (path.startsWith('/dashboard')) {
    activeTab.value = 'my'
  }
}

// 监听路由变化
watch(() => route.path, updateActiveTab, { immediate: true })
</script>

<style scoped>
.new-app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 50px;
  padding: 0 20px;
  background: #4a4a4a;
  color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: relative;
  z-index: 1000;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: #4caf50;
}

.logo-icon {
  font-size: 20px;
}

.logo-text {
  color: #fff;
}

.nav-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-tab {
  padding: 8px 16px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s ease;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  user-select: none;
}

.nav-tab:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.nav-tab.active {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  font-weight: 500;
  position: relative;
}

.nav-tab.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: #4caf50;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-tools {
  display: flex;
  align-items: center;
  gap: 16px;
}

.tool-icon {
  font-size: 18px;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.8);
  transition: color 0.3s;
}

.tool-icon:hover {
  color: #fff;
}

.search-icon {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.8);
  transition: color 0.3s;
  font-size: 14px;
}

.search-icon:hover {
  color: #fff;
}

.shortcut-hint {
  font-size: 12px;
  opacity: 0.7;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.username {
  font-size: 14px;
  color: #fff;
}

.logout-btn {
  color: rgba(255, 255, 255, 0.8);
  padding: 4px 8px;
  font-size: 14px;
}

.logout-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .nav-tabs {
    gap: 2px;
  }
  
  .nav-tab {
    padding: 8px 12px;
    font-size: 13px;
  }
}

@media (max-width: 768px) {
  .new-app-header {
    padding: 0 12px;
  }
  
  .logo-text {
    display: none;
  }
  
  .nav-tabs {
    overflow-x: auto;
    flex: 1;
  }
  
  .nav-tab {
    padding: 8px 10px;
    font-size: 12px;
    white-space: nowrap;
  }
  
  .header-tools {
    gap: 8px;
  }
  
  .shortcut-hint {
    display: none;
  }
}
</style>
<style scoped>
.new-app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 50px;
  padding: 0 20px;
  background: #4a4a4a;
  color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: relative;
  z-index: 1000;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: #4caf50;
}

.logo-icon {
  font-size: 20px;
}

.logo-text {
  color: #fff;
}

.nav-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-tab {
  padding: 8px 16px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s ease;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  user-select: none;
}

.nav-tab:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.nav-tab.active {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  font-weight: 500;
  position: relative;
}

.nav-tab.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: #4caf50;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-tools {
  display: flex;
  align-items: center;
  gap: 16px;
}

.tool-icon {
  font-size: 18px;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.8);
  transition: color 0.3s;
}

.tool-icon:hover {
  color: #fff;
}

.search-icon {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.8);
  transition: color 0.3s;
  font-size: 14px;
}

.search-icon:hover {
  color: #fff;
}

.shortcut-hint {
  font-size: 12px;
  opacity: 0.7;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.username {
  font-size: 14px;
  color: #fff;
}

.logout-btn {
  color: rgba(255, 255, 255, 0.8);
  padding: 4px 8px;
  font-size: 14px;
}

.logout-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .nav-tabs {
    gap: 2px;
  }
  
  .nav-tab {
    padding: 8px 12px;
    font-size: 13px;
  }
}

@media (max-width: 768px) {
  .new-app-header {
    padding: 0 12px;
  }
  
  .logo-text {
    display: none;
  }
  
  .nav-tabs {
    overflow-x: auto;
    flex: 1;
  }
  
  .nav-tab {
    padding: 8px 10px;
    font-size: 12px;
    white-space: nowrap;
  }
  
  .header-tools {
    gap: 8px;
  }
  
  .shortcut-hint {
    display: none;
  }
}
</style>


