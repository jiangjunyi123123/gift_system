<template>
  <div class="product-form">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-left">
        <h1>{{ isEdit ? '编辑商品' : '添加商品' }}</h1>
        <p>{{ isEdit ? '修改商品信息和库存' : '添加新商品到系统' }}</p>
      </div>
      <div class="header-actions">
        <el-button @click="handleCancel" :icon="Close">
          取消
        </el-button>
        <el-button
          type="primary"
          @click="handleSubmit"
          :loading="loading"
          :icon="Check"
        >
          {{ isEdit ? '更新商品' : '创建商品' }}
        </el-button>
      </div>
    </div>

    <!-- 商品表单 -->
    <div class="form-container">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        label-position="top"
        class="product-form-content"
      >
        <el-row :gutter="24">
          <!-- 左侧：基础信息 -->
          <el-col :span="12">
            <el-card class="form-section">
              <template #header>
                <div class="card-header">
                  <span>基础信息</span>
                </div>
              </template>

              <!-- 商品名称 -->
              <el-form-item label="商品名称" prop="name">
                <el-input
                  v-model="form.name"
                  placeholder="请输入商品名称"
                  maxlength="255"
                  show-word-limit
                  @blur="generateProductCode"
                />
              </el-form-item>

              <!-- 货号 -->
              <el-form-item label="商品货号" prop="product_code">
                <el-input
                  v-model="form.product_code"
                  placeholder="自动生成货号，可手动修改"
                  maxlength="50"
                  :readonly="isEdit"
                >
                  <template #append>
                    <el-button
                      :icon="Refresh"
                      @click="generateProductCode"
                      :disabled="!form.name"
                    >
                      重新生成
                    </el-button>
                  </template>
                </el-input>
                <div class="form-tip" v-if="!isEdit">
                  根据商品名称自动生成，点击右侧按钮可重新生成
                </div>
              </el-form-item>

              <!-- 分类选择 -->
              <el-form-item label="商品分类" prop="category">
                <el-cascader
                  v-model="form.category"
                  :options="categoryOptions"
                  :props="cascaderProps"
                  placeholder="请选择商品分类"
                  style="width: 100%"
                  clearable
                  filterable
                />
              </el-form-item>

              <!-- 品牌 -->
              <el-form-item label="品牌">
                <el-input
                  v-model="form.brand"
                  placeholder="请输入品牌名称"
                  maxlength="100"
                />
              </el-form-item>

              <!-- 规格和单位 -->
              <el-row :gutter="12">
                <el-col :span="12">
                  <el-form-item label="规格">
                    <el-input
                      v-model="form.specification"
                      placeholder="如：500g、200ml"
                      maxlength="100"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="单位">
                    <el-input
                      v-model="form.unit"
                      placeholder="如：盒、袋、瓶"
                      maxlength="20"
                    />
                  </el-form-item>
                </el-col>
              </el-row>

              <!-- 价格和库存 -->
              <el-row :gutter="12">
                <el-col :span="12">
                  <el-form-item label="标准售价">
                    <el-input-number
                      v-model="form.price"
                      :min="0"
                      :precision="2"
                      :step="0.1"
                      controls-position="right"
                      placeholder="0.00"
                      style="width: 100%"
                    >
                      <template #prefix>¥</template>
                    </el-input-number>
                    <div class="form-tip">不填写默认为0</div>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="库存数量">
                    <el-input-number
                      v-model="form.stock_quantity"
                      :min="0"
                      :step="1"
                      controls-position="right"
                      placeholder="0"
                      style="width: 100%"
                    />
                    <div class="form-tip">不填写默认为0</div>
                  </el-form-item>
                </el-col>
              </el-row>

              <!-- 商品状态 -->
              <el-form-item label="商品状态">
                <el-switch
                  v-model="form.is_active"
                  active-text="上架"
                  inactive-text="下架"
                  :active-value="true"
                  :inactive-value="false"
                />
                <div class="form-tip">
                  {{ form.is_active ? '商品将在前台显示' : '商品将不会在前台显示' }}
                </div>
              </el-form-item>
            </el-card>
          </el-col>

          <!-- 右侧：图片和其他信息 -->
          <el-col :span="12">
            <!-- 商品图片 -->
            <el-card class="form-section">
              <template #header>
                <div class="card-header">
                  <span>商品图片</span>
                </div>
              </template>

              <div class="image-uploader">
                <!-- 图片预览 -->
                <div
                  v-if="imagePreviewUrl"
                  class="image-preview"
                  @mouseenter="showImageActions = true"
                  @mouseleave="showImageActions = false"
                >
                  <img :src="imagePreviewUrl" alt="商品图片" />

                  <!-- 图片操作按钮 -->
                  <div v-show="showImageActions" class="image-actions">
                    <el-button
                      size="small"
                      type="danger"
                      :icon="Delete"
                      @click="handleRemoveImage"
                    >
                      删除
                    </el-button>
                    <el-button
                      size="small"
                      type="primary"
                      :icon="ZoomIn"
                      @click="handlePreviewImage"
                    >
                      预览
                    </el-button>
                  </div>
                </div>

                <!-- 图片上传区域 -->
                <el-upload
                  v-else
                  class="image-upload"
                  :show-file-list="false"
                  :before-upload="beforeImageUpload"
                  accept="image/*"
                >
                  <div class="upload-area">
                    <el-icon size="40" class="upload-icon"><Plus /></el-icon>
                    <div class="upload-text">点击上传商品图片</div>
                    <div class="upload-tip">支持 JPG、PNG 格式，大小不超过 2MB</div>
                  </div>
                </el-upload>

                <!-- 图片上传提示 -->
                <div class="upload-tips">
                  <div class="tip-item">
                    <el-icon><InfoFilled /></el-icon>
                    <span>建议图片尺寸：800x800 像素</span>
                  </div>
                  <div class="tip-item">
                    <el-icon><InfoFilled /></el-icon>
                    <span>图片将自动显示价格和库存标签</span>
                  </div>
                </div>
              </div>
            </el-card>

            <!-- 描述和备注 -->
            <el-card class="form-section">
              <template #header>
                <div class="card-header">
                  <span>描述和备注</span>
                </div>
              </template>

              <!-- 商品描述 -->
              <el-form-item label="商品描述">
                <el-input
                  v-model="form.description"
                  type="textarea"
                  :rows="4"
                  placeholder="请输入商品描述信息"
                  maxlength="500"
                  show-word-limit
                />
              </el-form-item>

              <!-- 备注 -->
              <el-form-item label="备注">
                <el-input
                  v-model="form.notes"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入内部备注信息"
                  maxlength="500"
                  show-word-limit
                />
              </el-form-item>
            </el-card>

            <!-- 预览卡片 -->
            <el-card class="form-section preview-section" v-if="imagePreviewUrl">
              <template #header>
                <div class="card-header">
                  <span>前台预览效果</span>
                </div>
              </template>

              <div class="preview-card">
                <div class="preview-image-container">
                  <img :src="imagePreviewUrl" alt="预览图片" class="preview-image" />
                  <!-- 价格标签 -->
                  <div class="preview-price-tag" v-if="form.price && form.price > 0">
                    ¥{{ form.price || '0.00' }}
                  </div>
                  <!-- 库存标签 -->
                  <div class="preview-stock-tag" :class="getStockStatusClass(form.stock_quantity)">
                    {{ getStockStatusText(form.stock_quantity) }}
                  </div>
                </div>
                <div class="preview-info">
                  <h4 class="preview-name">{{ form.name || '商品名称' }}</h4>
                  <p class="preview-spec" v-if="form.specification">
                    {{ form.specification }}
                  </p>
                  <div class="preview-meta">
                    <span class="preview-code">{{ form.product_code || '货号' }}</span>
                    <span class="preview-stock">库存: {{ form.stock_quantity || 0 }}{{ form.unit }}</span>
                  </div>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </el-form>
    </div>

    <!-- 图片预览对话框 -->
    <el-dialog v-model="imagePreviewVisible" title="图片预览" width="60%">
      <img :src="imagePreviewUrl" alt="商品图片" style="width: 100%" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Check,
  Close,
  Plus,
  Delete,
  ZoomIn,
  InfoFilled,
  Refresh
} from '@element-plus/icons-vue'
import productAPI from '@/api/product.js'
import categoriesAPI from '@/api/categories.js'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// 响应式数据
const formRef = ref()
const loading = ref(false)
const imagePreviewVisible = ref(false)
const showImageActions = ref(false)
const categories = ref([])

