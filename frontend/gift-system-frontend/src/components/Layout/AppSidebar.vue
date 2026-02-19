<template>
  <div class="app-sidebar">
    <!-- Logo区域 -->
    <div class="sidebar-logo">
      <div class="logo-container">
        <!-- 使用文本logo替代图片 -->
        <div class="logo-text">
          <span class="logo-main">礼品系统</span>
          <span class="logo-sub" v-if="!collapsed">Gift System</span>
        </div>
      </div>
    </div>

    <!-- 菜单区域 -->
    <el-scrollbar class="sidebar-scrollbar">
      <el-menu
        :default-active="activeMenu"
        :collapse="collapsed"
        :unique-opened="true"
        router
        class="sidebar-menu"
        background-color="#001529"
        text-color="rgba(255, 255, 255, 0.65)"
        active-text-color="#1890ff"
      >
        <!-- 工作台 -->
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <template #title>工作台</template>
        </el-menu-item>

        <!-- 商品管理 -->
        <el-sub-menu index="products">
          <template #title>
            <el-icon><Goods /></el-icon>
            <span>商品管理</span>
          </template>
          <el-menu-item index="/products">
            <el-icon><List /></el-icon>
            <template #title>商品列表</template>
          </el-menu-item>
          <el-menu-item index="/products/create" v-if="hasProductPermission">
            <el-icon><Plus /></el-icon>
            <template #title>添加商品</template>
          </el-menu-item>
          <!-- 已移除分类管理菜单项 -->
        </el-sub-menu>

        <!-- 销售管理 -->
        <el-sub-menu index="sales" v-if="hasSalesPermission">
          <template #title>
            <el-icon><SoldOut /></el-icon>
            <span>销售管理</span>
          </template>
          <el-menu-item index="/sales/orders">
            <el-icon><Document /></el-icon>
            <template #title>订单管理</template>
          </el-menu-item>
          <el-menu-item index="/sales/pos">
            <el-icon><ShoppingCart /></el-icon>
            <template #title>收银台</template>
          </el-menu-item>
          <el-menu-item index="/sales/reports">
            <el-icon><DataAnalysis /></el-icon>
            <template #title>销售报表</template>
          </el-menu-item>
        </el-sub-menu>

        <!-- 库存管理 -->
        <el-sub-menu index="inventory" v-if="hasInventoryPermission">
          <template #title>
            <el-icon><Box /></el-icon>
            <span>库存管理</span>
          </template>
          <el-menu-item index="/inventory/overview">
            <el-icon><DataLine /></el-icon>
            <template #title>库存总览</template>
          </el-menu-item>
          <el-menu-item index="/inventory/adjustments">
            <el-icon><Edit /></el-icon>
            <template #title>库存调整</template>
          </el-menu-item>
          <el-menu-item index="/inventory/warnings">
            <el-icon><Warning /></el-icon>
            <template #title>库存预警</template>
          </el-menu-item>
        </el-sub-menu>

        <!-- 用户管理 -->
        <el-sub-menu index="users" v-if="hasUserPermission">
          <template #title>
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </template>
          <el-menu-item index="/users">
            <el-icon><List /></el-icon>
            <template #title>用户列表</template>
          </el-menu-item>
          <el-menu-item index="/users/create" v-if="hasUserCreatePermission">
            <el-icon><Plus /></el-icon>
            <template #title>添加用户</template>
          </el-menu-item>
        </el-sub-menu>

        <!-- 系统设置 -->
        <el-sub-menu index="system" v-if="hasSystemPermission">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统设置</span>
          </template>
          <el-menu-item index="/system/basic">
            <el-icon><Tools /></el-icon>
            <template #title>基础设置</template>
          </el-menu-item>
          <el-menu-item index="/system/backup">
            <el-icon><Files /></el-icon>
            <template #title>数据备份</template>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-scrollbar>

    <!-- 折叠按钮 -->
    <div class="sidebar-collapse">
      <el-button
        text
        @click="toggleCollapse"
        class="collapse-btn"
        :icon="collapsed ? Expand : Fold"
      >
        <span v-if="!collapsed">收起菜单</span>
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  Odometer,
  Goods,
  List,
  Plus,
  SoldOut,
  Document,
  ShoppingCart,
  DataAnalysis,
  Box,
  DataLine,
  Edit,
  Warning,
  User,
  Setting,
  Tools,
  Files,
  Expand,
  Fold
} from '@element-plus/icons-vue'

