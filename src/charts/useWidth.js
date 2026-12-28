import { useLayoutEffect, useRef, useState } from 'react'

const DEFAULT_WIDTH = 720

// Le serveur dessine à une largeur moyenne ; le navigateur redessine à la bonne.
export function useWidth() {
  const ref = useRef(null)
  const [width, setWidth] = useState(DEFAULT_WIDTH)
  useLayoutEffect(() => {
    const measure = () => setWidth(Math.max(240, Math.round(ref.current.clientWidth)))
    measure()
    const observer = new ResizeObserver(measure)
    observer.observe(ref.current)
    return () => observer.disconnect()
  }, [])
  return [ref, width]
}
