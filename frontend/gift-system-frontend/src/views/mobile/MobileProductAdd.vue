<template>
  <div class="product-add">
    <!-- 顶部导航 -->
    <van-nav-bar
      :title="isEdit ? '编辑商品' : '添加商品'"
      left-arrow
      @click-left="$router.back()"
    >
      <template #right>
        <van-button size="small" type="primary" :loading="saving" @click="saveProduct">
          保存
        </van-button>
      </template>
    </van-nav-bar>

    <!-- 表单内容 -->
    <div class="form-content">
      <!-- 商品图片 - 核心！大图展示 -->
      <div class="image-section">
        <div class="image-preview" @click="showImagePicker = true">
          <img v-if="imagePreview" :src="imagePreview" class="preview-img" />
          <div v-else class="upload-placeholder">
            <van-icon name="photograph" size="48" />
            <span>点击拍照或选择图片</span>
            <span class="tip">商品图片是核心，请确保清晰</span>
          </div>
          <div v-if="imagePreview" class="change-btn">
            <van-icon name="photograph" size="16" />
            <span>更换图片</span>
          </div>
        </div>
      </div>

      <!-- 基本信息 -->
      <van-cell-group inset title="基本信息">
        <van-field
          v-model="form.name"
          label="商品名称"
          placeholder="请输入商品名称"
          required
          :rules="[{ required: true, message: '请输入商品名称' }]"
        />
        <van-field
          v-model="form.product_code"
          label="货号"
          placeholder="请输入货号（可自动生成）"
        />
        <van-field
          v-model="form.specification"
          label="规格"
          placeholder="如: 大号/红色"
        />
        <van-field
          v-model="form.brand"
          label="品牌"
          placeholder="请输入品牌"
        />
      </van-cell-group>

      <!-- 价格库存 -->
      <van-cell-group inset title="价格库存">
        <van-field
          v-model="form.price"
          type="number"
          label="销售价"
          placeholder="请输入销售价"
          required
        >
          <template #button>元</template>
        </van-field>
        <van-field
          v-model="form.cost_price"
          type="number"
          label="成本价"
          placeholder="请输入成本价"
        >
          <template #button>元</template>
        </van-field>
        <van-field
          v-model="form.stock_quantity"
          type="digit"
          label="库存数量"
          placeholder="请输入库存数量"
        >
          <template #button>件</template>
        </van-field>
        <van-field
          v-model="form.unit"
          label="单位"
          placeholder="如: 件、盒、个"
        />
      </van-cell-group>

      <!-- 分类选择 -->
      <van-cell-group inset title="分类">
        <van-field
          v-model="categoryName"
          is-link
          readonly
          label="商品分类"
          placeholder="请选择分类"
          @click="showCategoryPicker = true"
        />
      </van-cell-group>

      <!-- 其他信息 -->
      <van-cell-group inset title="其他信息">
        <van-field
          v-model="form.description"
          type="textarea"
          label="商品描述"
          placeholder="请输入商品描述"
          rows="3"
          autosize
        />
        <van-cell title="上架状态">
          <template #right-icon>
            <van-switch v-model="form.is_active" size="24" />
          </template>
        </van-cell>
      </van-cell-group>
    </div>

    <!-- 图片选择器 -->
    <van-action-sheet
      v-model:show="showImagePicker"
      :actions="imageActions"
      @select="onImageSelect"
      cancel-text="取消"
    />

    <!-- 分类选择器 -->
    <van-popup v-model:show="showCategoryPicker" round position="bottom">
      <van-picker
        :columns="categoryColumns"
        @confirm="onCategoryConfirm"
        @cancel="showCategoryPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import { Camera, CameraResultType, CameraSource } from '@capacitor/camera'
import productAPI from '@/api/product.js'

const router = useRouter()
const route = useRoute()

// 是否编辑模式
const isEdit = computed(() => !!route.params.id)
const saving = ref(false)

// 表单数据
const form = ref({
  name: '',
  product_code: '',
  specification: '',
  brand: '',
  price: '',
  cost_price: '',
  stock_quantity: '0',
  unit: '件',
  category: null,
  description: '',
  is_active: true
})

// 图片相关
const imagePreview = ref('')
const imageBase64 = ref('')
const showImagePicker = ref(false)

const imageActions = [
  { name: '📷 拍照', action: 'camera' },
  { name: '🖼️ 从相册选择', action: 'gallery' }
]

