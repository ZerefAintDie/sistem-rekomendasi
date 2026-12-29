import { usePlayer } from '../lib/player.js'

export const songLabel = (track, lookup, showNames) =>
  (showNames && lookup(track)?.name) || `Lagu ${track}`

/** Made-up title plus the real ID, or only the ID when names are switched off. */
export default function SongText({ track, note }) {
  const { lookup, showNames } = usePlayer()
  const named = showNames && lookup(track)?.name
  const sub = [named && `ID ${track}`, note].filter(Boolean).join(' · ')
  return (
    <span className="song-text">
      <span className="song-title">{songLabel(track, lookup, showNames)}</span>
      {sub && <span className="song-sub">{sub}</span>}
    </span>
  )
}
