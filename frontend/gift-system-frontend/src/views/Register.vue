<template>
  <div class="register-container">
    <!-- 背景装饰 -->
    <div class="register-bg">
      <div class="bg-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
      </div>
    </div>

    <!-- 注册表单 -->
    <div class="register-form-wrapper">
      <div class="register-form">
        <!-- 头部 -->
        <div class="form-header">
          <div class="logo">
            <div class="logo-icon">🎁</div>
            <h1>注册账户</h1>
          </div>
          <p class="welcome-text">创建您的礼品管理系统账户</p>
        </div>

        <!-- 表单内容 -->
        <el-form
          :model="registerForm"
          :rules="registerRules"
          ref="registerFormRef"
          size="large"
          class="custom-form"
        >
          <!-- 第一行：用户名和邮箱 -->
          <div class="form-row">
            <el-form-item prop="username" class="form-item-half">
              <el-input
                v-model="registerForm.username"
                placeholder="请输入用户名"
                :prefix-icon="User"
                clearable
                @blur="checkUsernameAvailability"
              />
              <div v-if="usernameChecking" class="checking-text">检查中...</div>
              <div v-else-if="usernameAvailable !== null"
                   :class="['availability-text', usernameAvailable ? 'available' : 'unavailable']">
                {{ usernameAvailable ? '✓ 用户名可用' : '✗ 用户名已存在' }}
              </div>
            </el-form-item>

            <el-form-item prop="email" class="form-item-half">
              <el-input
                v-model="registerForm.email"
                placeholder="请输入邮箱"
                :prefix-icon="Message"
                clearable
              />
            </el-form-item>
          </div>

          <!-- 第二行：密码和确认密码 -->
          <div class="form-row">
            <el-form-item prop="password" class="form-item-half">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="请输入密码"
                :prefix-icon="Lock"
                clearable
                show-password
              />
              <div class="password-strength">
                <div class="strength-bar" :class="passwordStrength"></div>
                <span class="strength-text">{{ strengthText }}</span>
              </div>
            </el-form-item>

            <el-form-item prop="passwordConfirm" class="form-item-half">
              <el-input
                v-model="registerForm.passwordConfirm"
                type="password"
                placeholder="请确认密码"
                :prefix-icon="Lock"
                clearable
                show-password
              />
            </el-form-item>
          </div>

          <!-- 第三行：姓名 -->
          <div class="form-row">
            <el-form-item prop="firstName" class="form-item-half">
              <el-input
                v-model="registerForm.firstName"
                placeholder="请输入姓氏"
                :prefix-icon="User"
                clearable
              />
            </el-form-item>

            <el-form-item prop="lastName" class="form-item-half">
              <el-input
                v-model="registerForm.lastName"
                placeholder="请输入名字"
                :prefix-icon="User"
                clearable
              />
            </el-form-item>
          </div>

          <!-- 手机号和角色 -->
          <el-form-item prop="phone">
            <el-input
              v-model="registerForm.phone"
              placeholder="请输入手机号"
              :prefix-icon="Phone"
              clearable
            />
          </el-form-item>

          <el-form-item prop="role" v-if="showRoleSelection">
            <el-select
              v-model="registerForm.role"
              placeholder="请选择角色"
              style="width: 100%"
            >
              <el-option label="员工" value="staff" />
              <el-option label="查看员" value="viewer" />
            </el-select>
          </el-form-item>

          <!-- 协议同意 -->
          <div class="agreement-section">
            <el-checkbox v-model="agreementAccepted">
              我已阅读并同意
              <el-link type="primary" :underline="false" @click="showAgreement = true">
                《用户协议》
              </el-link>
              和
              <el-link type="primary" :underline="false" @click="showPrivacy = true">
                《隐私政策》
              </el-link>
            </el-checkbox>
          </div>

          <!-- 注册按钮 -->
          <el-form-item>
            <el-button
              type="primary"
              @click="handleRegister"
              :loading="loading"
              :disabled="!agreementAccepted"
              class="register-btn"
            >
              <template #loading>
                <span class="loading-text">注册中...</span>
              </template>
              <template #default>
                <span class="btn-text">注册账户</span>
              </template>
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 底部链接 -->
        <div class="form-footer">
          <span class="footer-text">已有账户?</span>
          <el-link
            type="primary"
            :underline="false"
            @click="$router.push('/login')"
            class="login-link"
          >
            立即登录
          </el-link>
        </div>

        <!-- 版本信息 -->
        <div class="version-info">
          <span>v1.0.0 © 2024 礼品管理系统</span>
        </div>
      </div>
    </div>

    <!-- 用户协议对话框 -->
    <el-dialog
      v-model="showAgreement"
      title="用户协议"
      width="600px"
      center
    >
      <div class="agreement-content">
        <h3>礼品管理系统用户协议</h3>
        <p>欢迎使用礼品管理系统！请仔细阅读以下协议内容...</p>
        <!-- 协议具体内容 -->
        <p>1. 用户应遵守相关法律法规</p>
        <p>2. 不得利用系统进行非法活动</p>
        <p>3. 保护账户安全是用户的责任</p>
      </div>
      <template #footer>
        <el-button type="primary" @click="showAgreement = false">我已阅读</el-button>
      </template>
    </el-dialog>

    <!-- 隐私政策对话框 -->
    <el-dialog
      v-model="showPrivacy"
      title="隐私政策"
      width="600px"
      center
    >
      <div class="privacy-content">
        <h3>隐私政策</h3>
        <p>我们重视您的隐私，承诺保护您的个人信息...</p>
        <!-- 隐私政策具体内容 -->
        <p>1. 我们如何收集和使用您的信息</p>
        <p>2. 我们如何保护您的信息</p>
        <p>3. 您的权利</p>
      </div>
      <template #footer>
        <el-button type="primary" @click="showPrivacy = false">我已阅读</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElNotification } from 'element-plus'
