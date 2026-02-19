<template>
  <div class="settings-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1>系统设置</h1>
      <p>管理系统配置和偏好设置</p>
    </div>

    <div class="settings-content">
      <el-row :gutter="20">
        <!-- 左侧菜单 -->
        <el-col :span="6">
          <el-card class="menu-card">
            <el-menu
              :default-active="activeMenu"
              class="settings-menu"
              @select="handleMenuSelect"
            >
              <el-menu-item index="general">
                <el-icon><Setting /></el-icon>
                <span>通用设置</span>
              </el-menu-item>
              <el-menu-item index="notification">
                <el-icon><Bell /></el-icon>
                <span>通知设置</span>
              </el-menu-item>
              <el-menu-item index="security">
                <el-icon><Lock /></el-icon>
                <span>安全设置</span>
              </el-menu-item>
              <el-menu-item index="backup">
                <el-icon><DataBoard /></el-icon>
                <span>数据备份</span>
              </el-menu-item>
              <el-menu-item index="about">
                <el-icon><InfoFilled /></el-icon>
                <span>关于系统</span>
              </el-menu-item>
            </el-menu>
          </el-card>
        </el-col>

        <!-- 右侧内容 -->
        <el-col :span="18">
          <!-- 通用设置 -->
          <el-card v-if="activeMenu === 'general'" class="content-card">
            <template #header>
              <div class="card-header">
                <span>通用设置</span>
              </div>
            </template>

            <div class="settings-form">
              <el-form label-width="120px">
                <el-form-item label="系统名称">
                  <el-input v-model="settings.systemName" placeholder="请输入系统名称" />
                </el-form-item>

                <el-form-item label="系统语言">
                  <el-select v-model="settings.language" placeholder="请选择语言">
                    <el-option label="简体中文" value="zh-CN" />
                    <el-option label="English" value="en-US" />
                  </el-select>
                </el-form-item>

                <el-form-item label="时区设置">
                  <el-select v-model="settings.timezone" placeholder="请选择时区">
                    <el-option label="北京时间 (UTC+8)" value="Asia/Shanghai" />
                    <el-option label="格林威治时间" value="UTC" />
                  </el-select>
                </el-form-item>

                <el-form-item label="日期格式">
                  <el-radio-group v-model="settings.dateFormat">
                    <el-radio label="YYYY-MM-DD">2025-11-21</el-radio>
                    <el-radio label="YYYY/MM/DD">2025/11/21</el-radio>
                    <el-radio label="DD/MM/YYYY">21/11/2025</el-radio>
                  </el-radio-group>
                </el-form-item>

                <el-form-item label="每页显示数量">
                  <el-input-number
                    v-model="settings.pageSize"
                    :min="10"
                    :max="100"
                    :step="10"
                  />
                  <div class="form-tip">设置列表页面默认显示的数据条数</div>
                </el-form-item>

                <el-form-item>
                  <el-button type="primary" @click="handleSaveSettings">保存设置</el-button>
                  <el-button @click="handleResetSettings">恢复默认</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-card>

          <!-- 通知设置 -->
          <el-card v-else-if="activeMenu === 'notification'" class="content-card">
            <template #header>
              <div class="card-header">
                <span>通知设置</span>
              </div>
            </template>

            <div class="notification-settings">
              <div class="notification-item">
                <div class="notification-info">
                  <div class="notification-title">库存预警通知</div>
                  <div class="notification-desc">当商品库存低于安全库存时发送通知</div>
                </div>
                <el-switch v-model="notifications.stockAlert" />
              </div>

              <el-divider />

              <div class="notification-item">
                <div class="notification-info">
                  <div class="notification-title">新订单通知</div>
                  <div class="notification-desc">当有新订单创建时发送通知</div>
                </div>
                <el-switch v-model="notifications.newOrder" />
              </div>

              <el-divider />

              <div class="notification-item">
                <div class="notification-info">
                  <div class="notification-title">系统更新通知</div>
                  <div class="notification-desc">接收系统更新和维护通知</div>
                </div>
                <el-switch v-model="notifications.systemUpdate" />
              </div>

              <el-divider />

              <div class="notification-item">
                <div class="notification-info">
                  <div class="notification-title">邮件通知</div>
                  <div class="notification-desc">通过电子邮件接收重要通知</div>
                </div>
                <el-switch v-model="notifications.emailNotification" />
              </div>

              <div class="save-actions">
                <el-button type="primary" @click="handleSaveNotifications">保存设置</el-button>
              </div>
            </div>
          </el-card>

          <!-- 安全设置 -->
          <el-card v-else-if="activeMenu === 'security'" class="content-card">
            <template #header>
              <div class="card-header">
                <span>安全设置</span>
              </div>
            </template>

            <div class="security-settings">
              <el-alert
                title="安全设置"
                type="info"
                description="配置系统安全相关参数"
                :closable="false"
                show-icon
                style="margin-bottom: 20px;"
              />

              <el-form label-width="180px">
                <el-form-item label="会话超时时间">
                  <el-input-number
                    v-model="securitySettings.sessionTimeout"
                    :min="5"
                    :max="240"
                    :step="5"
                  />
                  <span style="margin-left: 8px;">分钟</span>
                  <div class="form-tip">用户无操作后自动登出的时间</div>
                </el-form-item>

                <el-form-item label="密码强度要求">
                  <el-select v-model="securitySettings.passwordStrength" placeholder="请选择密码强度">
                    <el-option label="低 - 至少6位字符" value="low" />
                    <el-option label="中 - 字母+数字，至少8位" value="medium" />
                    <el-option label="高 - 大小写字母+数字+特殊字符，至少10位" value="high" />
                  </el-select>
                </el-form-item>

                <el-form-item label="密码过期时间">
                  <el-input-number
                    v-model="securitySettings.passwordExpiry"
                    :min="0"
                    :max="365"
                    :step="7"
                  />
                  <span style="margin-left: 8px;">天 (0表示永不过期)</span>
                </el-form-item>

                <el-form-item label="最大登录尝试次数">
                  <el-input-number
                    v-model="securitySettings.maxLoginAttempts"
                    :min="1"
                    :max="10"
                  />
                  <div class="form-tip">超过次数后账户将被锁定</div>
                </el-form-item>

                <el-form-item>
                  <el-button type="primary" @click="handleSaveSecurity">保存设置</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-card>

          <!-- 数据备份 -->
          <el-card v-else-if="activeMenu === 'backup'" class="content-card">
            <template #header>
              <div class="card-header">
                <span>数据备份</span>
              </div>
            </template>

            <div class="backup-settings">
              <el-alert
                title="数据备份功能"
                type="warning"
                description="定期备份数据是保障业务连续性的重要措施"
                :closable="false"
                show-icon
                style="margin-bottom: 20px;"
              />

              <div class="backup-actions">
                <el-button type="primary" @click="handleBackup" :icon="Download">
                  立即备份
                </el-button>
                <el-button @click="handleRestore" :icon="Upload">
                  恢复数据
                </el-button>
                <el-button @click="handleBackupSettings" :icon="Setting">
                  备份设置
                </el-button>
              </div>

              <div class="backup-history" style="margin-top: 20px;">
                <el-table :data="backupHistory" style="width: 100%">
                  <el-table-column prop="name" label="备份名称" />
                  <el-table-column prop="date" label="备份时间" width="180" />
                  <el-table-column prop="size" label="文件大小" width="100" />
                  <el-table-column label="操作" width="120">
                    <template #default>
                      <el-button type="primary" text>下载</el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </div>
            </div>
          </el-card>

          <!-- 关于系统 -->
          <el-card v-else-if="activeMenu === 'about'" class="content-card">
            <template #header>
              <div class="card-header">
                <span>关于系统</span>
              </div>
            </template>

            <div class="about-content">
              <div class="app-info">
                <div class="app-logo">
                  <el-icon size="60" color="#409EFF"><Box /></el-icon>
                </div>
                <div class="app-details">
                  <h2>礼品销售管理系统</h2>
                  <p>版本 v1.0.0</p>
                  <p>构建时间 2025-11-21</p>
                </div>
              </div>

              <el-divider />

              <div class="system-info">
                <h3>系统信息</h3>
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="前端框架">Vue 3 + Element Plus</el-descriptions-item>
                  <el-descriptions-item label="后端框架">Django + Django REST Framework</el-descriptions-item>
                  <el-descriptions-item label="数据库">SQLite / MySQL</el-descriptions-item>
                  <el-descriptions-item label="许可证">MIT License</el-descriptions-item>
                </el-descriptions>
              </div>

              <el-divider />

              <div class="contact-info">
                <h3>技术支持</h3>
                <p>如有问题请联系技术支持团队</p>
                <p>邮箱: support@gift-system.com</p>
                <p>电话: 400-123-4567</p>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 功能开发提示 -->
    <el-alert
      title="系统设置功能完善中"
      type="info"
      description="完整的系统配置和管理功能正在积极开发中"
      :closable="false"
      show-icon
      style="margin-top: 20px;"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Setting,
  Bell,
  Lock,
  DataBoard,
  InfoFilled,
  Download,
  Upload,
  Box
} from '@element-plus/icons-vue'

