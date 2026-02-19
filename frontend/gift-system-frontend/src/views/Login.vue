<template>
  <div class="login-container">
    <!-- 动态背景图片 -->
    <div class="login-bg">
      <div class="bg-image" :style="bgStyle"></div>
      <div class="bg-overlay"></div>
      <div class="bg-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
      </div>
    </div>

    <!-- 登录表单 -->
    <div class="login-form-wrapper">
      <div class="login-form">
        <!-- 头部 -->
        <div class="form-header">
          <div class="logo">
            <div class="logo-icon">
              <el-icon size="32"><Goods /></el-icon>
            </div>
            <h1 class="brand-phrase brand-phrase-login">
              <span class="brand-phrase-main">吾悦有礼</span>
              <span class="brand-phrase-sep">，</span>
              <span class="brand-phrase-sub">高端定制</span>
            </h1>
          </div>
          <p class="welcome-text">欢迎回来，请登录您的账户</p>
        </div>

        <!-- 表单内容 -->
        <el-form
          :model="loginForm"
          :rules="loginRules"
          ref="loginFormRef"
          size="large"
          class="custom-form"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
              clearable
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              clearable
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <!-- 记住我和忘记密码 -->
          <div class="form-options">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            <el-link type="primary" :underline="false" @click="handleForgotPassword">
              忘记密码?
            </el-link>
          </div>

          <el-form-item>
            <el-button
              type="primary"
              @click="handleLogin"
              :loading="loading"
              class="login-btn"
            >
              <template #loading>
                <span class="loading-text">登录中...</span>
              </template>
              <template #default>
                <span class="btn-text">登录</span>
              </template>
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 底部链接 -->
        <div class="form-footer">
          <span class="footer-text">还没有账户?</span>
          <el-link
            type="primary"
            :underline="false"
            @click="$router.push('/register')"
            class="register-link"
          >
            立即注册
          </el-link>
        </div>

        <!-- 版本信息 -->
        <div class="version-info">
          <span>v1.0.0 © 2025 吾悦有礼贸易有限管理系统</span>
        </div>
      </div>
    </div>

    <!-- 忘记密码对话框 -->
    <el-dialog
      v-model="forgotPasswordVisible"
      title="找回密码"
      width="400px"
      center
    >
      <div class="forgot-password-dialog">
        <p>联系系统管理员</p>
        <div class="admin-contact">
          <p><strong>管理员邮箱：</strong>1320581546@qq.com</p>
          <p><strong>联系电话：</strong>18814096589</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="forgotPasswordVisible = false">关闭</el-button>
        <el-button type="primary" @click="copyAdminContact">复制联系方式</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElNotification } from 'element-plus'
import { User, Lock, Goods } from '@element-plus/icons-vue'  // 添加 Goods 图标
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const loginFormRef = ref()
const loading = ref(false)
const rememberMe = ref(false)
const forgotPasswordVisible = ref(false)
const currentBgIndex = ref(0)

// 背景图片列表 - 使用更明亮的背景图片
const backgroundImages = [
  '/src/assets/images/background2.jpg',
  'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80',
  'https://images.unsplash.com/photo-1513151233558-d860c5398176?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80',
]

// 计算属性：当前背景样式
const bgStyle = computed(() => {
  return {
    backgroundImage: `url(${backgroundImages[currentBgIndex.value]})`,
    animation: 'backgroundPan 30s ease-in-out infinite'
  }
})

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度为 3 到 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少为 6 个字符', trigger: 'blur' }
  ]
}

// 从本地存储加载记住的用户名
onMounted(() => {
  const savedUsername = localStorage.getItem('remembered_username')
  if (savedUsername) {
    loginForm.username = savedUsername
    rememberMe.value = true
  }

  // 启动背景轮播
  startBackgroundRotation()
})

// 背景图片轮播
const startBackgroundRotation = () => {
  setInterval(() => {
    currentBgIndex.value = (currentBgIndex.value + 1) % backgroundImages.length
  }, 8000) // 每8秒切换一次背景
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    // 表单验证
    await loginFormRef.value.validate()

    // 设置加载状态
    loading.value = true

    // 记住用户名
    if (rememberMe.value) {
      localStorage.setItem('remembered_username', loginForm.username)
    } else {
      localStorage.removeItem('remembered_username')
    }

    console.log('开始登录，用户名:', loginForm.username)

    // 调用登录接口 - 使用 authStore
    await authStore.login(loginForm)

    // 登录成功提示
    ElNotification({
      title: '登录成功',
      message: `欢迎回来，${loginForm.username}！`,
      type: 'success',
      duration: 2000
    })

    // 跳转到首页
    router.push('/dashboard')

  } catch (error) {
    // 错误处理
    console.error('登录错误详情:', error)

    if (error.response) {
      // 后端返回的错误
      const errorMsg = error.response.data?.detail ||
                      error.response.data?.message ||
                      error.response.data?.non_field_errors?.[0] ||
                      '登录失败'
      ElMessage.error(errorMsg)
    } else if (error.fields) {
      // 表单验证错误
      ElMessage.warning('请完善表单信息')
    } else if (error.message) {
      // 其他错误
      ElMessage.error(error.message)
    } else {
      ElMessage.error('登录失败，请检查网络连接')
    }
  } finally {
    loading.value = false
  }
}