// 表单数据
const form = reactive({
  name: '',
  product_code: '',
  category: null,
  brand: '',
  specification: '',
  unit: '',
  price: 0, // 默认为0，非必填
  stock_quantity: 0, // 默认为0，非必填
  description: '',
  notes: '',
  image: null,
  is_active: true
})

// 图片相关
const imagePreviewUrl = ref('')
const imageFile = ref(null)

// 计算属性
const isEdit = computed(() => route.name === 'ProductEdit')
const productId = computed(() => route.params.id)

const categoryOptions = computed(() => {
  // 构建级联选择器选项
  const buildTree = (categories, parentId = null) => {
    return categories
      .filter(cat => cat.parent === parentId)
      .map(cat => ({
        value: cat.id,
        label: cat.name,
        children: buildTree(categories, cat.id)
      }))
  }
  return buildTree(categories.value)
})

const cascaderProps = {
  value: 'value',
  label: 'label',
  children: 'children',
  checkStrictly: true,
  emitPath: false // 只选中最后一级
}

// 表单验证规则 - 移除价格的必填验证
const rules = {
  name: [
    { required: true, message: '请输入商品名称', trigger: 'blur' },
    { min: 1, max: 255, message: '商品名称长度在 1 到 255 个字符', trigger: 'blur' }
  ],
  product_code: [
    { required: true, message: '请输入商品货号', trigger: 'blur' },
    { min: 1, max: 50, message: '货号长度在 1 到 50 个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择商品分类', trigger: 'change' }
  ]
  // 移除 price 的必填验证
}