// 激活的菜单
const activeMenu = ref('general')

// 设置数据
const settings = ref({
  systemName: '礼品销售管理系统',
  language: 'zh-CN',
  timezone: 'Asia/Shanghai',
  dateFormat: 'YYYY-MM-DD',
  pageSize: 20
})

const notifications = ref({
  stockAlert: true,
  newOrder: true,
  systemUpdate: false,
  emailNotification: true
})

const securitySettings = ref({
  sessionTimeout: 30,
  passwordStrength: 'medium',
  passwordExpiry: 90,
  maxLoginAttempts: 5
})

const backupHistory = ref([
  { name: 'backup_20251121.zip', date: '2025-11-21 10:30:00', size: '15.2 MB' },
  { name: 'backup_20251120.zip', date: '2025-11-20 10:30:00', size: '14.8 MB' },
  { name: 'backup_20251119.zip', date: '2025-11-19 10:30:00', size: '14.5 MB' }
])

// 方法
const handleMenuSelect = (index) => {
  activeMenu.value = index
}

const handleSaveSettings = () => {
  ElMessage.success('通用设置已保存')
}

const handleResetSettings = () => {
  ElMessage.info('恢复默认设置')
}

const handleSaveNotifications = () => {
  ElMessage.success('通知设置已保存')
}

