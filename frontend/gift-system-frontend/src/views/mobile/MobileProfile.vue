<template>
  <div class="mobile-profile">
    <!-- 用户信息卡片 -->
    <div class="user-card">
      <div class="user-avatar">
        <van-image
          round
          width="72"
          height="72"
          :src="userInfo.avatar"
          fit="cover"
        >
          <template v-slot:error>
            <div class="avatar-placeholder">
              <van-icon name="user-o" size="32" color="#fff" />
            </div>
          </template>
        </van-image>
      </div>
      <div class="user-info">
        <h3 class="user-name">{{ userInfo.username || '用户' }}</h3>
        <p class="user-role">{{ getRoleName(userInfo.role) }}</p>
      </div>
      <van-icon name="setting-o" size="24" color="#fff" @click="goToSettings" />
    </div>

    <!-- 统计数据 -->
    <div class="stats-row">
      <div class="stat-item">
        <span class="stat-value">{{ stats.todayOrders || 0 }}</span>
        <span class="stat-label">今日订单</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ stats.monthOrders || 0 }}</span>
        <span class="stat-label">本月订单</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">¥{{ formatMoney(stats.monthSales || 0) }}</span>
        <span class="stat-label">本月销售</span>
      </div>
    </div>

    <!-- 功能菜单 -->
    <van-cell-group inset class="menu-group">
      <van-cell title="个人资料" icon="user-o" is-link @click="goToEditProfile" />
      <van-cell title="修改密码" icon="lock" is-link @click="showChangePassword = true" />
      <van-cell title="消息通知" icon="bell" is-link>
        <template #value>
          <van-badge :content="3" max="99" />
        </template>
      </van-cell>
    </van-cell-group>

    <van-cell-group inset class="menu-group">
      <van-cell title="帮助中心" icon="question-o" is-link />
      <van-cell title="关于我们" icon="info-o" is-link @click="showAbout = true" />
      <van-cell title="检查更新" icon="upgrade" is-link @click="checkUpdate">
        <template #value>
          <span class="version">v1.0.0</span>
        </template>
      </van-cell>
    </van-cell-group>

    <!-- 退出登录 -->
    <div class="logout-section">
      <van-button 
        block 
        plain 
        type="danger" 
        @click="handleLogout"
        class="logout-btn"
      >
        退出登录
      </van-button>
    </div>

    <!-- 修改密码弹窗 -->
    <van-dialog
      v-model:show="showChangePassword"
      title="修改密码"
      show-cancel-button
      @confirm="handleChangePassword"
    >
      <van-form class="password-form">
        <van-field
          v-model="passwordForm.oldPassword"
          type="password"
          label="原密码"
          placeholder="请输入原密码"
        />
        <van-field
          v-model="passwordForm.newPassword"
          type="password"
          label="新密码"
          placeholder="请输入新密码"
        />
        <van-field
          v-model="passwordForm.confirmPassword"
          type="password"
          label="确认密码"
          placeholder="请再次输入新密码"
        />
      </van-form>
    </van-dialog>

    <!-- 关于弹窗 -->
    <van-dialog v-model:show="showAbout" title="关于我们" confirm-button-text="知道了">
      <div class="about-content">
        <div class="about-logo">
          <van-icon name="gift-o" size="48" color="#667eea" />
        </div>
        <h3>礼品销售系统</h3>
        <p>版本：v1.0.0</p>
        <p>专业的礼品销售管理解决方案</p>
        <p class="copyright">© 2025 All Rights Reserved</p>
      </div>
    </van-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showConfirmDialog, showToast, showSuccessToast } from 'vant'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// 用户信息
const userInfo = computed(() => authStore.userInfo || {})

// 统计数据
const stats = ref({
  todayOrders: 0,
  monthOrders: 0,
  monthSales: 0
})

// 弹窗控制
const showChangePassword = ref(false)
const showAbout = ref(false)

// 密码表单
const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 获取角色名称
const getRoleName = (role) => {
  const map = {
    owner: '管理员',
    manager: '经理',
    staff: '员工',
    viewer: '访客'
  }
  return map[role] || '用户'
}

// 格式化金额
const formatMoney = (value) => {
  if (value >= 10000) {
    return (value / 10000).toFixed(1) + 'w'
  }
  return value.toFixed(0)
}

// 跳转设置
const goToSettings = () => {
  showToast('功能开发中')
}

// 编辑个人资料
const goToEditProfile = () => {
  showToast('功能开发中')
}

// 修改密码
const handleChangePassword = () => {
  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    showToast('两次密码不一致')
    return
  }
  showSuccessToast('密码修改成功')
  passwordForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
}

// 检查更新
const checkUpdate = () => {
  showToast('已是最新版本')
}

// 退出登录
const handleLogout = async () => {
  try {
    await showConfirmDialog({
      title: '退出登录',
      message: '确定要退出登录吗？'
    })
    
    authStore.logout()
    router.push('/m/login')
  } catch {
    // 取消
  }
}

onMounted(() => {
  // 加载统计数据
})
</script>

<style scoped>
.mobile-profile {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 80px;
}

/* 用户卡片 */
.user-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px 30px;
  display: flex;
  align-items: center;
  margin-top: -46px;
  padding-top: 86px;
}

.user-avatar {
  margin-right: 16px;
}

.avatar-placeholder {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-info {
  flex: 1;
}

.user-name {
  color: #fff;
  font-size: 20px;
  margin: 0 0 4px;
}

.user-role {
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  margin: 0;
}

/* 统计数据 */
.stats-row {
  display: flex;
  background: #fff;
  margin: -20px 16px 16px;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.stat-item {
  flex: 1;
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 20px;
  font-weight: 600;
  color: #323233;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: #969799;
  margin-top: 4px;
}

/* 菜单组 */
.menu-group {
  margin: 16px;
  border-radius: 12px;
  overflow: hidden;
}

.version {
  color: #969799;
  font-size: 14px;
}

/* 退出登录 */
.logout-section {
  padding: 20px 16px;
}

.logout-btn {
  border-radius: 8px;
}

/* 密码表单 */
.password-form {
  padding: 16px;
}

/* 关于内容 */
.about-content {
  padding: 20px;
  text-align: center;
}

.about-logo {
  margin-bottom: 16px;
}

.about-content h3 {
  margin: 0 0 8px;
  color: #323233;
}

.about-content p {
  margin: 4px 0;
  color: #969799;
  font-size: 14px;
}

.copyright {
  margin-top: 16px !important;
  color: #c8c9cc !important;
  font-size: 12px !important;
}
</style>




