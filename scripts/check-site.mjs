// Relit les pages écrites et refuse une erreur visible : lien mort, valeur manquante,
// titre en double, espace oubliée. Lancé après chaque compilation, ici et chez Vercel.

import { readdir, readFile } from 'node:fs/promises'
import { join, relative, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

const dist = fileURLToPath(new URL('../dist', import.meta.url))
const entries = await readdir(dist, { recursive: true, withFileTypes: true })
const files = entries.filter((entry) => entry.isFile()).map((entry) => relative(dist, join(entry.parentPath, entry.name)).split(sep).join('/'))
const present = new Set(files)

const pages = new Map()
for (const file of files.filter((name) => name.endsWith('.html'))) pages.set(file, await readFile(join(dist, file), 'utf8'))

const problems = []
const titles = new Map()
const idsOf = (html) => [...html.matchAll(/\sid="([^"]+)"/g)].map((match) => match[1])
const decode = (text) => text.replaceAll('&amp;', '&').replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&lt;', '<').replaceAll('&gt;', '>')
const textOf = (html) => decode(html.replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, ' ').replace(/<!--.*?-->/g, '').replace(/<[^>]+>/g, '\ue000'))

// « /economie » est servi par economie.html, « / » par index.html.
const pageFile = (path) => (path === '/' ? 'index.html' : `${path.slice(1)}.html`)

for (const [file, html] of pages) {
  const report = (problem) => problems.push(`${file} : ${problem}`)
  const body = html.slice(html.indexOf('<body'))

  const headings = body.match(/<h1[\s>]/g) ?? []
  if (headings.length !== 1) report(`${headings.length} titres h1`)

  const title = html.match(/<title>(.+?)<\/title>/)?.[1]
  if (!title) report('pas de titre')
  else if (titles.has(title)) report(`même titre que ${titles.get(title)}`)
  titles.set(title, file)

  const description = html.match(/<meta name="description" content="([^"]*)"/)?.[1] ?? ''
  if (description.length < 30 || description.length > 200) report(`description de ${description.length} caractères`)

  const ids = idsOf(body)
  const doubles = ids.filter((id, index) => ids.indexOf(id) !== index)
  if (doubles.length) report(`identifiants en double : ${[...new Set(doubles)].join(', ')}`)

  const text = textOf(body)
  for (const [pattern, name] of [
    [/undefined|NaN|\[object|\bnull\b/, 'valeur manquante'],
    [/[a-zé\d] [:;?!»]|\d %|« \S/, 'espace insécable oubliée'],
    [/[A-Za-zé]'[A-Za-zé]/, 'apostrophe droite'],
    [/[^\s\ue000] {2,}[^\s\ue000]|[^\s\ue000]\s,/, 'espace en trop'],
  ]) {
    const found = text.match(pattern)
    if (found) report(`${name} : « ${text.slice(Math.max(0, found.index - 30), found.index + 30).replaceAll('\ue000', '|').trim()} »`)
  }

  for (const [, attribute, raw] of body.matchAll(/\s(href|src)="([^"]*)"/g)) {
    const link = decode(raw)
    if (/^https?:/.test(link)) {
      if (link.startsWith('http:')) report(`lien non chiffré : ${link}`)
      continue
    }
    const [path, anchor] = link.split('#')
    const target = path === '' ? file : present.has(path.slice(1)) ? path.slice(1) : pageFile(path)
    if (!present.has(target)) report(`${attribute} mort : ${link}`)
    else if (anchor && !idsOf(pages.get(target) ?? '').includes(anchor)) report(`ancre absente : ${link}`)
  }
}

for (const file of ['sitemap.xml', 'robots.txt', '404.html', 'partage.png', 'favicon.svg']) if (!present.has(file)) problems.push(`${file} manque`)

if (problems.length) {
  console.error(problems.join('\n'))
  process.exit(1)
}
console.log(`${pages.size} pages relues, aucun défaut.`)