const handleSaveSecurity = () => {
  ElMessage.success('安全设置已保存')
}

const handleBackup = () => {
  ElMessage.info('数据备份功能开发中')
}

const handleRestore = () => {
  ElMessage.info('数据恢复功能开发中')
}

const handleBackupSettings = () => {
  ElMessage.info('备份设置功能开发中')
}

// 生命周期
onMounted(() => {
  // 加载设置数据
  // loadSettings()
})
</script>

<style scoped>
.settings-page {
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

.settings-content {
  margin-top: 20px;
}

.menu-card,
.content-card {
  border-radius: 8px;
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.settings-menu {
  border: none;
}

.settings-menu .el-menu-item {
  height: 50px;
  line-height: 50px;
  margin: 4px 0;
  border-radius: 6px;
}

.settings-menu .el-menu-item.is-active {
  background-color: #ecf5ff;
  color: #409eff;
}

.settings-form {
  padding: 10px 0;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.notification-settings {
  padding: 10px 0;
}

.notification-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
}

.notification-info {
  flex: 1;
}

.notification-title {
  font-weight: 500;
  margin-bottom: 4px;
  color: #303133;
}

.notification-desc {
  font-size: 12px;
  color: #909399;
}

.save-actions {
  margin-top: 20px;
  text-align: right;
}

.security-settings {
  padding: 10px 0;
}

.backup-settings {
  padding: 10px 0;
}

.backup-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.about-content {
  padding: 10px 0;
}

.app-info {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
}

.app-logo {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #409eff, #3375b9);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.app-details h2 {
  margin: 0 0 8px 0;
  color: #303133;
}

.app-details p {
  margin: 4px 0;
  color: #606266;
}

.system-info h3,
.contact-info h3 {
  margin: 0 0 16px 0;
  color: #303133;
}

.contact-info p {
  margin: 8px 0;
  color: #606266;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .settings-content .el-col {
    margin-bottom: 16px;
  }
  
  .notification-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .backup-actions {
    flex-direction: column;
  }
}
</style>