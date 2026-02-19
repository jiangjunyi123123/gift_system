<template>
  <div class="profile-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1>个人资料</h1>
      <p>管理您的账户信息和偏好设置</p>
    </div>

    <div class="profile-content">
      <el-row :gutter="20">
        <!-- 左侧：个人信息 -->
        <el-col :span="16">
          <el-card class="profile-card">
            <template #header>
              <div class="card-header">
                <span>基本信息</span>
                <el-button type="primary" text @click="handleEditProfile">编辑</el-button>
              </div>
            </template>

            <div class="profile-info">
              <div class="avatar-section">
                <div class="avatar-upload">
                  <el-avatar :size="100" :src="userInfo.avatar" class="user-avatar">
                    {{ userInfo.name?.charAt(0) || 'U' }}
                  </el-avatar>
                  <div class="avatar-actions">
                    <el-button size="small" @click="handleUploadAvatar">更换头像</el-button>
                    <div class="avatar-tip">支持 JPG、PNG 格式，大小不超过 2MB</div>
                  </div>
                </div>
              </div>

              <el-divider />

              <div class="info-grid">
                <div class="info-item">
                  <label class="info-label">姓名</label>
                  <div class="info-value">{{ userInfo.name || '未设置' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">用户名</label>
                  <div class="info-value">{{ userInfo.username || '未设置' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">邮箱</label>
                  <div class="info-value">{{ userInfo.email || '未设置' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">手机号码</label>
                  <div class="info-value">{{ userInfo.phone || '未设置' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">部门</label>
                  <div class="info-value">{{ userInfo.department || '未设置' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">角色</label>
                  <div class="info-value">
                    <el-tag :type="getRoleTagType(userInfo.role)">
                      {{ getUserRoleText(userInfo.role) }}
                    </el-tag>
                  </div>
                </div>
                <div class="info-item">
                  <label class="info-label">注册时间</label>
                  <div class="info-value">{{ userInfo.createTime || '未知' }}</div>
                </div>
                <div class="info-item">
                  <label class="info-label">最后登录</label>
                  <div class="info-value">{{ userInfo.lastLogin || '未知' }}</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：安全设置 -->
        <el-col :span="8">
          <el-card class="security-card">
            <template #header>
              <div class="card-header">
                <span>安全设置</span>
              </div>
            </template>

            <div class="security-actions">
              <div class="security-item">
                <div class="security-info">
                  <div class="security-title">登录密码</div>
                  <div class="security-desc">定期更换密码有助于保护账户安全</div>
                </div>
                <el-button type="primary" text @click="handleChangePassword">
                  修改
                </el-button>
              </div>

              <el-divider />

              <div class="security-item">
                <div class="security-info">
                  <div class="security-title">账户状态</div>
                  <div class="security-desc">
                    <el-tag :type="userInfo.status === 'active' ? 'success' : 'danger'">
                      {{ userInfo.status === 'active' ? '正常' : '禁用' }}
                    </el-tag>
                  </div>
                </div>
              </div>

              <el-divider />

              <div class="security-item">
                <div class="security-info">
                  <div class="security-title">登录记录</div>
                  <div class="security-desc">查看最近的登录活动</div>
                </div>
                <el-button type="primary" text @click="handleViewLoginHistory">
                  查看
                </el-button>
              </div>
            </div>
          </el-card>

          <!-- 系统信息 -->
          <el-card class="system-card" style="margin-top: 20px;">
            <template #header>
              <div class="card-header">
                <span>系统信息</span>
              </div>
            </template>

            <div class="system-info">
              <div class="system-item">
                <label>系统版本</label>
                <span>v1.0.0</span>
              </div>
              <div class="system-item">
                <label>最后更新</label>
                <span>2025-11-21</span>
              </div>
              <div class="system-item">
                <label>技术支持</label>
                <span>技术支持团队</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 功能开发提示 -->
    <el-alert
      title="个人资料功能完善中"
      type="info"
      description="完整的个人资料编辑、头像上传和安全设置功能正在开发中"
      :closable="false"
      show-icon
      style="margin-top: 20px;"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

// 用户信息
const userInfo = ref({
  name: '管理员',
  username: 'admin',
  email: 'admin@gift-system.com',
  phone: '13800138000',
  department: '管理部门',
  role: 'admin',
  avatar: '',
  createTime: '2025-01-01',
  lastLogin: '2025-11-21 16:30:45',
  status: 'active'
})

// 方法
const handleEditProfile = () => {
  ElMessage.info('编辑资料功能开发中')
}

const handleUploadAvatar = () => {
  ElMessage.info('头像上传功能开发中')
}

const handleChangePassword = () => {
  ElMessage.info('修改密码功能开发中')
}

const handleViewLoginHistory = () => {
  ElMessage.info('登录记录功能开发中')
}

const getRoleTagType = (role) => {
  const roleMap = {
    admin: 'danger',
    manager: 'warning',
    staff: 'success',
    user: 'info'
  }
  return roleMap[role] || 'info'
}

const getUserRoleText = (role) => {
  const roleTextMap = {
    admin: '管理员',
    manager: '经理',
    staff: '员工',
    user: '用户'
  }
  return roleTextMap[role] || '用户'
}

// 生命周期
onMounted(() => {
  // 这里可以加载真实的用户信息
  // loadUserProfile()
})
</script>

<style scoped>
.profile-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.page-header {
  background: white;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.page-header h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.page-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.profile-content {
  margin-top: 20px;
}

.profile-card,
.security-card,
.system-card {
  border-radius: 8px;
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.profile-info {
  padding: 10px 0;
}

.avatar-section {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

.avatar-upload {
  text-align: center;
}

.user-avatar {
  border: 3px solid #e6e6e6;
  margin-bottom: 12px;
}

.avatar-actions {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.avatar-tip {
  font-size: 12px;
  color: #909399;
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-label {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.info-value {
  font-size: 14px;
  color: #303133;
}

.security-actions {
  padding: 10px 0;
}

.security-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
}

.security-info {
  flex: 1;
}

.security-title {
  font-weight: 500;
  margin-bottom: 4px;
  color: #303133;
}

.security-desc {
  font-size: 12px;
  color: #909399;
}

.system-info {
  padding: 10px 0;
}

.system-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.system-item:last-child {
  border-bottom: none;
}

.system-item label {
  color: #606266;
  font-size: 14px;
}

.system-item span {
  color: #303133;
  font-size: 14px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .security-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .security-item .el-button {
    align-self: flex-end;
  }
}
</style>