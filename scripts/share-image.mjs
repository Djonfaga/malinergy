// Dessine public/partage.png, l'image qui accompagne un lien partagé.
// Il faut un navigateur Chrome ou Edge ; son chemin peut être donné dans CHROME.

import { execFileSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { columnPath, linear } from '../src/charts/scale.js'

const root = fileURLToPath(new URL('..', import.meta.url))
const browser = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
].find((path) => path && existsSync(path))
if (!browser) throw new Error('Aucun navigateur trouvé : donnez son chemin dans CHROME.')

const { lignes: years } = JSON.parse(await readFile(join(root, 'malinergy/data/historique.json'), 'utf8'))
const font = (path) => pathToFileURL(join(root, 'node_modules/@fontsource', path)).href

const [width, base, step] = [1040, 236, 1040 / years.length]
const y = linear([0, 2900], [base, 4])
const columns = years.map(({ annee, hydraulique_gwh: hydro, autres_gwh: others }, index) => {
  const x = index * step + 8
  return `
    <path fill="#3b5bbf" d="${columnPath(x, step - 16, base, y(hydro), 0)}" />
    <path fill="#ad4935" d="${columnPath(x, step - 16, y(hydro) - 3, y(hydro + others), 6)}" />
    ${annee % 5 === 4 || annee === 2024 ? `<text x="${x + (step - 16) / 2}" y="${base + 30}" text-anchor="middle">${annee}</text>` : ''}`
})

const page = `<!doctype html>
<html lang="fr">
<meta charset="utf-8">
<style>
  @font-face { font-family: Titres; src: url('${font('source-serif-4/files/source-serif-4-latin-600-normal.woff2')}'); }
  @font-face { font-family: Textes; src: url('${font('ibm-plex-sans/files/ibm-plex-sans-latin-400-normal.woff2')}'); }
  @font-face { font-family: Textes; font-weight: 600; src: url('${font('ibm-plex-sans/files/ibm-plex-sans-latin-600-normal.woff2')}'); }
  body { box-sizing: border-box; width: 1200px; height: 630px; margin: 0; padding: 56px 80px 0; background: #fbf8f2; color: #14120b; font: 24px/1.4 Textes; }
  h1 { margin: 0 0 14px; font: 66px/1.06 Titres; letter-spacing: -0.015em; }
  p { margin: 0; color: #3d392e; }
  svg { display: block; margin-top: 22px; overflow: visible; }
  text { fill: #6b6452; font: 20px Textes; }
  ul { display: flex; gap: 28px; margin: 14px 0 0; padding: 0; list-style: none; font-size: 21px; }
  li::before { display: inline-block; width: 16px; height: 16px; margin-right: 10px; border-radius: 4px; background: var(--key); content: ''; }
</style>
<h1>L’électricité du Mali,<br>chiffre par chiffre</h1>
<p>Production et achats d’EDM-SA, de 2004 à 2024. <strong>malinergy.vercel.app</strong></p>
<ul><li style="--key: #3b5bbf">Barrages</li><li style="--key: #ad4935">Thermique, importations et solaire</li></ul>
<svg width="${width}" height="${base + 40}">${columns.join('')}<path d="M0 ${base}H${width}" stroke="#9c9583" /></svg>
</html>`

const folder = await mkdtemp(join(tmpdir(), 'partage-'))
try {
  const source = join(folder, 'page.html')
  await writeFile(source, page)
  execFileSync(browser, [
    '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--no-first-run',
    `--user-data-dir=${join(folder, 'profil')}`, '--window-size=1200,630', '--force-device-scale-factor=1',
    `--screenshot=${join(root, 'public/partage.png')}`, pathToFileURL(source).href,
  ], { stdio: 'ignore' })
} finally {
  await rm(folder, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 })
}
console.log('public/partage.png écrite.')
