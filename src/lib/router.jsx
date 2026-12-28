import { createContext, startTransition, use, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { findRoute, loadRoute } from '../routes.js'

const RouterContext = createContext(null)

// Lu par le serveur et par le navigateur : la page est toujours chargée avant d'être dessinée.
export function Router({ initial, children }) {
  const [view, setView] = useState(initial)
  const latest = useRef(0)
  const arrival = useRef(null)

  const show = useCallback(async (path, onReady) => {
    const visit = (latest.current += 1)
    const next = await loadRoute(findRoute(path))
    // Un clic plus récent l'emporte.
    if (visit !== latest.current) return
    onReady()
    startTransition(() => setView(next))
  }, [])

  const navigate = useCallback((href) => {
    const url = new URL(href, window.location.href)
    show(url.pathname, () => {
      window.history.replaceState({ ...window.history.state, y: window.scrollY }, '')
      window.history.pushState(null, '', url)
      arrival.current = { hash: url.hash, y: 0 }
    }).catch(() => window.location.assign(href)) // le site a changé depuis : on recharge
  }, [show])

  useEffect(() => {
    let current = window.location.pathname
    const onPop = (event) => {
      const { pathname, hash } = window.location
      if (pathname === current) return // simple saut dans la page
      const y = event.state?.y ?? 0
      show(pathname, () => {
        arrival.current = { hash: y ? '' : hash, y }
      }).catch(() => window.location.reload())
    }
    current = view.path
    window.addEventListener('popstate', onPop)
    return () => window.removeEventListener('popstate', onPop)
  }, [show, view.path])

  useLayoutEffect(() => {
    if (!arrival.current) return
    const { hash, y } = arrival.current
    arrival.current = null
    document.title = view.head.title
    document.querySelector('meta[name="description"]')?.setAttribute('content', view.head.description)
    document.querySelector('link[rel="canonical"]')?.setAttribute('href', view.head.canonical)
    const target = hash && document.getElementById(decodeURIComponent(hash.slice(1)))
    if (target) target.scrollIntoView()
    else window.scrollTo(0, y)
    // Un lecteur d'écran annonce ainsi la nouvelle page.
    document.querySelector('h1')?.focus({ preventScroll: true })
  }, [view])

  const value = useMemo(() => ({ path: view.path, navigate }), [view.path, navigate])
  return <RouterContext value={value}>{children(view)}</RouterContext>
}

export function useRouter() {
  return use(RouterContext)
}

function isPlainClick(event) {
  return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey
}

// Un lien interne. Sans JavaScript, c'est un lien ordinaire.
export function Link({ to, onClick, ...props }) {
  const { path, navigate } = useRouter()
  const [pathname] = to.split('#')
  const preload = () => {
    if (pathname && pathname !== path) loadRoute(findRoute(pathname)).catch(() => {})
  }
  return (
    <a
      href={to}
      onPointerEnter={preload}
      onFocus={preload}
      onClick={(event) => {
        onClick?.(event)
        if (event.defaultPrevented || !isPlainClick(event) || !pathname || pathname === path) return
        event.preventDefault()
        navigate(to)
      }}
      {...props}
    />
  )
}
