import React, { useState, useRef, useEffect } from 'react'
import { Button, Card, Form, Input, Toast } from 'antd-mobile'
import * as ReactRouter from 'react-router-dom'
import { login } from '../api/auth'
import { setAuthSession } from '../utils/auth'
import useIsDesktop from '../utils/useIsDesktop'
import logo from '../assets/images/company-logo.png'

// 移动端视频（合并后的循环视频）
import loginVideo from '../assets/login-carousel/login-video-merged.mp4'

// 桌面端图片
import image1 from '../assets/login-carousel/pexels-bertellifotografia-17023137.jpg'
import image2 from '../assets/login-carousel/pexels-andrejcook-131723.jpg'
import image3 from '../assets/login-carousel/pexels-ben-cheung-140183-9651234.jpg'

export default function Login() {
  const navigate = ReactRouter.useNavigate()
  const [loading, setLoading] = useState(false)
  const [currentIndex, setCurrentIndex] = useState(0)
  const [showForm, setShowForm] = useState(false)
  const isDesktop = useIsDesktop()

  const videoRef = useRef(null)
  const imageTimerRef = useRef(null)

  const images = [image1, image2, image3]

  // 点击 Logo 显示/隐藏表单
  const handleLogoClick = () => {
    setShowForm(!showForm)
  }

  // 移动端视频自动播放
  useEffect(() => {
    if (isDesktop) return
    const video = videoRef.current
    if (!video) return
    const tryPlay = () => {
      video.muted = true
      video.play().catch(() => setTimeout(tryPlay, 500))
    }
    video.addEventListener('loadeddata', tryPlay, { once: true })
    video.addEventListener('canplay', tryPlay, { once: true })
    setTimeout(tryPlay, 500)
    return () => {
      video.removeEventListener('loadeddata', tryPlay)
      video.removeEventListener('canplay', tryPlay)
    }
  }, [isDesktop])

  // 桌面端图片轮播
  useEffect(() => {
    if (!isDesktop) return
    imageTimerRef.current = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % images.length)
    }, 8000)
    return () => {
      if (imageTimerRef.current) clearInterval(imageTimerRef.current)
    }
  }, [isDesktop, images.length])

  const handleSubmit = async (values) => {
    try {
      setLoading(true)
      const data = await login(values)
      setAuthSession(data)
      Toast.show({ content: '登录成功' })
      navigate('/', { replace: true })
    } catch (error) {
      // 错误提示已在请求拦截器处理
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page login-page login-pink">
      {/* 桌面端：图片轮播 */}
      {isDesktop && (
        <div className="login-image-container">
          {images.map((image, index) => (
            <img
              key={index}
              src={image}
              alt={`背景 ${index + 1}`}
              className={`login-image ${currentIndex === index ? 'active' : ''}`}
            />
          ))}
          <div className="login-video-overlay" />
        </div>
      )}

      {/* 移动端：循环视频 */}
      {!isDesktop && (
        <div className="login-video-container">
          <video
            ref={videoRef}
            className="login-video active"
            src={loginVideo}
            muted
            autoPlay
            loop
            playsInline
            preload="auto"
            controls={false}
            poster=""
            disablePictureInPicture
            disableRemotePlayback
            controlsList="nodownload nofullscreen noremoteplayback"
            style={{ objectFit: 'cover', objectPosition: 'center' }}
          />
          <div className="login-video-overlay" />
        </div>
      )}

      <div className="login-panel">
        <div className="login-brand-center" onClick={handleLogoClick}>
          <img className="login-logo logo-clickable" src={logo} alt="品牌logo" />
        </div>
        
        {showForm && (
          <Card className="login-card login-card-pink">
            <Form
              layout="horizontal"
              onFinish={handleSubmit}
              requiredMarkStyle="none"
              footer={
                <Button block type="submit" color="primary" loading={loading} className="login-submit">
                  登录
                </Button>
              }
            >
              <Form.Item name="username" label="账号" rules={[{ required: true, message: '请输入账号' }]}>
                <Input placeholder="请输入账号" clearable />
              </Form.Item>
              <Form.Item name="password" label="密码" rules={[{ required: true, message: '请输入密码' }]}>
                <Input type="password" placeholder="请输入密码" clearable />
              </Form.Item>
            </Form>
          </Card>
        )}
      </div>
    </div>
  )
}
