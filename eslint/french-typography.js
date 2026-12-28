// Règle maison : les espaces et les apostrophes du français dans les textes du site.
// `npm run lint -- --fix` les corrige. Les mêmes règles existent en Python, pour les
// données, dans malinergy/typographie.py.

const NBSP = '\u00a0'
const NARROW = '\u202f'
const SPACES = `[ ${NBSP}${NARROW}]`
const UNITS = '%|MW|GWh|MWh|kWh|kW|MWc|kWc|kV|km|h|Hz|FCFA|milliards?|millions?|dollars|ampères|litres'

const RULES = [
  [/(?<=[A-Za-zÀ-ÿœ])'(?=[A-Za-zÀ-ÿœ«{])/g, '’'],
  [new RegExp(`${SPACES}+:(?=$|\\s)`, 'g'), `${NBSP}:`],
  [new RegExp(`(^|[^\\s])${SPACES}+([;?!])(?=$|\\s|${SPACES}*»)`, 'g'), `$1${NARROW}$2`],
  [new RegExp(`«${SPACES}*(?=\\S)`, 'g'), `«${NBSP}`],
  [new RegExp(`(?<=\\S)${SPACES}*»`, 'g'), `${NBSP}»`],
  [new RegExp(`(?<=\\d)${SPACES}(?=\\d{3}(?!\\d))`, 'g'), NARROW],
  [new RegExp(`(?<=\\d)${SPACES}(?=(?:${UNITS})(?![\\wÀ-ÿ]))`, 'g'), NBSP],
]

// L'unité qui suit une valeur calculée : « {production} GWh ».
const UNIT_AFTER_VALUE = new RegExp(`^${SPACES}(?=(?:${UNITS})(?![\\wÀ-ÿ]))`)

export function fixFrench(text) {
  return RULES.reduce((result, [pattern, replacement]) => result.replace(pattern, replacement), text)
}

// Attributs dont la valeur est lue par quelqu'un. Hors des balises, tout texte est relu.
const READ_ATTRIBUTES = new Set(['alt', 'aria-label', 'caption', 'label', 'note', 'subtitle', 'title', 'summary'])

export const frenchTypography = {
  meta: {
    type: 'layout',
    fixable: 'whitespace',
    messages: { wrong: 'Typographie : « {{ found }} » devrait s’écrire « {{ fixed }} ».' },
    schema: [],
  },
  create(context) {
    const { sourceCode } = context

    // `start` et `end` : ce qui entoure le texte dans le fichier (guillemets, accolades).
    function check(node, { start = 0, end = 0, afterValue = false } = {}) {
      const whole = sourceCode.getText(node)
      const raw = whole.slice(start, whole.length - end)
      const fixed = afterValue ? fixFrench(raw).replace(UNIT_AFTER_VALUE, NBSP) : fixFrench(raw)
      if (fixed === raw) return
      let i = 0
      while (raw[i] === fixed[i]) i += 1
      const excerpt = (text) => text.slice(Math.max(0, i - 8), i + 8).trim()
      context.report({
        node,
        messageId: 'wrong',
        data: { found: excerpt(raw), fixed: excerpt(fixed) },
        fix: (fixer) => fixer.replaceTextRange([node.range[0] + start, node.range[1] - end], fixed),
      })
    }

    return {
      JSXText(node) {
        const siblings = node.parent.children
        check(node, { afterValue: siblings[siblings.indexOf(node) - 1]?.type === 'JSXExpressionContainer' })
      },
      Literal(node) {
        const { parent, value } = node
        if (typeof value !== 'string' || (parent.type === 'JSXAttribute' && !READ_ATTRIBUTES.has(parent.name.name))) return
        check(node, { start: 1, end: 1 })
      },
      TemplateElement(node) {
        const first = node.parent.quasis[0] === node
        check(node, { start: 1, end: node.tail ? 1 : 2, afterValue: !first })
      },
    }
  },
}