// 方法 - 自动生成货号
const generateProductCode = () => {
  if (!form.name || form.name.trim() === '') {
    return
  }

  try {
    // 获取商品名称的首字母大写
    const productName = form.name.trim()
    let productCode = ''

    // 处理中文名称：取每个字的首字母
    if (/[\u4e00-\u9fa5]/.test(productName)) {
      // 中文名称：取每个汉字的首字母拼音
      productCode = productName
        .split('')
        .map(char => {
          // 简化的中文转拼音首字母（实际项目中可以使用拼音库）
          if (/[\u4e00-\u9fa5]/.test(char)) {
            // 这里使用简化的映射，实际项目建议使用 pinyin 库
            const pinyinMap = {
              '测试': 'CS', '商品': 'SP', '礼品': 'LP', '食品': 'SP',
              '饮料': 'YL', '玩具': 'WJ', '服装': 'FZ', '电子': 'DZ',
              '家居': 'JJ', '美妆': 'MZ', '图书': 'TS', '运动': 'YD'
            }

            // 尝试从映射表中查找，如果没有就取字符本身
            for (const [key, value] of Object.entries(pinyinMap)) {
              if (key.includes(char)) {
                return value.charAt(0)
              }
            }
            return char
          } else {
            return char.toUpperCase()
          }
        })
        .filter(char => /[A-Z0-9]/.test(char))
        .join('')
    } else {
      // 英文名称：取每个单词的首字母
      productCode = productName
        .split(/\s+/)
        .map(word => word.charAt(0).toUpperCase())
        .join('')
    }

    // 如果生成的货号为空，使用默认值
    if (!productCode) {
      productCode = 'SP'
    }

    // 添加时间戳确保唯一性（可选）
    const timestamp = new Date().getTime().toString().slice(-4)
    form.product_code = `${productCode}${timestamp}`

    console.log('🔤 自动生成货号:', { 商品名称: productName, 生成货号: form.product_code })

  } catch (error) {
    console.error('生成货号失败:', error)
    // 如果生成失败，使用默认货号
    const timestamp = new Date().getTime().toString().slice(-4)
    form.product_code = `SP${timestamp}`
  }
}