// 分类相关
const categories = ref([])
const categoryName = ref('')
const showCategoryPicker = ref(false)
const categoryColumns = computed(() => {
  return categories.value.map(c => ({
    text: c.name,
    value: c.id
  }))
})

// 图片选择
const onImageSelect = async (action) => {
  showImagePicker.value = false
  
  try {
    let source = CameraSource.Camera
    if (action.action === 'gallery') {
      source = CameraSource.Photos
    }
    
    const image = await Camera.getPhoto({
      quality: 80,
      allowEditing: true,
      resultType: CameraResultType.Base64,
      source: source,
      width: 800,
      height: 800
    })
    
    imageBase64.value = image.base64String
    imagePreview.value = `data:image/jpeg;base64,${image.base64String}`
    
  } catch (error) {
    if (error.message !== 'User cancelled photos app') {
      console.error('获取图片失败:', error)
      showToast('获取图片失败')
    }
  }
}

// 分类确认
const onCategoryConfirm = ({ selectedOptions }) => {
  if (selectedOptions && selectedOptions[0]) {
    form.value.category = selectedOptions[0].value
    categoryName.value = selectedOptions[0].text
  }
  showCategoryPicker.value = false
}

// 加载分类
const loadCategories = async () => {
  try {
    const res = await productAPI.getCategories()
    categories.value = res.data || []
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

// 加载商品详情（编辑模式）
const loadProduct = async () => {
  if (!isEdit.value) return
  
  try {
    const res = await productAPI.getProduct(route.params.id)
    const product = res.data
    
    form.value = {
      name: product.name || '',
      product_code: product.product_code || '',
      specification: product.specification || '',
      brand: product.brand || '',
      price: product.price?.toString() || '',
      cost_price: product.cost_price?.toString() || '',
      stock_quantity: product.stock_quantity?.toString() || '0',
      unit: product.unit || '件',
      category: product.category || null,
      description: product.description || '',
      is_active: product.is_active !== false
    }
    
    if (product.image_url) {
      imagePreview.value = product.image_url
    }
    
    if (product.category_name) {
      categoryName.value = product.category_name
    }
    
  } catch (error) {
    console.error('加载商品失败:', error)
    showToast('加载商品失败')
  }
}

// 保存商品
const saveProduct = async () => {
  if (!form.value.name) {
    showToast('请输入商品名称')
    return
  }
  if (!form.value.price) {
    showToast('请输入销售价')
    return
  }
  
  saving.value = true
  
  try {
    const data = {
      name: form.value.name,
      product_code: form.value.product_code || `P${Date.now()}`,
      specification: form.value.specification,
      brand: form.value.brand,
      price: parseFloat(form.value.price),
      cost_price: form.value.cost_price ? parseFloat(form.value.cost_price) : null,
      stock_quantity: parseInt(form.value.stock_quantity) || 0,
      unit: form.value.unit || '件',
      category: form.value.category,
      description: form.value.description,
      is_active: form.value.is_active
    }
    
    let productId
    
    if (isEdit.value) {
      await productAPI.updateProduct(route.params.id, data)
      productId = route.params.id
    } else {
      const res = await productAPI.createProduct(data)
      productId = res.data.id
    }
    
    // 如果有新图片，上传图片
    if (imageBase64.value) {
      try {
        await productAPI.updateProductImage(productId, {
          image: `data:image/jpeg;base64,${imageBase64.value}`
        })
      } catch (imgError) {
        console.error('图片上传失败:', imgError)
        // 图片上传失败不影响商品保存
      }
    }
    
    showSuccessToast(isEdit.value ? '修改成功' : '添加成功')
    router.back()
    
  } catch (error) {
    console.error('保存失败:', error)
    showToast(error.message || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadProduct()
})
</script>

<style scoped>
.product-add {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 20px;
}

.form-content {
  padding: 12px 0;
}

.image-section {
  padding: 16px;
}

.image-preview {
  position: relative;
  width: 100%;
  height: 280px;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.preview-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #c8c9cc;
}

.upload-placeholder span {
  margin-top: 8px;
  font-size: 14px;
}

.upload-placeholder .tip {
  font-size: 12px;
  color: #969799;
  margin-top: 4px;
}

.change-btn {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.5);
  color: #fff;
  padding: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font-size: 14px;
}

:deep(.van-cell-group__title) {
  padding: 16px 16px 8px;
  color: #323233;
  font-weight: 600;
}

:deep(.van-cell-group--inset) {
  margin: 0 12px 12px;
  border-radius: 12px;
}
</style>





