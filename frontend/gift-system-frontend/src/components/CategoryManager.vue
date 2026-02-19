<template>
  <el-dialog
    v-model="dialogVisible"
    :title="dialogTitle"
    width="800px"
    :before-close="handleClose"
  >
    <!-- 分类管理内容 -->
    <div class="category-manager">
      <!-- 操作工具栏 -->
      <div class="toolbar">
        <el-button type="primary" @click="handleAddCategory" :icon="Plus">
          添加分类
        </el-button>
        <el-button @click="refreshCategories" :icon="Refresh">
          刷新
        </el-button>
        <div class="search-box">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索分类名称..."
            :prefix-icon="Search"
            clearable
            style="width: 200px"
          />
        </div>
      </div>

      <!-- 分类树形表格 -->
      <div class="category-tree">
        <el-table
          :data="filteredCategories"
          :row-key="row => row.id"
          :tree-props="{ children: 'subcategories', hasChildren: 'hasChildren' }"
          default-expand-all
          v-loading="loading"
          style="width: 100%"
        >
          <!-- 分类名称 -->
          <el-table-column label="分类名称" min-width="200">
            <template #default="{ row }">
              <div class="category-name-cell">
                <el-icon v-if="row.level === 1" class="category-icon"><Folder /></el-icon>
                <el-icon v-else class="subcategory-icon"><Document /></el-icon>
                <span class="category-name">{{ row.name }}</span>
                <el-tag
                  v-if="row.level === 1"
                  size="small"
                  type="primary"
                  effect="plain"
                >
                  主分类
                </el-tag>
                <el-tag
                  v-else
                  size="small"
                  type="success"
                  effect="plain"
                >
                  子分类
                </el-tag>
              </div>
            </template>
          </el-table-column>

          <!-- 完整路径 -->
          <el-table-column label="完整路径" min-width="200">
            <template #default="{ row }">
              <span class="full-path">{{ row.full_path }}</span>
            </template>
          </el-table-column>

          <!-- 商品数量 -->
          <el-table-column label="商品数量" width="100" align="center">
            <template #default="{ row }">
              <el-tag v-if="getProductCount(row) > 0" type="info" size="small">
                {{ getProductCount(row) }}
              </el-tag>
              <span v-else class="no-products">-</span>
            </template>
          </el-table-column>

          <!-- 创建时间 -->
          <el-table-column label="创建时间" width="150">
            <template #default="{ row }">
              <span class="create-time">{{ formatTime(row.created_at) }}</span>
            </template>
          </el-table-column>

          <!-- 操作 -->
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <!-- 添加子分类按钮（仅限一级分类） -->
                <el-button
                  v-if="row.level === 1"
                  size="small"
                  @click="handleAddSubCategory(row)"
                  :icon="Plus"
                  title="添加子分类"
                >
                  添加子类
                </el-button>

                <!-- 编辑按钮 -->
                <el-button
                  size="small"
                  @click="handleEdit(row)"
                  :icon="Edit"
                  title="编辑分类"
                >
                  编辑
                </el-button>

                <!-- 删除按钮 -->
                <el-button
                  size="small"
                  type="danger"
                  @click="handleDelete(row)"
                  :icon="Delete"
                  title="删除分类"
                  :disabled="!canDelete(row)"
                >
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 空状态 -->
      <div class="empty-state" v-if="filteredCategories.length === 0 && !loading">
        <el-empty description="暂无分类数据">
          <el-button type="primary" @click="handleAddCategory">
            添加第一个分类
          </el-button>
        </el-empty>
      </div>
    </div>

    <!-- 分类表单对话框 -->
    <CategoryFormDialog
      v-model="formDialogVisible"
      :category="currentCategory"
      :parent-category="parentCategory"
      :mode="formMode"
      @success="handleFormSuccess"
    />
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus,
  Refresh,
  Search,
  Edit,
  Delete,
  Folder,
  Document
} from '@element-plus/icons-vue'
import categoriesAPI from '@/api/categories.js'  // 更新：使用独立分类API
import CategoryFormDialog from './CategoryFormDialog.vue'

// Props
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'refresh'])

// 响应式数据
const dialogVisible = ref(false)
const categories = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const formDialogVisible = ref(false)
const currentCategory = ref(null)
const parentCategory = ref(null)
const formMode = ref('create') // 'create' | 'edit'

// 计算属性
const dialogTitle = computed(() => '商品分类管理')

const filteredCategories = computed(() => {
  if (!searchKeyword.value) {
    return categories.value
  }

  const filter = (items) => {
    return items.filter(item => {
      const match = item.name.toLowerCase().includes(searchKeyword.value.toLowerCase()) ||
                   item.full_path.toLowerCase().includes(searchKeyword.value.toLowerCase())

      if (item.subcategories && item.subcategories.length > 0) {
        const filteredSubcategories = filter(item.subcategories)
        if (filteredSubcategories.length > 0) {
          item.subcategories = filteredSubcategories
          return true
        }
      }

      return match
    })
  }

  return filter([...categories.value])
})

// 方法
const loadCategories = async () => {
  loading.value = true
  try {
    // 更新：使用独立的分类API
    const response = await categoriesAPI.getCategories()
    categories.value = response.data
  } catch (error) {
    console.error('加载分类失败:', error)
    ElMessage.error('加载分类失败')
  } finally {
    loading.value = false
  }
}

const refreshCategories = () => {
  loadCategories()
  emit('refresh')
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

const handleClose = () => {
  dialogVisible.value = false
}

const canDelete = (category) => {
  // 如果有子分类或有商品关联，不能删除
  if (category.subcategories && category.subcategories.length > 0) {
    return false
  }
  // 这里可以添加检查是否有商品关联的逻辑
  return true
}

const getProductCount = (category) => {
  // 这里可以添加获取分类商品数量的逻辑
  // 暂时返回0，实际使用时需要从后端获取
  return 0
}

const formatTime = (timeString) => {
  if (!timeString) return '-'
  return new Date(timeString).toLocaleDateString('zh-CN')
}

// 监听
watch(() => props.modelValue, (newVal) => {
  dialogVisible.value = newVal
  if (newVal) {
    loadCategories()
  }
})

watch(dialogVisible, (newVal) => {
  emit('update:modelValue', newVal)
  if (!newVal) {
    searchKeyword.value = ''
  }
})
</script>

<style scoped>
.category-manager {
  padding: 0;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 0 4px;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
}

.category-tree {
  min-height: 400px;
  max-height: 60vh;
  overflow-y: auto;
}

:deep(.category-tree .el-table) {
  .el-table__row {
    .category-name-cell {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .category-icon {
      color: #e6a23c;
    }

    .subcategory-icon {
      color: #67c23a;
    }

    .category-name {
      font-weight: 500;
    }

    .full-path {
      color: #606266;
      font-size: 13px;
    }

    .no-products {
      color: #c0c4cc;
      font-style: italic;
    }

    .create-time {
      color: #909399;
      font-size: 12px;
    }

    .action-buttons {
      display: flex;
      gap: 4px;
    }
  }

  /* 树形表格样式调整 */
  .el-table__row--level-0 {
    background-color: #f8f9fa;
  }

  .el-table__row--level-1 {
    background-color: #fff;
  }
}

.empty-state {
  padding: 40px 0;
  text-align: center;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .toolbar {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }

  .action-buttons {
    flex-direction: column;
    gap: 2px !important;
  }
}
</style>
