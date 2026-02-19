/**
 * 图片加载诊断工具
 * 在浏览器控制台运行：window.diagnoseImages()
 */

import { resolveImageUrl } from './imageUrl.js'

export const diagnoseImages = async () => {
  console.group('🔍 图片加载诊断')
  
  // 1. 检查 API 配置
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
  console.log('1️⃣ API Base URL:', API_BASE_URL)
  
  // 2. 测试 API 连接
  try {
    const response = await fetch(`${API_BASE_URL}/api/products/?page=1&page_size=5`)
    const data = await response.json()
    console.log('2️⃣ API 响应状态:', response.status, response.ok ? '✅' : '❌')
    console.log('2️⃣ 返回数据结构:', data)
    
    // 3. 检查图片字段
    const results = data.results || data.data || data
    if (Array.isArray(results) && results.length > 0) {
      const firstProduct = results[0]
      console.log('3️⃣ 第一个商品数据:', firstProduct)
      console.log('   - image 字段:', firstProduct.image)
      console.log('   - image_url 字段:', firstProduct.image_url)
      
      // 4. 测试图片 URL 解析
      const testUrls = [
        firstProduct.image,
        firstProduct.image_url,
        'products/test.jpg',
        '/media/products/test.jpg',
        'http://localhost:8000/media/products/test.jpg'
      ]
      
      console.log('4️⃣ URL 解析测试:')
      testUrls.forEach(url => {
        if (url) {
          const resolved = resolveImageUrl(url)
          console.log(`   输入: ${url}`)
          console.log(`   输出: ${resolved}`)
        }
      })
      
      // 5. 测试图片可访问性
      if (firstProduct.image_url || firstProduct.image) {
        const imageUrl = resolveImageUrl(firstProduct.image_url || firstProduct.image)
        console.log('5️⃣ 测试图片加载:', imageUrl)
        
        try {
          const imgResponse = await fetch(imageUrl)
          console.log('   - 图片响应状态:', imgResponse.status, imgResponse.ok ? '✅' : '❌')
          console.log('   - Content-Type:', imgResponse.headers.get('content-type'))
          
          if (!imgResponse.ok) {
            console.error('   ❌ 图片加载失败，可能原因：')
            console.error('      1. 图片文件不存在')
            console.error('      2. 后端静态文件服务未配置')
            console.error('      3. CORS 跨域问题')
          }
        } catch (error) {
          console.error('   ❌ 图片请求失败:', error.message)
          console.error('      可能是网络问题或 CORS 阻止')
        }
      } else {
        console.warn('   ⚠️ 第一个商品没有图片')
      }
    } else {
      console.warn('⚠️ API 返回数据为空或格式不对')
    }
  } catch (error) {
    console.error('❌ API 请求失败:', error.message)
  }
  
  console.groupEnd()
  
  // 返回修复建议
  return {
    message: '诊断完成，请查看上方日志',
    quickFix: [
      '1. 检查后端是否运行（python manage.py runserver）',
      '2. 检查 VITE_API_BASE_URL 是否正确',
      '3. 检查后端 settings.py 的 MEDIA_URL 和 MEDIA_ROOT',
      '4. 确认后端 urls.py 配置了 static(settings.MEDIA_URL, ...)',
      '5. 确认商品有上传图片'
    ]
  }
}

// 挂载到 window 方便调试
if (typeof window !== 'undefined') {
  window.diagnoseImages = diagnoseImages
}
