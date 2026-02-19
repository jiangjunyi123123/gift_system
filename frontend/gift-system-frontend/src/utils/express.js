/**
 * 快递查询链接 - 聚合与各家快递
 * 快递100: 可查多数国内快递，支持自动识别
 * 各家小程序需在微信内打开，此处提供网页版查询链接
 */
export const EXPRESS_OPTIONS = [
  { code: '', name: '自动识别' },
  { code: 'SF', name: '顺丰速运' },
  { code: 'ZTO', name: '中通快递' },
  { code: 'YTO', name: '圆通速递' },
  { code: 'YD', name: '韵达快递' },
  { code: 'Yunda', name: '韵达' },
  { code: 'EMS', name: 'EMS快递' },
  { code: 'STO', name: '申通快递' },
  { code: 'JT', name: '极兔速递' },
  { code: 'JD', name: '京东物流' },
  { code: 'DBL', name: '德邦快递' },
]

/** 快递100 - 聚合查询，自动识别快递公司 */
export const getKuaidi100Url = (trackingNumber) => {
  if (!trackingNumber || !String(trackingNumber).trim()) return null
  const nu = encodeURIComponent(String(trackingNumber).trim())
  return `https://www.kuaidi100.com/chaxun?nu=${nu}`
}

/** 顺丰查询 */
export const getSfExpressUrl = (trackingNumber) => {
  if (!trackingNumber || !String(trackingNumber).trim()) return null
  const num = encodeURIComponent(String(trackingNumber).trim())
  return `https://www.sf-express.com/cn/sc/dynamic_function/waybill/#search/bill-number/${num}`
}

/** 中通查询 */
export const getZtoUrl = (trackingNumber) => {
  if (!trackingNumber || !String(trackingNumber).trim()) return null
  const num = encodeURIComponent(String(trackingNumber).trim())
  return `https://www.zto.com/GobalService/Track?billCode=${num}`
}

/** 圆通查询 */
export const getYtoUrl = (trackingNumber) => {
  if (!trackingNumber || !String(trackingNumber).trim()) return null
  const num = encodeURIComponent(String(trackingNumber).trim())
  return `https://www.yto.net.cn/gw/page/search.html?waybillNos=${num}`
}

/** 根据快递公司代码获取查询链接 */
export const getExpressQueryUrl = (trackingNumber, expressCode) => {
  const num = (trackingNumber || '').trim()
  if (!num) return null
  const code = (expressCode || '').toUpperCase()
  if (code === 'SF') return getSfExpressUrl(num)
  if (code === 'ZTO') return getZtoUrl(num)
  if (code === 'YTO') return getYtoUrl(num)
  return getKuaidi100Url(num)
}
