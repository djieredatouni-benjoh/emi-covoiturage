const JOURS = ['dim.', 'lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.']
const p2 = (n) => String(n).padStart(2, '0')

export function dateCourte(iso) {
  const d = new Date(iso)
  return `${JOURS[d.getDay()]} ${p2(d.getDate())}/${p2(d.getMonth() + 1)} · ${p2(d.getHours())}h${p2(d.getMinutes())}`
}

export const prix = (v) => `${Number(v).toLocaleString('fr-FR')} MAD`
export const places = (n) => (n === 1 ? '1 place restante' : `${n} places restantes`)
