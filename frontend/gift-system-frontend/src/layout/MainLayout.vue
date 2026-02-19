<template>
  <div class="main-layout">
    <!-- 顶部导航 -->
    <el-header class="layout-header">
      <div class="header-left">
        <h2 class="logo">🎁 伴手礼销售系统</h2>
      </div>
      <div class="header-right">
        <el-dropdown @command="handleUserCommand">
          <span class="user-info">
            <el-avatar :size="32" :src="userStore.userInfo?.profile?.avatar">
              {{ userStore.userInfo?.username?.charAt(0) }}
            </el-avatar>
            <span class="username">{{ userStore.userInfo?.username }}</span>
            <el-icon><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><user /></el-icon>
                个人资料
              </el-dropdown-item>
              <el-dropdown-item command="logout" divided>
                <el-icon><switch-button /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>

    <div class="layout-body">
      <!-- 侧边栏 -->
      <el-aside class="layout-sidebar" width="200px">
        <el-menu
          :default-active="$route.path"
          router
          class="sidebar-menu"
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
        >
          <el-menu-item index="/">
            <el-icon><odometer /></el-icon>
            <span>工作台</span>
          </el-menu-item>
          
          <el-sub-menu index="user-management" v-if="userStore.isAdmin">
            <template #title>
              <el-icon><user /></el-icon>
              <span>用户管理</span>
            </template>
            <el-menu-item index="/users">
              <el-icon><list /></el-icon>
              <span>用户列表</span>
            </el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="product-management">
            <template #title>
              <el-icon><box /></el-icon>
              <span>商品管理</span>
            </template>
            <el-menu-item index="/products">
              <el-icon><list /></el-icon>
              <span>商品列表</span>
            </el-menu-item>
            <el-menu-item index="/categories">
              <el-icon><collection /></el-icon>
              <span>分类管理</span>
            </el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="sales-management">
            <template #title>
              <el-icon><shopping-cart /></el-icon>
              <span>销售管理</span>
            </template>
            <el-menu-item index="/orders">
              <el-icon><ticket /></el-icon>
              <span>订单管理</span>
            </el-menu-item>
            <el-menu-item index="/customers">
              <el-icon><avatar /></el-icon>
              <span>客户管理</span>
            </el-menu-item>
          </el-sub-menu>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </div>
  </div>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Odometer,
  User,
  Box,
  ShoppingCart,
  List,
  Collection,
  Ticket,
  Avatar,
  ArrowDown,
  SwitchButton
} from '@element-plus/icons-vue'

const userStore = useUserStore()
const router = useRouter()

const handleUserCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        type: 'warning',
        confirmButtonText: '确定',
        cancelButtonText: '取消'
      })
      userStore.logout()
      router.push('/login')
      ElMessage.success('退出成功')
    } catch {
      // 用户取消
    }
  } else if (command === 'profile') {
    // 跳转到个人资料页面
    ElMessage.info('个人资料功能开发中...')
  }
}
</script>

<style scoped>
.main-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.layout-header {
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
}

.logo {
  margin: 0;
  color: #409EFF;
  font-size: 18px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background: #f5f7fa;
}

.username {
  margin: 0 8px;
  font-size: 14px;
  color: #606266;
}

.layout-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.layout-sidebar {
  background: #304156;
  box-shadow: 2px 0 6px rgba(0, 21, 41, 0.35);
}

.sidebar-menu {
  border: none;
  height: 100%;
}

.layout-main {
  padding: 20px;
  background: #f0f2f5;
  overflow-y: auto;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .layout-sidebar {
    width: 64px !important;
  }
  
  .sidebar-menu :deep(.el-sub-menu__title span),
  .sidebar-menu :deep(.el-menu-item span) {
    display: none;
  }
  
  .username {
    display: none;
  }
}
</style>