const loadCategories = async () => {
  try {
    const response = await categoriesAPI.getCategories()
    categories.value = response.data
    console.log('📂 加载分类成功:', categories.value.length)
  } catch (error) {
    console.error('加载分类失败:', error)
    ElMessage.error('加载分类失败')
  }
}

const loadProduct = async () => {
  if (!isEdit.value) return

  try {
    loading.value = true
    const response = await productAPI.getProduct(productId.value)
    const product = response.data

    console.log('📦 加载商品详情:', product)

    // 填充表单数据
    Object.keys(form).forEach(key => {
      if (product[key] !== undefined && product[key] !== null) {
        form[key] = product[key]
      }
    })

    // 设置分类（直接使用分类ID）
    if (product.category && product.category.id) {
      form.category = product.category.id
    }

    // 设置图片预览
    if (product.image_url) {
      imagePreviewUrl.value = product.image_url
    } else if (product.image) {
      imagePreviewUrl.value = product.image
    }

  } catch (error) {
    console.error('加载商品失败:', error)
    ElMessage.error('加载商品失败')
    router.push('/products')
  } finally {
    loading.value = false
  }
}

const beforeImageUpload = (file) => {
  const isJPGOrPNG = file.type === 'image/jpeg' || file.type === 'image/png' || file.type === 'image/webp'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPGOrPNG) {
    ElMessage.error('图片只能是 JPG、PNG 或 WebP 格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!')
    return false
  }

  // 预览图片
  const reader = new FileReader()
  reader.onload = (e) => {
    imagePreviewUrl.value = e.target.result
  }
  reader.readAsDataURL(file)

  imageFile.value = file
  form.image = file
  return false // 手动处理上传
}

const handleRemoveImage = () => {
  imagePreviewUrl.value = ''
  imageFile.value = null
  form.image = null
}

const handlePreviewImage = () => {
  if (imagePreviewUrl.value) {
    imagePreviewVisible.value = true
  }
}

const handleSubmit = async () => {
  try {
    // 表单验证
    await formRef.value.validate()
    loading.value = true

    // 准备提交数据 - 确保价格和库存有默认值
    const submitData = {
      ...form,
      price: form.price || 0, // 确保价格有默认值
      stock_quantity: form.stock_quantity || 0, // 确保库存有默认值
      // 确保分类是单个ID（级联选择器返回的就是单个ID）
      category: form.category
    }

    console.log('📤 提交数据:', submitData)

    let response
    if (isEdit.value) {
      // 更新商品
      response = await productAPI.updateProduct(productId.value, submitData)
      ElMessage.success('商品更新成功')

      // 如果有新图片，上传图片
      if (imageFile.value) {
        await productAPI.uploadProductImage(productId.value, imageFile.value)
      }
    } else {
      // 创建商品
      response = await productAPI.createProduct(submitData)
      const newProductId = response.data.id
      ElMessage.success('商品创建成功')

      // 如果有图片，上传图片
      if (imageFile.value) {
        await productAPI.uploadProductImage(newProductId, imageFile.value)
      }
    }

    // 返回商品列表
    router.push('/products')

  } catch (error) {
    console.error('❌ 提交失败:', error)
    if (error.errors) {
      // 表单验证错误
      ElMessage.warning('请检查表单填写是否正确')
    } else {
      const errorMsg = error.response?.data?.detail || error.response?.data?.message || (isEdit.value ? '更新商品失败' : '创建商品失败')
      ElMessage.error(errorMsg)
    }
  } finally {
    loading.value = false
  }
}

const handleCancel = () => {
  router.push('/products')
}

const getStockStatusClass = (stock) => {
  if (stock === 0) return 'out-of-stock'
  if (stock < 10) return 'low-stock'
  return 'in-stock'
}

