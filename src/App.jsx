import { Layout } from './components/Layout.jsx'
import { Router } from './lib/router.jsx'

export function App({ initial }) {
  return (
    <Router initial={initial}>
      {({ Page, props, path }) => (
        <Layout>
          <Page key={path} {...props} />
        </Layout>
      )}
    </Router>
  )
}
