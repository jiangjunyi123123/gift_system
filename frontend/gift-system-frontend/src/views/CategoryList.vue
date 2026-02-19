<template>
  <div class="category-management">
    <!-- 页面标题和操作栏 -->
    <div class="page-header">
      <div class="header-left">
        <h1>分类管理</h1>
        <p>管理商品分类，支持多级分类结构</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="handleAddCategory" :icon="Plus">
          添加分类
        </el-button>
        <el-button @click="refreshCategories" :icon="Refresh">
          刷新
        </el-button>
        <el-button @click="handleExport" :icon="Download">
          导出
        </el-button>
      </div>
    </div>

    <!-- 搜索和统计栏 -->
    <div class="search-stats-bar">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索分类名称..."
            :prefix-icon="Search"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
          />
        </el-col>
        <el-col :span="16">
          <div class="stats-info">
            <el-tag type="info">一级分类: {{ level1Count }}</el-tag>
            <el-tag type="success">二级分类: {{ level2Count }}</el-tag>
            <el-tag>总分类数: {{ totalCount }}</el-tag>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 分类树形表格 -->
    <div class="category-content">
      <el-card class="category-card">
        <template #header>
          <div class="card-header">
            <span>分类列表</span>
            <div class="card-actions">
              <el-button text :icon="Sort" @click="toggleExpandAll">
                {{ isAllExpanded ? '全部折叠' : '全部展开' }}
              </el-button>
            </div>
          </div>
        </template>

        <el-table
          ref="tableRef"
          :data="filteredCategories"
          :row-key="row => row.id"
          :tree-props="{ children: 'subcategories', hasChildren: 'hasChildren' }"
          :default-expand-all="isAllExpanded"
          v-loading="loading"
          style="width: 100%"
          :expand-row-keys="expandedRows"
        >
          <!-- 展开箭头 -->
          <el-table-column type="expand" width="60">
            <template #default="{ row }">
              <div v-if="row.subcategories && row.subcategories.length === 0" class="no-subcategories">
                <el-empty description="暂无子分类" :image-size="60" />
              </div>
            </template>
          </el-table-column>

          <!-- 分类名称和图标 -->
          <el-table-column label="分类名称" min-width="250">
            <template #default="{ row }">
              <div class="category-name-cell" :style="{ paddingLeft: getPaddingLeft(row) }">
                <el-icon v-if="row.level === 1" class="category-icon primary"><FolderOpened /></el-icon>
                <el-icon v-else class="category-icon secondary"><Folder /></el-icon>
                <span class="category-name" :class="{ 'primary-category': row.level === 1 }">
                  {{ row.name }}
                </span>
                <el-tag
                  v-if="row.level === 1"
                  size="small"
                  type="primary"
                  effect="light"
                >
                  主分类
                </el-tag>
                <el-tag
                  v-else
                  size="small"
                  type="success"
                  effect="light"
                >
                  子分类
                </el-tag>
              </div>
            </template>
          </el-table-column>

          <!-- 完整路径 -->
          <el-table-column label="完整路径" min-width="300">
            <template #default="{ row }">
              <div class="full-path-container">
                <span class="full-path">{{ row.full_path }}</span>
                <el-tooltip content="复制路径" placement="top">
                  <el-button
                    text
                    size="small"
                    :icon="DocumentCopy"
                    @click="copyFullPath(row.full_path)"
                  />
                </el-tooltip>
              </div>
            </template>
          </el-table-column>

          <!-- 商品数量 -->
          <el-table-column label="商品数量" width="120" align="center">
            <template #default="{ row }">
              <el-popover
                placement="top"
                trigger="hover"
                v-if="getProductCount(row) > 0"
              >
                <template #reference>
                  <el-tag type="info" size="small" class="product-count-tag">
                    {{ getProductCount(row) }} 个商品
                  </el-tag>
                </template>
                <div class="product-tooltip">
                  <p>该分类下有 {{ getProductCount(row) }} 个商品</p>
                  <el-button type="primary" text size="small" @click="viewCategoryProducts(row)">
                    查看商品
                  </el-button>
                </div>
              </el-popover>
              <span v-else class="no-products">暂无商品</span>
            </template>
          </el-table-column>

          <!-- 创建时间 -->
          <el-table-column label="创建时间" width="180">
            <template #default="{ row }">
              <div class="time-info">
                <div class="create-time">{{ formatTime(row.created_at) }}</div>
                <div class="time-diff">{{ getTimeDiff(row.created_at) }}</div>
              </div>
            </template>
          </el-table-column>

          <!-- 状态 -->
          <el-table-column label="状态" width="100" align="center">
            <template #default="{ row }">
              <el-tag
                :type="row.subcategories && row.subcategories.length > 0 ? 'success' : 'info'"
                effect="plain"
                size="small"
              >
                {{ row.subcategories && row.subcategories.length > 0 ? '有子类' : '无子类' }}
              </el-tag>
            </template>
          </el-table-column>

          <!-- 操作 -->
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <!-- 添加子分类按钮（仅限一级分类） -->
                <el-tooltip content="添加子分类" placement="top" v-if="row.level === 1">
                  <el-button
                    size="small"
                    type="primary"
                    text
                    @click="handleAddSubCategory(row)"
                    :icon="Plus"
                  />
                </el-tooltip>

                <!-- 编辑按钮 -->
                <el-tooltip content="编辑分类" placement="top">
                  <el-button
                    size="small"
                    type="warning"
                    text
                    @click="handleEdit(row)"
                    :icon="Edit"
                  />
                </el-tooltip>

                <!-- 查看商品按钮 -->
                <el-tooltip content="查看商品" placement="top" v-if="getProductCount(row) > 0">
                  <el-button
                    size="small"
                    type="info"
                    text
                    @click="viewCategoryProducts(row)"
                    :icon="View"
                  />
                </el-tooltip>

                <!-- 删除按钮 -->
                <el-tooltip content="删除分类" placement="top">
                  <el-button
                    size="small"
                    type="danger"
                    text
                    @click="handleDelete(row)"
                    :icon="Delete"
                    :disabled="!canDelete(row)"
                  />
                </el-tooltip>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <!-- 空状态 -->
        <div class="empty-state" v-if="filteredCategories.length === 0 && !loading">
          <el-empty description="暂无分类数据" image-size="120">
            <template #description>
              <p>还没有创建任何商品分类</p>
              <p class="empty-tip">分类可以帮助您更好地组织和管理商品</p>
            </template>
            <el-button type="primary" @click="handleAddCategory">
              创建第一个分类
            </el-button>
          </el-empty>
        </div>
      </el-card>
    </div>

    <!-- 分类表单对话框 -->
    <CategoryFormDialog
      v-model="formDialogVisible"
      :category="currentCategory"
      :parent-category="parentCategory"
      :mode="formMode"
      @success="handleFormSuccess"
    />

    <!-- 批量操作面板 -->
    <div class="batch-actions" v-if="selectedCategories.length > 0">
      <el-card shadow="always">
        <div class="batch-content">
          <span>已选择 {{ selectedCategories.length }} 个分类</span>
          <div class="batch-buttons">
            <el-button size="small" @click="clearSelection" :icon="Close">
              取消选择
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="batchDelete"
              :icon="Delete"
              :disabled="!canBatchDelete"
            >
              批量删除
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus,
  Refresh,
  Download,
  Search,
  Edit,
  Delete,
  Folder,
  FolderOpened,
  DocumentCopy,
  View,
  Sort,
  Close
} from '@element-plus/icons-vue'
import categoriesAPI from '@/api/categories.js'  // 更新：使用独立分类API
import CategoryFormDialog from '@/components/CategoryFormDialog.vue'