// Props
const props = defineProps({
  collapsed: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['update:collapsed'])

// Store和路由
const route = useRoute()
const authStore = useAuthStore()

// 响应式数据
const collapsed = ref(props.collapsed)

// 计算属性
const activeMenu = computed(() => {
  const { path } = route
  return path
})

const hasProductPermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner', 'manager', 'staff'].includes(userRole)
})

const hasSalesPermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner', 'manager', 'staff'].includes(userRole)
})

const hasInventoryPermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner', 'manager'].includes(userRole)
})

const hasUserPermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner', 'manager'].includes(userRole)
})

const hasUserCreatePermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner', 'manager'].includes(userRole)
})

const hasSystemPermission = computed(() => {
  const userRole = authStore.userInfo?.role
  return userRole && ['owner'].includes(userRole)
})

// 方法
const toggleCollapse = () => {
  collapsed.value = !collapsed.value
  emit('update:collapsed', collapsed.value)
}

// 监听props变化
watch(() => props.collapsed, (newVal) => {
  collapsed.value = newVal
})
</script>

<style scoped>
.app-sidebar {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #001529;
  transition: all 0.3s ease;
}

.sidebar-logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  background: #002140;
}

.logo-container {
  display: flex;
  align-items: center;
  padding: 0 16px;
}

.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.logo-main {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
}

.logo-sub {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.65);
}

.sidebar-scrollbar {
  flex: 1;
  background-color: #001529;
}

:deep(.sidebar-scrollbar .el-scrollbar__view) {
  height: 100%;
}

.sidebar-menu {
  border: none;
  background-color: #001529;
}

.sidebar-menu:not(.el-menu--collapse) {
  width: 240px;
}

.sidebar-menu .el-menu-item,
.sidebar-menu .el-sub-menu__title {
  height: 50px;
  line-height: 50px;
  margin: 2px 0;
  border-radius: 4px;
}

.sidebar-menu .el-menu-item:hover,
.sidebar-menu .el-sub-menu__title:hover {
  background-color: #1890ff !important;
  color: #fff !important;
}

.sidebar-menu .el-menu-item:hover .el-icon,
.sidebar-menu .el-sub-menu__title:hover .el-icon {
  color: #fff !important;
}

.sidebar-menu .el-menu-item.is-active,
.sidebar-menu .el-sub-menu__title.is-active {
  background-color: #1890ff !important;
  color: #fff !important;
}

.sidebar-menu .el-menu-item.is-active .el-icon,
.sidebar-menu .el-sub-menu__title.is-active .el-icon {
  color: #fff !important;
}

.sidebar-menu .el-menu-item .el-icon,
.sidebar-menu .el-sub-menu__title .el-icon {
  font-size: 18px;
  margin-right: 8px;
}

.sidebar-menu .el-sub-menu .el-menu-item {
  padding-left: 50px !important;
  background-color: #000c17 !important;
}

.sidebar-menu .el-sub-menu .el-menu-item:hover {
  background-color: #1890ff !important;
}

.sidebar-menu .el-sub-menu .el-menu-item.is-active {
  background-color: #1890ff !important;
}

.sidebar-collapse {
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  background: #002140;
}

.collapse-btn {
  width: 100%;
  height: 100%;
  color: rgba(255, 255, 255, 0.65);
  border: none;
  border-radius: 0;
}

.collapse-btn:hover {
  color: #fff;
  background-color: #1890ff;
}

.collapse-btn .el-icon {
  font-size: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-sidebar {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 1000;
    transform: translateX(0);
    transition: transform 0.3s ease;
  }

  .app-sidebar.collapsed-mobile {
    transform: translateX(-100%);
  }

  .sidebar-logo .logo-container .logo-text .logo-sub {
    display: none;
  }
}
</style>
