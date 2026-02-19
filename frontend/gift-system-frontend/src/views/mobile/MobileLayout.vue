<template>
  <div class="mobile-layout">
    <!-- 顶部导航栏 -->
    <van-nav-bar
      :title="currentTitle"
      :left-arrow="showBack"
      @click-left="handleBack"
      fixed
      placeholder
      safe-area-inset-top
    >
      <template #right>
        <van-icon name="search" size="20" @click="showSearch = true" />
      </template>
    </van-nav-bar>

    <!-- 主内容区域 -->
    <div class="main-content">
      <router-view v-slot="{ Component }">
        <keep-alive :include="cachedViews">
          <component :is="Component" />
        </keep-alive>
      </router-view>
    </div>

    <!-- 底部导航栏 -->
    <van-tabbar 
      v-model="activeTab" 
      @change="handleTabChange"
      fixed
      safe-area-inset-bottom
      :border="false"
      class="bottom-tabbar"
    >
      <van-tabbar-item name="home" icon="home-o">
        首页
      </van-tabbar-item>
      <van-tabbar-item name="products" icon="goods-collect-o">
        商品
      </van-tabbar-item>
      <van-tabbar-item name="sale" icon="cart-o">
        开单
      </van-tabbar-item>
      <van-tabbar-item name="orders" icon="orders-o">
        订单
      </van-tabbar-item>
      <van-tabbar-item name="profile" icon="user-o">
        我的
      </van-tabbar-item>
    </van-tabbar>

    <!-- 搜索弹出层 -->
    <van-popup
      v-model:show="showSearch"
      position="top"
      :style="{ height: '100%' }"
      safe-area-inset-top
    >
      <MobileSearch @close="showSearch = false" />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import MobileSearch from './MobileSearch.vue'

const router = useRouter()
const route = useRoute()

const activeTab = ref('home')
const showSearch = ref(false)
const cachedViews = ref(['MobileHome', 'MobileProducts', 'MobileOrders'])

// 路由与 Tab 的映射
const tabRouteMap = {
  home: '/m/home',
  products: '/m/products',
  sale: '/m/sale',
  orders: '/m/orders',
  profile: '/m/profile'
}

// 页面标题映射
const titleMap = {
  home: '礼品销售系统',
  products: '商品管理',
  sale: '销售开单',
  orders: '订单列表',
  profile: '我的'
}

// 当前页面标题
const currentTitle = computed(() => {
  return titleMap[activeTab.value] || '礼品销售系统'
})

// 是否显示返回按钮
const showBack = computed(() => {
  return !Object.values(tabRouteMap).includes(route.path)
})

// Tab 切换处理
const handleTabChange = (name) => {
  router.push(tabRouteMap[name])
}

// 返回处理
const handleBack = () => {
  router.back()
}

// 监听路由变化，同步 Tab 状态
watch(() => route.path, (newPath) => {
  for (const [tab, path] of Object.entries(tabRouteMap)) {
    if (newPath.startsWith(path)) {
      activeTab.value = tab
      break
    }
  }
}, { immediate: true })
</script>

<style scoped>
.mobile-layout {
  min-height: 100vh;
  background: #f7f8fa;
}

.main-content {
  padding-bottom: 60px; /* 底部 tabbar 高度 */
}

/* 底部导航栏样式 */
.bottom-tabbar {
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.05);
}

:deep(.van-tabbar-item--active) {
  color: #667eea;
}

:deep(.van-nav-bar) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

:deep(.van-nav-bar__title) {
  color: #fff;
  font-weight: 600;
}

:deep(.van-nav-bar__arrow),
:deep(.van-nav-bar__right .van-icon) {
  color: #fff;
}
</style>





