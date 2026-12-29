import { memo } from 'react'

const LIGHTNESS = [14, 25, 38, 53, 68]   // cell value -2..2

export const fpColor = (fp, value) =>
  fp ? `hsl(${fp.hue} ${value > 0 ? 62 : 48}% ${LIGHTNESS[value + 2]}%)` : `hsl(240 5% ${20 + value * 3}%)`

/** 4 x 4 pattern drawn from the song's real embedding. It stands in for a cover, it is not one. */
export const Fingerprint = memo(function Fingerprint({ fp, className = '' }) {
  const cells = fp?.cells ?? Array(16).fill(0)
  return (
    <svg className={`fp ${className}`} viewBox="0 0 4 4" shapeRendering="crispEdges" aria-hidden="true">
      {cells.map((v, i) => (
        <rect key={i} x={i % 4} y={Math.floor(i / 4)} width="1.02" height="1.02" fill={fpColor(fp, v)} />
      ))}
    </svg>
  )
})

/** Four songs in one square, for a session. */
export function Mosaic({ tracks, lookup, className = '' }) {
  const four = [...new Set(tracks)].slice(0, 4)
  if (four.length < 4) return <Fingerprint fp={lookup(four[0])?.fp} className={className} />
  return (
    <span className={`mosaic ${className}`} aria-hidden="true">
      {four.map((t) => <Fingerprint key={t} fp={lookup(t)?.fp} />)}
    </span>
  )
}
