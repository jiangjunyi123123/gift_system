import React from 'react'

// 纯测试页面 - 只显示动画背景
export default function LoginTest() {
  return (
    <div style={{ 
      position: 'fixed', 
      inset: 0, 
      margin: 0, 
      padding: 0,
      overflow: 'hidden'
    }}>
      {/* 基础渐变背景 */}
      <div style={{
        position: 'absolute',
        inset: 0,
        background: 'linear-gradient(135deg, #ffe7f0 0%, #fef3f8 25%, #e8f7f5 50%, #fff0f7 75%, #ffe9f4 100%)',
        backgroundSize: '400% 400%',
        animation: 'gradientFlow 20s ease-in-out infinite'
      }} />

      {/* 粉红色光球 */}
      <div style={{
        position: 'absolute',
        width: '400px',
        height: '400px',
        top: '-10%',
        left: '-5%',
        borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(255, 182, 193, 0.85) 0%, rgba(255, 182, 193, 0) 70%)',
        filter: 'blur(60px)',
        opacity: 0.65,
        animation: 'float1 18s ease-in-out infinite'
      }} />

      {/* 蓝色光球 */}
      <div style={{
        position: 'absolute',
        width: '450px',
        height: '450px',
        bottom: '-12%',
        right: '-8%',
        borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(173, 216, 230, 0.75) 0%, rgba(173, 216, 230, 0) 70%)',
        filter: 'blur(60px)',
        opacity: 0.65,
        animation: 'float2 22s ease-in-out infinite'
      }} />

      {/* 紫色光球 */}
      <div style={{
        position: 'absolute',
        width: '350px',
        height: '350px',
        top: '35%',
        right: '8%',
        borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(221, 160, 221, 0.7) 0%, rgba(221, 160, 221, 0) 70%)',
        filter: 'blur(60px)',
        opacity: 0.65,
        animation: 'float3 16s ease-in-out infinite'
      }} />

      {/* 橙色光球 */}
      <div style={{
        position: 'absolute',
        width: '380px',
        height: '380px',
        bottom: '28%',
        left: '12%',
        borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(255, 218, 185, 0.68) 0%, rgba(255, 218, 185, 0) 70%)',
        filter: 'blur(60px)',
        opacity: 0.65,
        animation: 'float4 20s ease-in-out infinite'
      }} />

      {/* 测试文字 */}
      <div style={{
        position: 'relative',
        zIndex: 10,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        height: '100vh',
        color: '#8c3b4f',
        fontSize: '32px',
        fontWeight: 'bold',
        textShadow: '0 2px 10px rgba(255,255,255,0.8)'
      }}>
        动画背景测试
      </div>

      <style>{`
        @keyframes gradientFlow {
          0%, 100% { background-position: 0% 50%; }
          50% { background-position: 100% 50%; }
        }
        @keyframes float1 {
          0%, 100% { transform: translate(0, 0) scale(1); }
          33% { transform: translate(30px, 40px) scale(1.1); }
          66% { transform: translate(-20px, 30px) scale(0.95); }
        }
        @keyframes float2 {
          0%, 100% { transform: translate(0, 0) scale(1); }
          33% { transform: translate(-35px, -30px) scale(1.08); }
          66% { transform: translate(25px, -40px) scale(0.92); }
        }
        @keyframes float3 {
          0%, 100% { transform: translate(0, 0) scale(1); }
          50% { transform: translate(-40px, 35px) scale(1.15); }
        }
        @keyframes float4 {
          0%, 100% { transform: translate(0, 0) scale(1); }
          50% { transform: translate(45px, -30px) scale(1.12); }
        }
      `}</style>
    </div>
  )
}
