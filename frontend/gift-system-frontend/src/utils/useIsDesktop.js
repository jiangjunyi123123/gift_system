import { useEffect, useState } from 'react'

const DESKTOP_MIN_WIDTH = 1024
const MOBILE_UA = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i

export default function useIsDesktop() {
  const [isDesktop, setIsDesktop] = useState(() => {
    if (typeof window === 'undefined') return false
    const ua = navigator?.userAgent || ''
    // 移除对 Tauri 的特殊处理，统一根据窗口宽度判断
    if (MOBILE_UA.test(ua)) return false
    return window.innerWidth >= DESKTOP_MIN_WIDTH
  })

  useEffect(() => {
    const handleResize = () => {
      const ua = navigator?.userAgent || ''
      if (MOBILE_UA.test(ua)) {
        setIsDesktop(false)
        return
      }
      // 统一使用窗口宽度判断，不再特殊处理 Tauri
      setIsDesktop(window.innerWidth >= DESKTOP_MIN_WIDTH)
    }
    handleResize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  return isDesktop
}

