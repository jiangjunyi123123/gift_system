import { useEffect, useState } from 'react'

export default function useRefreshSignal() {
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const handler = () => setRefreshKey((prev) => prev + 1)
    window.addEventListener('app:refresh', handler)
    return () => window.removeEventListener('app:refresh', handler)
  }, [])

  return refreshKey
}