const handleForgotPassword = () => {
  forgotPasswordVisible.value = true
}

const copyAdminContact = async () => {
  const contactInfo = `管理员邮箱：1320581546@qq.com\n联系电话：18814096589`
  try {
    await navigator.clipboard.writeText(contactInfo)
    ElMessage.success('联系方式已复制到剪贴板')
    forgotPasswordVisible.value = false
  } catch (err) {
    ElMessage.error('复制失败，请手动记录')
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  position: relative;
  overflow: hidden;
}

/* 动态背景样式 */
.login-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  overflow: hidden;
}

.bg-image {
  position: absolute;
  top: -10%;
  left: -10%;
  width: 120%;
  height: 120%;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  filter: brightness(1.1) saturate(1.2); /* 提高亮度和饱和度 */
}

.bg-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  /* 使用更明亮的覆盖层 */
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.2) 0%,
    rgba(255, 255, 255, 0.1) 50%,
    rgba(255, 255, 255, 0.3) 100%
  );
  z-index: 1;
}

.bg-shapes {
  position: relative;
  width: 100%;
  height: 100%;
  z-index: 2;
}

.shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.15); /* 更亮的形状 */
  animation: float 8s ease-in-out infinite;
  backdrop-filter: blur(10px);
}

.shape-1 {
  width: 200px;
  height: 200px;
  top: 10%;
  right: 10%;
  animation-delay: 0s;
}

.shape-2 {
  width: 150px;
  height: 150px;
  bottom: 15%;
  left: 5%;
  animation-delay: 2s;
}

.shape-3 {
  width: 100px;
  height: 100px;
  bottom: 25%;
  right: 20%;
  animation-delay: 4s;
}

/* 背景移动动画 - 上下左右移动 */
@keyframes backgroundPan {
  0% {
    transform: scale(1.1) translate(0%, 0%);
  }
  25% {
    transform: scale(1.1) translate(-2%, 2%);
  }
  50% {
    transform: scale(1.1) translate(2%, -2%);
  }
  75% {
    transform: scale(1.1) translate(-1%, -1%);
  }
  100% {
    transform: scale(1.1) translate(0%, 0%);
  }
}

/* 更流畅的漂浮动画 */
@keyframes float {
  0%, 100% {
    transform: translateY(0px) translateX(0px) rotate(0deg);
    opacity: 0.8;
  }
  25% {
    transform: translateY(-15px) translateX(10px) rotate(90deg);
    opacity: 1;
  }
  50% {
    transform: translateY(0px) translateX(20px) rotate(180deg);
    opacity: 0.8;
  }
  75% {
    transform: translateY(15px) translateX(10px) rotate(270deg);
    opacity: 1;
  }
}

/* 表单容器 - 完全居左，只留少量空隙 */
.login-form-wrapper {
  position: relative;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: flex-start;
  width: 100%;
  padding: 20px;
  margin-left: 5%; /* 只留5%的空隙，完全靠左 */
}

.login-form {
  width: 100%;
  max-width: 420px;
  padding: 40px 35px;
  background: rgba(255, 255, 255, 0.92); /* 更透明的背景 */
  backdrop-filter: blur(15px);
  border-radius: 20px;
  box-shadow:
    0 20px 40px rgba(0, 0, 0, 0.1),
    0 0 0 1px rgba(255, 255, 255, 0.2); /* 添加白色边框效果 */
  border: 1px solid rgba(255, 255, 255, 0.3);
}

/* 头部样式 */
.form-header {
  text-align: left;
  margin-bottom: 35px;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 15px;
  margin-bottom: 12px;
}

/* Logo图标样式 */
.logo-icon {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 12px;
  color: white;
  box-shadow:
    0 8px 20px rgba(102, 126, 234, 0.3),
    0 0 0 1px rgba(255, 255, 255, 0.5);
  transition: all 0.3s ease;
}

.logo-icon:hover {
  transform: scale(1.05) rotate(5deg);
  box-shadow:
    0 12px 30px rgba(102, 126, 234, 0.4),
    0 0 0 1px rgba(255, 255, 255, 0.8);
}

