<template>
  <el-dialog
    v-model="dialogVisible"
    :title="dialogTitle"
    width="500px"
    :before-close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="100px"
      label-position="left"
    >
      <!-- 分类名称 -->
      <el-form-item label="分类名称" prop="name">
        <el-input
          v-model="form.name"
          placeholder="请输入分类名称"
          maxlength="100"
          show-word-limit
        />
      </el-form-item>

      <!-- 分类级别 -->
      <el-form-item label="分类级别" prop="level" v-if="isCreateMode">
        <el-radio-group v-model="form.level">
          <el-radio :label="1">一级分类（主分类）</el-radio>
          <el-radio
            :label="2"
            :disabled="!parentCategory"
          >
            二级分类（子分类）
          </el-radio>
        </el-radio-group>
        <div class="form-tip" v-if="form.level === 2 && parentCategory">
          将创建在 "{{ parentCategory.name }}" 下的子分类
        </div>
      </el-form-item>

      <!-- 上级分类（仅二级分类可编辑） -->
      <el-form-item
        label="上级分类"
        prop="parent"
        v-if="form.level === 2 && isCreateMode"
      >
        <el-select
          v-model="form.parent"
          placeholder="请选择上级分类"
          style="width: 100%"
          filterable
        >
          <el-option
            v-for="category in parentCategories"
            :key="category.id"
            :label="category.name"
            :value="category.id"
          />
        </el-select>
      </el-form-item>

      <!-- 显示当前上级分类（编辑模式） -->
      <el-form-item
        label="上级分类"
        v-else-if="form.level === 2 && !isCreateMode"
      >
        <div class="current-parent">
          {{ currentParentName }}
        </div>
      </el-form-item>

      <!-- 操作按钮 -->
      <el-form-item class="form-actions">
        <el-button @click="handleClose">取消</el-button>
        <el-button
          type="primary"
          @click="handleSubmit"
          :loading="loading"
        >
          {{ isCreateMode ? '创建' : '更新' }}
        </el-button>
      </el-form-item>
    </el-form>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import categoriesAPI from '@/api/categories.js'  // 更新：使用独立分类API

// Props
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  category: {
    type: Object,
    default: null
  },
  parentCategory: {
    type: Object,
    default: null
  },
  mode: {
    type: String,
    default: 'create' // 'create' | 'edit'
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'success'])

// 响应式数据
const dialogVisible = ref(false)
const formRef = ref()
const loading = ref(false)
const parentCategories = ref([])

// 表单数据
const form = reactive({
  name: '',
  level: 1,
  parent: null
})

// 计算属性
const dialogTitle = computed(() => {
  if (props.mode === 'edit') {
    return '编辑分类'
  }
  return props.parentCategory ? '添加子分类' : '添加分类'
})

const isCreateMode = computed(() => props.mode === 'create')

const currentParentName = computed(() => {
  if (props.category && props.category.parent) {
    return props.category.parent.name
  }
  return '无'
})

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { min: 1, max: 100, message: '分类名称长度在 1 到 100 个字符', trigger: 'blur' }
  ],
  level: [
    { required: true, message: '请选择分类级别', trigger: 'change' }
  ],
  parent: [
    {
      required: true,
      message: '请选择上级分类',
      trigger: 'change',
      validator: (rule, value, callback) => {
        if (form.level === 2 && !value) {
          callback(new Error('二级分类必须选择上级分类'))
        } else {
          callback()
        }
      }
    }
  ]
}

// 方法
const loadParentCategories = async () => {
  try {
    // 更新：使用独立的分类API
    const response = await categoriesAPI.getCategories()
    parentCategories.value = response.data.filter(cat => cat.level === 1)
  } catch (error) {
    console.error('加载父分类失败:', error)
  }
}

const resetForm = () => {
  form.name = ''
  form.level = 1
  form.parent = null

  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

const initForm = () => {
  resetForm()

  if (props.mode === 'edit' && props.category) {
    // 编辑模式
    form.name = props.category.name
    form.level = props.category.level
    if (props.category.parent) {
      form.parent = props.category.parent.id
    }
  } else if (props.mode === 'create' && props.parentCategory) {
    // 创建子分类
    form.level = 2
    form.parent = props.parentCategory.id
  }
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    loading.value = true

    const submitData = {
      name: form.name,
      level: form.level
    }

    if (form.level === 2 && form.parent) {
      submitData.parent = form.parent
    }

    let response
    if (props.mode === 'edit') {
      // 更新：使用独立的分类API
      response = await categoriesAPI.updateCategory(props.category.id, submitData)
      ElMessage.success('分类更新成功')
    } else {
      // 更新：使用独立的分类API
      response = await categoriesAPI.createCategory(submitData)
      ElMessage.success('分类创建成功')
    }

    emit('success', response.data)
    handleClose()

  } catch (error) {
    if (error.errors) {
      ElMessage.error('请检查表单填写是否正确')
    } else {
      console.error('提交失败:', error)
      ElMessage.error(props.mode === 'edit' ? '更新分类失败' : '创建分类失败')
    }
  } finally {
    loading.value = false
  }
}

const handleClose = () => {
  dialogVisible.value = false
}

// 监听
watch(() => props.modelValue, (newVal) => {
  dialogVisible.value = newVal
  if (newVal) {
    initForm()
    if (isCreateMode.value) {
      loadParentCategories()
    }
  }
})

watch(dialogVisible, (newVal) => {
  emit('update:modelValue', newVal)
})

// 监听级别变化
watch(() => form.level, (newLevel) => {
  if (newLevel === 1) {
    form.parent = null
  }
})
</script>

<style scoped>
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}

.current-parent {
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 4px;
  color: #606266;
  font-size: 14px;
}

.form-actions {
  margin-bottom: 0;
  padding-top: 16px;
  text-align: right;
}

:deep(.el-radio) {
  margin-right: 16px;
}

:deep(.el-form-item__label) {
  font-weight: 500;
}
</style>
