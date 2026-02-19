import { defineStore } from 'pinia'
import { userAPI } from '@/api/user'

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    token: localStorage.getItem('access_token') || '',
    isLoggedIn: !!localStorage.getItem('access_token'),
    userList: [],
    userStats: null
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

    // 分页信息
    pagination: (state) => {
      return state.userList.pagination || {}
    }
  },

  actions: {
    async login(loginData) {
      try {
        const response = await userAPI.login(loginData)
        this.token = response.access
        this.isLoggedIn = true

        localStorage.setItem('access_token', response.access)
        localStorage.setItem('refresh_token', response.refresh)

        await this.getUserInfo()

        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async register(registerData) {
      try {
        const response = await userAPI.register(registerData)
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async getUserInfo() {
      try {
        const userInfo = await userAPI.getCurrentUser()
        this.userInfo = userInfo
        return Promise.resolve(userInfo)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    logout() {
      this.userInfo = null
      this.token = ''
      this.isLoggedIn = false
      this.userList = []
      this.userStats = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    },

    // 用户管理相关actions
    async fetchUserList(params = {}) {
      try {
        const response = await userAPI.getUserList(params)
        this.userList = response.users
        this.userList.pagination = response.pagination
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async fetchUserStats() {
      try {
        const response = await userAPI.getUserStats()
        this.userStats = response
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async createUser(userData) {
      try {
        const response = await userAPI.createUser(userData)
        // 创建成功后重新获取用户列表
        await this.fetchUserList()
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async updateUser(userId, userData) {
      try {
        const response = await userAPI.updateUserDetail(userId, userData)
        // 更新成功后重新获取用户列表
        await this.fetchUserList()
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async quickUpdateUser(userId, userData) {
      try {
        const response = await userAPI.quickUpdateUser(userId, userData)
        // 更新成功后更新本地列表数据
        const userIndex = this.userList.findIndex(user => user.id === userId)
        if (userIndex !== -1) {
          this.userList[userIndex] = { ...this.userList[userIndex], ...userData }
        }
        return Promise.resolve(response)
      } catch (error) {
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
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    async deleteUser(userId) {
      try {
        const response = await userAPI.deleteUser(userId)
        // 删除成功后从本地列表移除
        this.userList = this.userList.filter(user => user.id !== userId)
        return Promise.resolve(response)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    clearUserList() {
      this.userList = []
      this.userStats = null
    }
  }
})