import { User, Lock, Message, Phone } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const registerFormRef = ref()
const loading = ref(false)
const agreementAccepted = ref(false)
const showAgreement = ref(false)
const showPrivacy = ref(false)
const usernameChecking = ref(false)
const usernameAvailable = ref(null)

// 角色选择显示控制（管理员注册时显示）
const showRoleSelection = computed(() => {
  return userStore.isLoggedIn && userStore.isAdmin
})

const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  passwordConfirm: '',
  firstName: '',
  lastName: '',
  phone: '',
  role: 'staff',
  department: '',
  position: ''
})

// 密码强度计算
const passwordStrength = computed(() => {
  const password = registerForm.password
  if (!password) return 'weak'

  let strength = 0
  if (password.length >= 6) strength++
  if (password.length >= 8) strength++
  if (/[A-Z]/.test(password)) strength++
  if (/[0-9]/.test(password)) strength++
  if (/[^A-Za-z0-9]/.test(password)) strength++

  if (strength <= 2) return 'weak'
  if (strength <= 4) return 'medium'
  return 'strong'
})

const strengthText = computed(() => {
  const strength = passwordStrength.value
  const texts = {
    weak: '弱',
    medium: '中',
    strong: '强'
  }
  return `密码强度: ${texts[strength]}`
})

// 用户名可用性检查
const checkUsernameAvailability = async () => {
  if (!registerForm.username || registerForm.username.length < 3) {
    usernameAvailable.value = null
    return
  }

  usernameChecking.value = true
  // 模拟用户名检查（实际应该调用API）
  setTimeout(() => {
    usernameChecking.value = false
    // 这里应该是API调用结果，暂时用随机结果模拟
    usernameAvailable.value = Math.random() > 0.5
  }, 800)
}