const getStockStatusText = (stock) => {
  if (stock === 0) return '缺货'
  if (stock < 10) return '库存紧张'
  return '有货'
}

// 监听商品名称变化，自动生成货号（只在添加模式下）
watch(() => form.name, (newName, oldName) => {
  if (!isEdit.value && newName && newName !== oldName) {
    // 延迟生成，避免用户还在输入时频繁生成
    setTimeout(() => {
      if (form.name === newName) {
        generateProductCode()
      }
    }, 500)
  }
})

// 生命周期
onMounted(() => {
  console.log('🚀 初始化商品表单')
  loadCategories()
  if (isEdit.value) {
    loadProduct()
  } else {
    // 添加模式下，初始化一个默认货号
    const timestamp = new Date().getTime().toString().slice(-4)
    form.product_code = `SP${timestamp}`
  }
})
</script>

<style scoped lang="scss">
.product-form {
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

.form-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.product-form-content {
  padding: 24px;
}

.form-section {
  margin-bottom: 24px;

  &:last-child {
    margin-bottom: 0;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
    color: #303133;
  }
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.image-uploader {
  .image-preview {
    position: relative;
    width: 100%;
    height: 200px;
    border: 2px dashed #dcdfe6;
    border-radius: 6px;
    overflow: hidden;
    cursor: pointer;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .image-actions {
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      display: flex;
      gap: 8px;
      background: rgba(0, 0, 0, 0.7);
      padding: 8px;
      border-radius: 4px;
    }
  }

  .image-upload {
    width: 100%;

    .upload-area {
      width: 100%;
      height: 200px;
      border: 2px dashed #dcdfe6;
      border-radius: 6px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: border-color 0.3s;

      &:hover {
        border-color: #409eff;
      }

      .upload-icon {
        color: #c0c4cc;
        margin-bottom: 12px;
      }

      .upload-text {
        color: #606266;
        font-size: 14px;
        margin-bottom: 8px;
      }

      .upload-tip {
        color: #909399;
        font-size: 12px;
      }
    }
  }

  .upload-tips {
    margin-top: 12px;

    .tip-item {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #909399;
      font-size: 12px;
      margin-bottom: 4px;

      .el-icon {
        font-size: 12px;
      }
    }
  }
}

.preview-section {
  .preview-card {
    border: 1px solid #ebeef5;
    border-radius: 6px;
    overflow: hidden;
    background: #f8f9fa;
  }

  .preview-image-container {
    position: relative;
    height: 150px;
    background: #f5f7fa;
    overflow: hidden;

    .preview-image {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .preview-price-tag {
      position: absolute;
      top: 8px;
      left: 8px;
      background: #ff6b6b;
      color: white;
      padding: 2px 6px;
      border-radius: 3px;
      font-size: 14px;
      font-weight: bold;
    }

    .preview-stock-tag {
      position: absolute;
      top: 8px;
      right: 8px;
      padding: 2px 6px;
      border-radius: 3px;
      font-size: 10px;
      font-weight: bold;
      color: white;

      &.out-of-stock {
        background: #909399;
      }

      &.low-stock {
        background: #e6a23c;
      }

      &.in-stock {
        background: #67c23a;
      }
    }
  }

  .preview-info {
    padding: 12px;

    .preview-name {
      margin: 0 0 4px 0;
      font-size: 14px;
      font-weight: 600;
      color: #303133;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .preview-spec {
      margin: 0 0 8px 0;
      color: #606266;
      font-size: 12px;
    }

    .preview-meta {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .preview-code {
        color: #909399;
        font-size: 11px;
      }

      .preview-stock {
        color: #606266;
        font-size: 11px;
        font-weight: 500;
      }
    }
  }
}

:deep(.el-form-item__label) {
  font-weight: 500;
}

:deep(.el-card__header) {
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
}

:deep(.el-input-number) {
  width: 100%;
}

:deep(.el-input-group__append) {
  background-color: #f5f7fa;
  border-left: 1px solid #dcdfe6;
}
</style>
