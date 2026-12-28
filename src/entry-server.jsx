import { StrictMode } from 'react'
import { renderToString } from 'react-dom/server'
import { App } from './App.jsx'
import { findRoute, loadRoute, routes, SITE } from './routes.js'

export { routes, SITE }

export async function render(path) {
  const route = findRoute(path)
  const initial = await loadRoute(route)
  const html = renderToString(
    <StrictMode>
      <App initial={initial} />
    </StrictMode>,
  )
  return { html, head: initial.head, modules: [route.module, route.data].filter(Boolean) }
}