const router = useRouter()

// 响应式数据
const tableRef = ref()
const categories = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const formDialogVisible = ref(false)
const currentCategory = ref(null)
const parentCategory = ref(null)
const formMode = ref('create')
const isAllExpanded = ref(true)
const expandedRows = ref([])
const selectedCategories = ref([])

// 计算属性
const filteredCategories = computed(() => {
  if (!searchKeyword.value) {
    return categories.value
  }

  const filter = (items) => {
    const result = []
    items.forEach(item => {
      const match = item.name.toLowerCase().includes(searchKeyword.value.toLowerCase()) ||
                   item.full_path.toLowerCase().includes(searchKeyword.value.toLowerCase())

      const newItem = { ...item }
      if (newItem.subcategories && newItem.subcategories.length > 0) {
        const filteredSubcategories = filter(newItem.subcategories)
        newItem.subcategories = filteredSubcategories
      }

      if (match || (newItem.subcategories && newItem.subcategories.length > 0)) {
        result.push(newItem)
      }
    })
    return result
  }

  return filter([...categories.value])
})

const level1Count = computed(() => {
  return categories.value.filter(cat => cat.level === 1).length
})

const level2Count = computed(() => {
  return categories.value.reduce((count, cat) => {
    return count + (cat.subcategories ? cat.subcategories.length : 0)
  }, 0)
})

