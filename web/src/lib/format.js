export const num = (x, digits = 2) =>
  x === null || x === undefined
    ? 'tidak ada'
    : Number(x).toLocaleString('id-ID', { minimumFractionDigits: digits, maximumFractionDigits: digits })

export const integer = (x) => num(x, 0)

/** Backend times look like "2023-10-15 15:53 UTC". */
export function dateTime(text) {
  const d = new Date(text.replace(' UTC', 'Z').replace(' ', 'T'))
  if (Number.isNaN(d.getTime())) return text
  const day = d.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
  return `${day}, ${text.slice(11, 16)} UTC`
}

export const initials = (name) =>
  name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase()
