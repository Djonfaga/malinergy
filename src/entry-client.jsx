import { StrictMode } from 'react'
import { createRoot, hydrateRoot } from 'react-dom/client'
import { App } from './App.jsx'
import { findRoute, loadRoute } from './routes.js'
import './styles/index.css'

const root = document.getElementById('root')

loadRoute(findRoute(window.location.pathname)).then((initial) => {
  const app = (
    <StrictMode>
      <App initial={initial} />
    </StrictMode>
  )
  // En ligne, la page est déjà écrite dans le HTML ; avec « npm run dev », elle est vide.
  if (root.firstElementChild) hydrateRoot(root, app)
  else {
    document.title = initial.head.title
    createRoot(root).render(app)
  }
})