const totalCount = computed(() => level1Count.value + level2Count.value)

const canBatchDelete = computed(() => {
  return selectedCategories.value.every(cat => canDelete(cat))
})

// 方法
const loadCategories = async () => {
  loading.value = true
  try {
    // 更新：使用独立的分类API
    const response = await categoriesAPI.getCategories()
    categories.value = response.data
    // 设置默认展开的行
    expandedRows.value = categories.value.map(cat => cat.id)
  } catch (error) {
    console.error('加载分类失败:', error)
    ElMessage.error('加载分类失败')
  } finally {
    loading.value = false
  }
}

const refreshCategories = () => {
  loadCategories()
  ElMessage.success('数据已刷新')
}

const handleAddCategory = () => {
  currentCategory.value = null
  parentCategory.value = null
  formMode.value = 'create'
  formDialogVisible.value = true
}

const handleAddSubCategory = (parent) => {
  currentCategory.value = null
  parentCategory.value = parent
  formMode.value = 'create'
  formDialogVisible.value = true
}

const handleEdit = (category) => {
  currentCategory.value = { ...category }
  parentCategory.value = null
  formMode.value = 'edit'
  formDialogVisible.value = true
}

const handleDelete = async (category) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除分类 "${category.full_path}" 吗？${
        category.subcategories && category.subcategories.length > 0
          ? '该分类下的子分类也将被删除。'
          : ''
      }`,
      '删除确认',
      {
        type: 'warning',
        confirmButtonText: '确定删除',
        cancelButtonText: '取消'
      }
    )

    // 更新：使用独立的分类API
    await categoriesAPI.deleteCategory(category.id)
    ElMessage.success('删除成功')
    refreshCategories()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleFormSuccess = () => {
  formDialogVisible.value = false
  refreshCategories()
}

const handleSearch = () => {
  // 搜索时自动展开所有行以便查看结果
  if (searchKeyword.value) {
    expandAllRows()
  }
}

const toggleExpandAll = () => {
  isAllExpanded.value = !isAllExpanded.value
  if (isAllExpanded.value) {
    expandAllRows()
  } else {
    collapseAllRows()
  }
}

const expandAllRows = () => {
  const expand = (items) => {
    items.forEach(item => {
      expandedRows.value.push(item.id)
      if (item.subcategories && item.subcategories.length > 0) {
        expand(item.subcategories)
      }
    })
  }
  expandedRows.value = []
  expand(categories.value)
}

const collapseAllRows = () => {
  expandedRows.value = []
}

const getPaddingLeft = (row) => {
  return row.level === 1 ? '0px' : '24px'
}

const copyFullPath = (path) => {
  navigator.clipboard.writeText(path).then(() => {
    ElMessage.success('路径已复制到剪贴板')
  }).catch(() => {
    ElMessage.error('复制失败')
  })
}

const getProductCount = (category) => {
  // 这里可以添加获取分类商品数量的逻辑
  // 暂时返回随机数用于演示，实际使用时需要从后端获取
  return Math.floor(Math.random() * 50)
}

const viewCategoryProducts = (category) => {
  // 跳转到商品列表并筛选该分类
  router.push({
    path: '/products',
    query: { category: category.id }
  })
}

const formatTime = (timeString) => {
  if (!timeString) return '-'
  return new Date(timeString).toLocaleString('zh-CN')
}

const getTimeDiff = (timeString) => {
  if (!timeString) return ''
  const now = new Date()
  const createTime = new Date(timeString)
  const diffMs = now - createTime
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))

  if (diffDays === 0) return '今天创建'
  if (diffDays === 1) return '昨天创建'
  if (diffDays < 7) return `${diffDays} 天前`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)} 周前`
  return `${Math.floor(diffDays / 30)} 月前`
}

