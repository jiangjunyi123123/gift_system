<template>
  <div class="mobile-search">
    <van-search
      v-model="searchText"
      placeholder="搜索商品名称、货号"
      show-action
      autofocus
      @search="handleSearch"
      @cancel="$emit('close')"
    />
    
    <!-- 搜索历史 -->
    <div class="search-history" v-if="!searchText && searchHistory.length">
      <div class="history-header">
        <span>搜索历史</span>
        <van-icon name="delete-o" @click="clearHistory" />
      </div>
      <div class="history-tags">
        <van-tag 
          v-for="item in searchHistory" 
          :key="item"
          size="medium"
          plain
          @click="searchText = item; handleSearch()"
        >
          {{ item }}
        </van-tag>
      </div>
    </div>

    <!-- 热门搜索 -->
    <div class="hot-search" v-if="!searchText">
      <div class="hot-header">
        <span>热门搜索</span>
      </div>
      <div class="hot-tags">
        <van-tag 
          v-for="item in hotSearches" 
          :key="item"
          size="medium"
          type="primary"
          plain
          @click="searchText = item; handleSearch()"
        >
          {{ item }}
        </van-tag>
      </div>
    </div>

    <!-- 搜索结果 -->
    <div class="search-results" v-if="searchText && searchResults.length">
      <van-cell-group>
        <van-cell 
          v-for="item in searchResults" 
          :key="item.id"
          :title="item.name"
          :label="item.product_code"
          is-link
          @click="goToProduct(item)"
        >
          <template #icon>
            <img :src="item.image_url" class="product-thumb" v-if="item.image_url" />
            <div class="product-thumb-placeholder" v-else>
              <van-icon name="photo-o" />
            </div>
          </template>
          <template #value>
            <span class="price">¥{{ item.price }}</span>
          </template>
        </van-cell>
      </van-cell-group>
    </div>

    <!-- 空状态 -->
    <van-empty 
      v-if="searchText && !searchResults.length && !loading"
      description="暂无搜索结果"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import productAPI from '@/api/product.js'

const emit = defineEmits(['close'])
const router = useRouter()

const searchText = ref('')
const searchResults = ref([])
const loading = ref(false)
const searchHistory = ref(JSON.parse(localStorage.getItem('searchHistory') || '[]'))
const hotSearches = ref(['保温杯', '茶叶', '礼盒', '红酒', '坚果'])

// 搜索处理
const handleSearch = async () => {
  if (!searchText.value.trim()) return
  
  loading.value = true
  
  // 保存搜索历史
  if (!searchHistory.value.includes(searchText.value)) {
    searchHistory.value.unshift(searchText.value)
    if (searchHistory.value.length > 10) {
      searchHistory.value.pop()
    }
    localStorage.setItem('searchHistory', JSON.stringify(searchHistory.value))
  }

  try {
    const res = await productAPI.getProducts({ search: searchText.value, page_size: 20 })
    searchResults.value = res.data.products || []
  } catch (error) {
    console.error('搜索失败:', error)
  } finally {
    loading.value = false
  }
}

// 清空历史
const clearHistory = () => {
  searchHistory.value = []
  localStorage.removeItem('searchHistory')
}

// 跳转商品详情
const goToProduct = (product) => {
  emit('close')
  router.push(`/m/products/${product.id}`)
}
</script>

<style scoped>
.mobile-search {
  min-height: 100vh;
  background: #fff;
}

.search-history,
.hot-search {
  padding: 16px;
}

.history-header,
.hot-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-size: 14px;
  color: #323233;
}

.history-tags,
.hot-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.product-thumb {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  object-fit: cover;
  margin-right: 12px;
}

.product-thumb-placeholder {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  background: #f7f8fa;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  color: #c8c9cc;
}

.price {
  color: #ee0a24;
  font-weight: 600;
}
</style>





