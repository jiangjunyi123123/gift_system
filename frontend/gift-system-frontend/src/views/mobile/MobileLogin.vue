<template>
  <div class="mobile-login">
    <!-- 顶部装饰 -->
    <div class="login-header">
      <div class="header-bg"></div>
      <div class="logo-container">
        <div class="logo">
          <van-icon name="gift-o" size="48" color="#fff" />
        </div>
        <h1 class="app-name">礼品销售系统</h1>
        <p class="app-slogan">专业礼品管理，高效销售服务</p>
      </div>
    </div>

    <!-- 登录表单 -->
    <div class="login-form-container">
      <van-form @submit="handleLogin" class="login-form">
        <van-cell-group inset>
          <van-field
            v-model="loginForm.username"
            name="username"
            label=""
            placeholder="请输入用户名"
            left-icon="user-o"
            :rules="[{ required: true, message: '请输入用户名' }]"
            clearable
            autocomplete="username"
          />
          <van-field
            v-model="loginForm.password"
            :type="showPassword ? 'text' : 'password'"
            name="password"
            label=""
            placeholder="请输入密码"
            left-icon="lock"
            :right-icon="showPassword ? 'eye-o' : 'closed-eye'"
            @click-right-icon="showPassword = !showPassword"
            :rules="[{ required: true, message: '请输入密码' }]"
            autocomplete="current-password"
          />
        </van-cell-group>

        <!-- 记住我 -->
        <div class="form-options">
          <van-checkbox v-model="loginForm.remember" shape="square" icon-size="16px">
            记住我
          </van-checkbox>
          <span class="forgot-password" @click="handleForgotPassword">忘记密码?</span>
        </div>

        <!-- 登录按钮 -->
        <div class="form-actions">
          <van-button 
            round 
            block 
            type="primary" 
            native-type="submit"
            :loading="isLoading"
            loading-text="登录中..."
            class="login-btn"
          >
            登录
          </van-button>
        </div>
      </van-form>

      <!-- 其他登录方式 -->
      <div class="other-login">
        <div class="divider">
          <span>其他方式</span>
        </div>
        <div class="social-login">
          <div class="social-btn" @click="showToast('微信登录开发中')">
            <van-icon name="wechat" size="24" color="#07c160" />
          </div>
          <div class="social-btn" @click="showToast('钉钉登录开发中')">
            <van-icon name="chat-o" size="24" color="#0089ff" />
          </div>
        </div>
      </div>

      <!-- 注册入口 -->
      <div class="register-link">
        还没有账户？
        <span class="link" @click="goToRegister">立即注册</span>
      </div>
    </div>

    <!-- 版本信息 -->
    <div class="footer">
      <p>v1.0.0 © 2025 礼品销售管理系统</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showFailToast } from 'vant'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const isLoading = ref(false)
const showPassword = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
  remember: true
})

// 登录处理
const handleLogin = async () => {
  isLoading.value = true
  
  try {
    await authStore.login({
      username: loginForm.username,
      password: loginForm.password
    })
    
    showSuccessToast('登录成功')
    
    // 延迟跳转，让用户看到成功提示
    setTimeout(() => {
      router.push('/m/home')
    }, 500)
    
  } catch (error) {
    console.error('登录失败:', error)
    showFailToast(error.message || '登录失败，请检查用户名和密码')
  } finally {
    isLoading.value = false
  }
}

// 忘记密码
const handleForgotPassword = () => {
  showToast('请联系管理员重置密码')
}

// 跳转注册
const goToRegister = () => {
  showToast('请联系管理员开通账户')
}
</script>

<style scoped>
.mobile-login {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  flex-direction: column;
}

/* 顶部装饰 */
.login-header {
  position: relative;
  padding: 60px 20px 40px;
  text-align: center;
}

.header-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 320'%3E%3Cpath fill='%23ffffff' fill-opacity='0.1' d='M0,96L48,112C96,128,192,160,288,160C384,160,480,128,576,112C672,96,768,96,864,112C960,128,1056,160,1152,160C1248,160,1344,128,1392,112L1440,96L1440,320L1392,320C1344,320,1248,320,1152,320C1056,320,960,320,864,320C768,320,672,320,576,320C480,320,384,320,288,320C192,320,96,320,48,320L0,320Z'%3E%3C/path%3E%3C/svg%3E") no-repeat bottom;
  background-size: cover;
}

.logo-container {
  position: relative;
  z-index: 1;
}

.logo {
  width: 80px;
  height: 80px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  backdrop-filter: blur(10px);
}

.app-name {
  color: #fff;
  font-size: 24px;
  font-weight: 600;
  margin: 0 0 8px;
  letter-spacing: 2px;
}

.app-slogan {
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  margin: 0;
}

/* 表单容器 */
.login-form-container {
  flex: 1;
  background: #fff;
  border-radius: 24px 24px 0 0;
  padding: 32px 20px;
  margin-top: -20px;
}

.login-form {
  margin-bottom: 24px;
}

/* 表单选项 */
.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 16px 0;
}

.forgot-password {
  color: #667eea;
  font-size: 14px;
}

/* 登录按钮 */
.form-actions {
  padding: 24px 16px;
}

.login-btn {
  height: 48px;
  font-size: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

/* 其他登录方式 */
.other-login {
  padding: 0 16px;
}

.divider {
  display: flex;
  align-items: center;
  margin: 24px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: #ebedf0;
}

.divider span {
  padding: 0 16px;
  color: #969799;
  font-size: 14px;
}

.social-login {
  display: flex;
  justify-content: center;
  gap: 32px;
}

.social-btn {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #f7f8fa;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.social-btn:active {
  transform: scale(0.95);
  background: #ebedf0;
}

/* 注册链接 */
.register-link {
  text-align: center;
  margin-top: 24px;
  color: #969799;
  font-size: 14px;
}

.register-link .link {
  color: #667eea;
  font-weight: 500;
}

/* 底部 */
.footer {
  padding: 16px;
  text-align: center;
}

.footer p {
  color: rgba(255, 255, 255, 0.6);
  font-size: 12px;
  margin: 0;
}

/* Vant 样式覆盖 */
:deep(.van-cell-group--inset) {
  margin: 0;
  border-radius: 12px;
  overflow: hidden;
}

:deep(.van-field) {
  padding: 14px 16px;
}

:deep(.van-field__left-icon) {
  margin-right: 12px;
  color: #667eea;
}

:deep(.van-checkbox__label) {
  color: #646566;
  font-size: 14px;
}

/* iOS 安全区域适配 */
@supports (padding-bottom: env(safe-area-inset-bottom)) {
  .footer {
    padding-bottom: calc(16px + env(safe-area-inset-bottom));
  }
}
</style>




