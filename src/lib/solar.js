// Le coût actualisé d'un kilowattheure solaire, comme dans malinergy/analysis/solaire.py.

export function solarCost({ cout_wc, productible, entretien_pct, taux_pct, duree_ans, vieillissement_pct }) {
  const investment = cout_wc * 1000 // par kWc
  let spending = investment
  let energy = 0
  for (let year = 1; year <= duree_ans; year += 1) {
    const discount = (1 + taux_pct / 100) ** -year
    spending += (investment * entretien_pct * discount) / 100
    energy += productible * (1 - vieillissement_pct / 100) ** (year - 1) * discount
  }
  return spending / energy
}