const canDelete = (category) => {
  // 如果有子分类，不能删除
  if (category.subcategories && category.subcategories.length > 0) {
    return false
  }
  // 这里可以添加检查是否有商品关联的逻辑
  return true
}

const handleExport = () => {
  ElMessage.info('导出功能开发中...')
}

const clearSelection = () => {
  selectedCategories.value = []
  if (tableRef.value) {
    tableRef.value.clearSelection()
  }
}

const batchDelete = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedCategories.value.length} 个分类吗？`,
      '批量删除确认',
      {
        type: 'warning',
        confirmButtonText: '确定删除',
        cancelButtonText: '取消'
      }
    )

    // 执行批量删除
    const deletePromises = selectedCategories.value.map(cat =>
      categoriesAPI.deleteCategory(cat.id)  // 更新：使用独立的分类API
    )
    await Promise.all(deletePromises)

    ElMessage.success(`成功删除 ${selectedCategories.value.length} 个分类`)
    clearSelection()
    refreshCategories()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('批量删除失败')
    }
  }
}

// 生命周期
onMounted(() => {
  loadCategories()
})
</script>

<style scoped lang="scss">
.category-management {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  background: white;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);

  .header-left {
    h1 {
      margin: 0 0 8px 0;
      font-size: 24px;
      color: #303133;
    }

    p {
      margin: 0;
      color: #909399;
      font-size: 14px;
    }
  }

  .header-actions {
    display: flex;
    gap: 12px;
  }
}

.search-stats-bar {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;

  .stats-info {
    display: flex;
    gap: 12px;
    justify-content: flex-end;
    align-items: center;
    height: 100%;
  }
}

.category-content {
  .category-card {
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-weight: 600;
      color: #303133;
    }
  }
}

.category-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;

  .category-icon {
    &.primary {
      color: #409eff;
    }
    &.secondary {
      color: #67c23a;
    }
  }

  .category-name {
    font-weight: 500;

    &.primary-category {
      font-weight: 600;
      color: #303133;
    }
  }
}

.full-path-container {
  display: flex;
  align-items: center;
  gap: 8px;

  .full-path {
    color: #606266;
    font-size: 13px;
    flex: 1;
  }
}

.time-info {
  .create-time {
    color: #303133;
    font-size: 13px;
  }
  .time-diff {
    color: #909399;
    font-size: 12px;
    margin-top: 2px;
  }
}

.product-count-tag {
  cursor: pointer;
}

.no-products {
  color: #c0c4cc;
  font-style: italic;
  font-size: 12px;
}

.action-buttons {
  display: flex;
  gap: 4px;
  justify-content: center;
}

.no-subcategories {
  padding: 20px;
  text-align: center;
}

.empty-state {
  padding: 40px 0;

  .empty-tip {
    color: #909399;
    font-size: 14px;
    margin-top: 8px;
  }
}

.batch-actions {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1000;
  min-width: 400px;

  .batch-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;

    .batch-buttons {
      display: flex;
      gap: 8px;
    }
  }
}

// 表格样式调整
:deep(.el-table) {
  .el-table__row {
    &.el-table__row--level-0 {
      background-color: #f8f9fa;

      &:hover > td {
        background-color: #f0f2f5 !important;
      }
    }

    &.el-table__row--level-1 {
      background-color: #fff;
    }

    .product-tooltip {
      text-align: center;
      padding: 8px;
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .search-stats-bar {
    .stats-info {
      justify-content: flex-start;
      margin-top: 12px;
    }
  }

  .action-buttons {
    flex-direction: column;
    gap: 2px;
  }

  .batch-actions {
    left: 20px;
    right: 20px;
    transform: none;
    min-width: auto;
  }
}
</style>
