// Écrit chaque page en HTML après la compilation : le site se lit sans JavaScript,
// et une page s'affiche avant que le reste soit téléchargé.

import { mkdir, readFile, rm, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const root = fileURLToPath(new URL('..', import.meta.url))
const dist = join(root, 'dist')
const { render, routes, SITE } = await import(pathToFileURL(join(root, 'dist-ssr/entry-server.js')).href)

const template = await readFile(join(dist, 'index.html'), 'utf8')
const manifest = JSON.parse(await readFile(join(dist, '.vite/manifest.json'), 'utf8'))

const escape = (text) => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;')

// Les fichiers dont une page a besoin, pour les demander tout de suite plutôt qu'un par un.
function filesOf(entry, seen = new Set()) {
  if (!manifest[entry] || seen.has(entry)) return seen
  seen.add(entry)
  for (const next of manifest[entry].imports ?? []) filesOf(next, seen)
  return seen
}
const start = filesOf('src/entry-client.jsx')
const fonts = Object.values(manifest)
  .flatMap((entry) => entry.assets ?? [])
  .filter((file) => file.endsWith('.woff2') && /plex-sans-latin-400|serif-4-latin-600/.test(file))

function headTags({ title, heading, description, canonical, type }, modules) {
  const image = `${SITE}/partage.png`
  return [
    `<title>${escape(title)}</title>`,
    `<meta name="description" content="${escape(description)}" />`,
    `<link rel="canonical" href="${canonical}" />`,
    `<meta property="og:site_name" content="Malinergy" />`,
    `<meta property="og:locale" content="fr_FR" />`,
    `<meta property="og:type" content="${type}" />`,
    `<meta property="og:title" content="${escape(heading)}" />`,
    `<meta property="og:description" content="${escape(description)}" />`,
    `<meta property="og:url" content="${canonical}" />`,
    `<meta property="og:image" content="${image}" />`,
    `<meta property="og:image:width" content="1200" />`,
    `<meta property="og:image:height" content="630" />`,
    `<meta property="og:image:alt" content="Malinergy, l’électricité du Mali chiffre par chiffre" />`,
    `<meta name="twitter:card" content="summary_large_image" />`,
    ...[...new Set(fonts)].map((file) => `<link rel="preload" href="/${file}" as="font" type="font/woff2" crossorigin />`),
    ...modules.map((file) => `<link rel="modulepreload" href="/${file}" crossorigin />`),
  ].join('\n    ')
}

async function write(path, file, { indexed = true } = {}) {
  const { html, head, modules: used } = await render(path)
  const wanted = new Set(used.flatMap((source) => [...filesOf(source)]))
  const modules = [...wanted].filter((entry) => !start.has(entry)).map((entry) => manifest[entry].file).filter((name) => name.endsWith('.js'))
  const tags = headTags(head, modules) + (indexed ? '' : '\n    <meta name="robots" content="noindex" />')
  const page = template.replace('<!--head-->', () => tags).replace('<!--app-->', () => html)
  const target = join(dist, file)
  await mkdir(dirname(target), { recursive: true })
  await writeFile(target, page)
}

for (const { path } of routes) await write(path, path === '/' ? 'index.html' : `${path.slice(1)}.html`)
await write('/404', '404.html', { indexed: false })

const urls = routes.map(({ path }) => `  <url><loc>${SITE}${path === '/' ? '/' : path}</loc></url>`).join('\n')
await writeFile(
  join(dist, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`,
)
await writeFile(join(dist, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap.xml\n`)

await rm(join(root, 'dist-ssr'), { recursive: true, force: true })
await rm(join(dist, '.vite'), { recursive: true, force: true })
console.log(`${routes.length + 1} pages écrites.`)
