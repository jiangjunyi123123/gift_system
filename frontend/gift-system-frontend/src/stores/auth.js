import { defineStore } from 'pinia'
import { userAPI } from '@/api/user'
import { ElMessage } from 'element-plus'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    userInfo: null,
    token: localStorage.getItem('access_token') || '',
    refreshToken: localStorage.getItem('refresh_token') || '',
    isLoggedIn: !!localStorage.getItem('access_token'),
    userList: [],
    userStats: null,
    isLoading: false
  }),

  getters: {
    // 用户角色相关getters
    isAdmin: (state) => {
      if (!state.userInfo) return false
      return state.userInfo.is_superuser ||
             state.userInfo.role === 'owner' ||
             state.userInfo.role === 'manager'
    },

    isSuperUser: (state) => {
      return state.userInfo?.is_superuser || false
    },

    isOwner: (state) => {
      return state.userInfo?.role === 'owner'
    },

    isManager: (state) => {
      return state.userInfo?.role === 'manager'
    },

    userRole: (state) => {
      return state.userInfo?.role || ''
    },

    userName: (state) => {
      if (state.userInfo?.first_name && state.userInfo?.last_name) {
        return `${state.userInfo.first_name} ${state.userInfo.last_name}`
      }
      return state.userInfo?.username || '用户'
    },

    isAuthenticated: (state) => state.isLoggedIn,

    // 分页信息
    pagination: (state) => {
      return state.userList.pagination || {}
    }
  },

  actions: {
    async login(loginData) {
      try {
        this.isLoading = true
        console.log('登录请求数据:', loginData)

        // 尝试使用JWT标准端点
        let response
        try {
          response = await userAPI.login(loginData)
          console.log('JWT登录响应:', response)
        } catch (jwtError) {
          console.log('JWT登录失败，尝试兼容性端点:', jwtError)
          // 如果JWT端点失败，尝试兼容性端点
          response = await userAPI.simpleLogin(loginData)
          console.log('兼容性登录响应:', response)
        }

        if (response.data) {
          // 处理响应数据
          const responseData = response.data

          if (responseData.access) {
            // JWT格式响应
            this.token = responseData.access
            this.refreshToken = responseData.refresh
          } else if (responseData.user && responseData.access) {
            // 自定义格式响应
            this.token = responseData.access
            this.refreshToken = responseData.refresh
          } else {
            throw new Error('登录响应数据格式不正确')
          }

          this.isLoggedIn = true

          // 保存到localStorage
          localStorage.setItem('access_token', this.token)
          if (this.refreshToken) {
            localStorage.setItem('refresh_token', this.refreshToken)
          }

          // 获取用户信息
          await this.getUserInfo()

          ElMessage.success('登录成功')
          return Promise.resolve(responseData)
        } else {
          throw new Error('登录响应数据为空')
        }
      } catch (error) {
        console.error('登录失败:', error)
        const errorMessage = error.response?.data?.detail ||
                            error.response?.data?.message ||
                            error.message ||
                            '登录失败，请检查用户名和密码'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      } finally {
        this.isLoading = false
      }
    },

    async register(registerData) {
      try {
        this.isLoading = true
        const response = await userAPI.register(registerData)
        ElMessage.success('注册成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('注册失败:', error)
        const errorMessage = error.response?.data?.message ||
                            error.response?.data?.username?.[0] ||
                            error.response?.data?.email?.[0] ||
                            '注册失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      } finally {
        this.isLoading = false
      }
    },

    async getUserInfo() {
      try {
        const response = await userAPI.getCurrentUser()
        this.userInfo = response.data
        console.log('用户信息:', this.userInfo)
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('获取用户信息失败:', error)
        // 如果 token 无效，清除认证状态
        if (error.response?.status === 401) {
          this.logout()
          ElMessage.error('登录已过期，请重新登录')
        }
        return Promise.reject(error)
      }
    },

    logout() {
      this.userInfo = null
      this.token = ''
      this.refreshToken = ''
      this.isLoggedIn = false
      this.userList = []
      this.userStats = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      ElMessage.success('已退出登录')
    },

    async initializeAuth() {
      // 应用启动时检查 token 是否有效
      if (this.token) {
        try {
          await this.getUserInfo()
          console.log('认证初始化成功')
        } catch (error) {
          console.error('初始化认证失败:', error)
          this.logout()
        }
      }
    },

    async updateUserProfile(userData) {
      try {
        const response = await userAPI.updateCurrentUser(userData)
        this.userInfo = { ...this.userInfo, ...response.data.user }
        ElMessage.success('个人信息更新成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('更新用户信息失败:', error)
        const errorMessage = error.response?.data?.message || '更新失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    async changePassword(passwordData) {
      try {
        const response = await userAPI.changePassword(passwordData)
        ElMessage.success('密码修改成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('修改密码失败:', error)
        const errorMessage = error.response?.data?.message ||
                            error.response?.data?.old_password?.[0] ||
                            '修改密码失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    // 用户管理相关actions
    async fetchUserList(params = {}) {
      try {
        const response = await userAPI.getUsers(params)
        this.userList = response.data.users || response.data
        this.userList.pagination = response.data.pagination
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('获取用户列表失败:', error)
        return Promise.reject(error)
      }
    },

    async fetchUserStats() {
      try {
        const response = await userAPI.getUserStats()
        this.userStats = response.data
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('获取用户统计失败:', error)
        return Promise.reject(error)
      }
    },

    async createUser(userData) {
      try {
        const response = await userAPI.createUser(userData)
        // 创建成功后重新获取用户列表
        await this.fetchUserList()
        ElMessage.success('用户创建成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('创建用户失败:', error)
        const errorMessage = error.response?.data?.message || '创建用户失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    async updateUser(userId, userData) {
      try {
        const response = await userAPI.updateUser(userId, userData)
        // 更新成功后重新获取用户列表
        await this.fetchUserList()
        ElMessage.success('用户更新成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('更新用户失败:', error)
        const errorMessage = error.response?.data?.message || '更新用户失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    async quickUpdateUser(userId, userData) {
      try {
        const response = await userAPI.partialUpdateUser(userId, userData)
        // 更新成功后更新本地列表数据
        const userIndex = this.userList.findIndex(user => user.id === userId)
        if (userIndex !== -1) {
          this.userList[userIndex] = { ...this.userList[userIndex], ...userData }
        }
        ElMessage.success('用户信息更新成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('快速更新用户失败:', error)
        const errorMessage = error.response?.data?.message || '更新用户失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    async toggleUserActive(userId) {
      try {
        const response = await userAPI.toggleUserActive(userId)
        // 更新本地数据
        const userIndex = this.userList.findIndex(user => user.id === userId)
        if (userIndex !== -1) {
          this.userList[userIndex].is_active = !this.userList[userIndex].is_active
        }
        const action = response.data.is_active ? '激活' : '禁用'
        ElMessage.success(`用户已${action}`)
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('切换用户状态失败:', error)
        const errorMessage = error.response?.data?.message || '操作失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    async deleteUser(userId) {
      try {
        const response = await userAPI.deleteUser(userId)
        // 删除成功后从本地列表移除
        this.userList = this.userList.filter(user => user.id !== userId)
        ElMessage.success('用户删除成功')
        return Promise.resolve(response.data)
      } catch (error) {
        console.error('删除用户失败:', error)
        const errorMessage = error.response?.data?.message || '删除用户失败'
        ElMessage.error(errorMessage)
        return Promise.reject(error)
      }
    },

    clearUserList() {
      this.userList = []
      this.userStats = null
    },

    // 权限检查方法
    hasRole(roles) {
      if (!this.userInfo) return false
      if (Array.isArray(roles)) {
        return roles.includes(this.userInfo.role)
      }
      return this.userInfo.role === roles
    },

    hasPermission(permission) {
      const userRole = this.userInfo?.role

      const permissions = {
        owner: ['*'],
        manager: ['product_manage', 'user_view', 'sales_manage'],
        staff: ['product_view', 'sales_manage'],
        viewer: ['product_view']
      }

      return permissions[userRole]?.includes(permission) ||
             permissions[userRole]?.includes('*') ||
             false
    }
  }
})
