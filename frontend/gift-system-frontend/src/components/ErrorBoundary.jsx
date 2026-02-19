import React from 'react'

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, message: '' }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, message: error?.message || '页面渲染失败' }
  }

  componentDidCatch(error) {
    // eslint-disable-next-line no-console
    console.error('Render error:', error)
    const msg = (error && (error.message || error.stack || String(error))) || this.state.message
    if (typeof window.__showAppError === 'function') {
      window.__showAppError('React 渲染错误：' + msg)
    }
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="empty-state" style={{ padding: '24px', textAlign: 'center', minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <strong style={{ color: '#b91c1c' }}>页面渲染失败</strong>
          <pre style={{ marginTop: 12, textAlign: 'left', whiteSpace: 'pre-wrap', wordBreak: 'break-all', maxWidth: '100%' }}>{this.state.message}</pre>
        </div>
      )
    }
    return this.props.children
  }
}