.logo h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  letter-spacing: 0.18em;
}
.logo h1.brand-phrase-login .brand-phrase-main {
  font-weight: 700;
  letter-spacing: 0.22em;
  /* 粉色到玫瑰金渐变 */
  background: linear-gradient(135deg, #ff9fb8 0%, #f08ba9 30%, #e8c4a0 70%, #d4a574 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.logo h1.brand-phrase-login .brand-phrase-sep {
  font-weight: 500;
  /* 玫瑰金 */
  color: #e8b594;
  opacity: 0.9;
  margin: 0 0.05em;
}
.logo h1.brand-phrase-login .brand-phrase-sub {
  font-weight: 600;
  letter-spacing: 0.18em;
  /* 玫瑰金到深金 */
  background: linear-gradient(135deg, #e8c4a0 0%, #d4a574 50%, #b8956a 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.logo h1.brand-phrase-login {
  /* 粉金光晕 */
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.08)) drop-shadow(0 2px 8px rgba(240, 139, 169, 0.25));
}

.welcome-text {
  margin: 0;
  color: #5a6c7d;
  font-size: 14px;
  text-align: left;
  font-weight: 500;
}

/* 表单样式 */
.custom-form {
  margin-bottom: 25px;
}

:deep(.el-input__wrapper) {
  border-radius: 12px;
  box-shadow:
    0 2px 8px rgba(0, 0, 0, 0.1),
    inset 0 1px 2px rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.5);
}

:deep(.el-input__wrapper:hover) {
  box-shadow:
    0 4px 12px rgba(102, 126, 234, 0.15),
    inset 0 1px 2px rgba(255, 255, 255, 0.9);
  border-color: rgba(102, 126, 234, 0.3);
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow:
    0 4px 16px rgba(102, 126, 234, 0.25),
    inset 0 1px 2px rgba(255, 255, 255, 0.9);
  border-color: rgba(102, 126, 234, 0.5);
}

/* 表单选项 */
.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

:deep(.el-checkbox__label) {
  color: #5a6c7d;
  font-size: 14px;
  font-weight: 500;
}

/* 登录按钮 */
.login-btn {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  transition: all 0.3s ease;
  box-shadow:
    0 4px 15px rgba(102, 126, 234, 0.3),
    0 2px 4px rgba(0, 0, 0, 0.1);
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow:
    0 8px 25px rgba(102, 126, 234, 0.4),
    0 4px 8px rgba(0, 0, 0, 0.15);
}

.login-btn:active {
  transform: translateY(0px);
}

.btn-text {
  letter-spacing: 1px;
}

.loading-text {
  letter-spacing: 1px;
}

/* 底部链接 */
.form-footer {
  text-align: left;
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.footer-text {
  color: #5a6c7d;
  font-size: 14px;
  margin-right: 8px;
  font-weight: 500;
}

.register-link {
  font-weight: 600;
}

/* 版本信息 */
.version-info {
  text-align: left;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.version-info span {
  color: #8a9ba8;
  font-size: 12px;
  font-weight: 500;
}

/* 忘记密码对话框 */
.forgot-password-dialog {
  text-align: center;
}

.admin-contact {
  margin-top: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  text-align: left;
}

.admin-contact p {
  margin: 8px 0;
  color: #555;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .login-form-wrapper {
    margin-left: 4%; /* 大屏幕稍微靠右一点 */
  }
}

@media (max-width: 992px) {
  .login-form-wrapper {
    margin-left: 3%; /* 中等屏幕适中位置 */
  }
}

@media (max-width: 768px) {
  .login-form-wrapper {
    justify-content: center;
    margin-left: 0;
  }

  .form-header {
    text-align: center;
  }

  .logo {
    justify-content: center;
  }

  .welcome-text {
    text-align: center;
  }

  .form-footer {
    text-align: center;
  }

  .version-info {
    text-align: center;
  }
}

@media (max-width: 480px) {
  .login-form-wrapper {
    padding: 16px;
    margin: 0;
    align-items: center;
    justify-content: center;
  }
  
  .login-form {
    padding: 24px 20px;
    margin: 0;
    width: 100%;
    max-width: none;
    border-radius: 16px;
  }

  .form-header {
    margin-bottom: 24px;
  }
  
  .logo {
    flex-direction: column;
    gap: 10px;
  }
  
  .logo h1 {
    font-size: 18px;
    text-align: center;
  }

  .logo-icon {
    width: 44px;
    height: 44px;
  }
  
  .logo-icon :deep(.el-icon) {
    font-size: 24px !important;
  }
  
  .welcome-text {
    font-size: 13px;
    text-align: center;
  }

  .form-options {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .login-btn {
    height: 44px;
    font-size: 15px;
  }
  
  .footer-text {
    font-size: 13px;
  }
  
  .version-info span {
    font-size: 11px;
  }
  
  /* 背景简化 */
  .shape {
    display: none;
  }
  
  .bg-image {
    filter: brightness(0.9) saturate(1.1);
  }
  
  /* 忘记密码弹窗 */
  :deep(.el-dialog) {
    width: 90% !important;
    max-width: 340px;
  }
}
</style>