// 表单验证规则
const validatePasswordConfirm = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validatePhone = (rule, value, callback) => {
  const phoneRegex = /^1[3-9]\d{9}$/
  if (!value) {
    callback(new Error('请输入手机号'))
  } else if (!phoneRegex.test(value)) {
    callback(new Error('请输入正确的手机号格式'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少 6 个字符', trigger: 'blur' }
  ],
  passwordConfirm: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validatePasswordConfirm, trigger: 'blur' }
  ],
  firstName: [
    { required: true, message: '请输入姓氏', trigger: 'blur' }
  ],
  lastName: [
    { required: true, message: '请输入名字', trigger: 'blur' }
  ],
  phone: [
    { validator: validatePhone, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  if (!registerFormRef.value) return

  try {
    // 表单验证
    await registerFormRef.value.validate()

    if (!agreementAccepted.value) {
      ElMessage.warning('请同意用户协议和隐私政策')
      return
    }

    // 设置加载状态
    loading.value = true

    // 准备注册数据
    const registerData = {
      username: registerForm.username,
      email: registerForm.email,
      password: registerForm.password,
      password_confirm: registerForm.passwordConfirm,
      first_name: registerForm.firstName,
      last_name: registerForm.lastName,
      phone: registerForm.phone,
      role: registerForm.role
    }

    // 调用注册接口
    await userStore.register(registerData)

    // 注册成功提示
    ElNotification({
      title: '注册成功',
      message: '账户创建成功，正在跳转到登录页面...',
      type: 'success',
      duration: 2000
    })

    // 跳转到登录页面
    setTimeout(() => {
      router.push('/login')
    }, 1500)

  } catch (error) {
    // 错误处理
    if (error.response) {
      const errorMsg = error.response.data?.message || error.response.data?.detail || '注册失败'
      if (error.response.data?.errors) {
        // 处理字段级错误
        const fieldErrors = Object.values(error.response.data.errors).flat()
        ElMessage.error(fieldErrors[0] || '注册失败')
      } else {
        ElMessage.error(errorMsg)
      }
    } else if (error.fields) {
      // 表单验证错误
      ElMessage.warning('请完善表单信息')
    } else {
      // 其他错误
      ElMessage.error('注册失败，请检查网络连接')
    }
    console.error('注册错误:', error)
  } finally {
    loading.value = false
  }
}

// 监听用户名变化，重置可用性状态
watch(() => registerForm.username, () => {
  usernameAvailable.value = null
})
</script>

<style scoped>
.register-container {
  height: 100vh;
  display: flex;
  position: relative;
  overflow: hidden;
}

/* 背景样式 */
.register-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  z-index: 0;
}

.bg-shapes {
  position: relative;
  width: 100%;
  height: 100%;
}

.shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

.shape-1 {
  width: 300px;
  height: 300px;
  top: -150px;
  right: -100px;
}

.shape-2 {
  width: 200px;
  height: 200px;
  bottom: 100px;
  left: -50px;
}

.shape-3 {
  width: 150px;
  height: 150px;
  bottom: 200px;
  right: 200px;
}

/* 表单容器 */
.register-form-wrapper {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  padding: 20px;
}

.register-form {
  width: 100%;
  max-width: 520px;
  padding: 40px 35px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  max-height: 95vh;
  overflow-y: auto;
}

/* 头部样式 */
.form-header {
  text-align: center;
  margin-bottom: 30px;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 12px;
}

.logo-icon {
  font-size: 32px;
}

.logo h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.welcome-text {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

/* 表单样式 */
.custom-form {
  margin-bottom: 20px;
}

.form-row {
  display: flex;
  gap: 15px;
}

.form-item-half {
  flex: 1;
}

:deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.2);
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.3);
}

/* 用户名可用性检查 */
.checking-text {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.availability-text {
  font-size: 12px;
  margin-top: 4px;
}

.availability-text.available {
  color: #67c23a;
}

.availability-text.unavailable {
  color: #f56c6c;
}

/* 密码强度 */
.password-strength {
  margin-top: 8px;
}

.strength-bar {
  height: 4px;
  border-radius: 2px;
  margin-bottom: 4px;
  transition: all 0.3s;
}

.strength-bar.weak {
  width: 33%;
  background: #f56c6c;
}

.strength-bar.medium {
  width: 66%;
  background: #e6a23c;
}

.strength-bar.strong {
  width: 100%;
  background: #67c23a;
}

.strength-text {
  font-size: 12px;
  color: #909399;
}

/* 协议同意 */
.agreement-section {
  margin: 20px 0;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

:deep(.agreement-section .el-checkbox__label) {
  color: #606266;
  font-size: 14px;
}

/* 注册按钮 */
.register-btn {
  width: 100%;
  height: 48px;
  border-radius: 10px;
  font-size: 16px;
  font-weight: 500;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  transition: all 0.3s ease;
}

.register-btn:hover:not(.is-disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.register-btn.is-disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-text {
  letter-spacing: 1px;
}

.loading-text {
  letter-spacing: 1px;
}

/* 底部链接 */
.form-footer {
  text-align: center;
  padding-top: 20px;
  border-top: 1px solid #f1f2f6;
}

.footer-text {
  color: #7f8c8d;
  font-size: 14px;
  margin-right: 8px;
}

.login-link {
  font-weight: 500;
}

/* 版本信息 */
.version-info {
  text-align: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #f1f2f6;
}

.version-info span {
  color: #bdc3c7;
  font-size: 12px;
}

/* 协议内容 */
.agreement-content,
.privacy-content {
  max-height: 400px;
  overflow-y: auto;
  line-height: 1.6;
}

.agreement-content h3,
.privacy-content h3 {
  color: #303133;
  margin-bottom: 15px;
}

.agreement-content p,
.privacy-content p {
  margin-bottom: 10px;
  color: #606266;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .form-row {
    flex-direction: column;
    gap: 0;
  }

  .register-form {
    padding: 30px 25px;
    margin: 10px;
  }

  .logo h1 {
    font-size: 20px;
  }
}

@media (max-width: 480px) {
  .register-form {
    padding: 25px 20px;
  }
}
</style>
