import { fpColor } from './Fingerprint.jsx'

/** Discover Weekly artwork: one slanted strip per recommended song, height = score, colour = its fingerprint. */
export default function ScoreStrips({ rows, lookup, className = '' }) {
  const max = Math.max(...rows.map((r) => r.score))
  const min = Math.min(...rows.map((r) => r.score))
  const step = 100 / rows.length
  return (
    <svg className={`strips ${className}`} viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true">
      {rows.map((r, i) => {
        const h = 18 + 34 * ((r.score - min) / (max - min || 1))
        const x = i * step
        const w = step * 0.82
        const fp = lookup(r.track)?.fp
        // Top half and bottom half use the song's two most different cells.
        const cells = fp?.cells ?? [0]
        const slant = 3
        const top = 60 - h
        const mid = 60 - h * 0.45
        return (
          <g key={r.track}>
            <polygon points={`${x},${top} ${x + w},${top + slant} ${x + w},${mid + slant} ${x},${mid}`}
              fill={fpColor(fp, Math.max(1, Math.max(...cells) - 1))} />
            <polygon points={`${x},${mid} ${x + w},${mid + slant} ${x + w},60 ${x},60`}
              fill={fpColor(fp, Math.min(-1, Math.min(...cells) + 1))} />
          </g>
        )
      })}
    </svg>
  )
}
