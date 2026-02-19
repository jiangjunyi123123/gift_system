import React, { useEffect, useState } from 'react'
import { Button, Card, List, Toast } from 'antd-mobile'
import { useNavigate } from 'react-router-dom'
import { fetchMe } from '../api/auth.js'
import { clearTokens, getCurrentUser, setAuthSession } from '../utils/auth.js'
import useRefreshSignal from '../utils/useRefreshSignal.js'

export default function Profile() {
  const navigate = useNavigate()
  const [user, setUser] = useState(getCurrentUser())
  const refreshKey = useRefreshSignal()

  useEffect(() => {
    const loadUser = async () => {
      try {
        const data = await fetchMe()
        setAuthSession({ user: data })
        setUser(data)
      } catch (error) {
        Toast.show({ content: '用户信息获取失败' })
      }
    }

    loadUser()
  }, [refreshKey])

  const handleLogout = () => {
    clearTokens()
    navigate('/login', { replace: true })
  }

  return (
    <div className="page">
      <Card className="card">
        <div className="page-title">个人中心</div>
        <div className="muted">账号与权限信息</div>
      </Card>

      <Card className="card">
        <List>
          <List.Item extra={user?.username || user?.name || '—'}>账号</List.Item>
          <List.Item extra={user?.email || '—'}>邮箱</List.Item>
          <List.Item extra={user?.role || '—'}>角色</List.Item>
        </List>
      </Card>

      <Card className="card">
        <div className="card-title">系统设置</div>
        <div className="muted">
          后端地址可在 `.env` 或 `VITE_API_BASE_URL` 中配置
        </div>
      </Card>

      <Button color="danger" block onClick={handleLogout}>
        退出登录
      </Button>
    </div>
  )
}

