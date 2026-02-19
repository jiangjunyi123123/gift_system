import React, { useEffect, useMemo, useRef, useState } from 'react'
import { resolveImageUrl } from '../utils/imageUrl.js'

export default function SmartImage({ src, alt = '', className = '', style, fallback }) {
  const resolvedSrc = useMemo(() => resolveImageUrl(src), [src])
  const [displaySrc, setDisplaySrc] = useState(resolvedSrc)
  const [triedBlob, setTriedBlob] = useState(false)
  const objectUrlRef = useRef('')

  useEffect(() => {
    setDisplaySrc(resolvedSrc)
    setTriedBlob(false)
    if (objectUrlRef.current) {
      URL.revokeObjectURL(objectUrlRef.current)
      objectUrlRef.current = ''
    }
  }, [resolvedSrc])

  useEffect(() => {
    return () => {
      if (objectUrlRef.current) {
        URL.revokeObjectURL(objectUrlRef.current)
      }
    }
  }, [])

  const handleError = async () => {
    if (!resolvedSrc || triedBlob) return
    setTriedBlob(true)
    try {
      const response = await fetch(resolvedSrc)
      if (!response.ok) throw new Error('image fetch failed')
      const blob = await response.blob()
      const objectUrl = URL.createObjectURL(blob)
      objectUrlRef.current = objectUrl
      setDisplaySrc(objectUrl)
    } catch (error) {
      if (fallback) setDisplaySrc(fallback)
    }
  }

  if (!displaySrc) return null

  return (
    <img
      src={displaySrc}
      alt={alt}
      className={className}
      style={style}
      onError={handleError}
    />
  )
}
