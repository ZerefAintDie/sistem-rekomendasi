import { useEffect, useState } from 'react'
import { usePlayer } from '../lib/player.js'
import { dateTime } from '../lib/format.js'
import ScoreStrips from '../components/ScoreStrips.jsx'
import TrackTable from '../components/TrackTable.jsx'

const FILTERS = [
  { key: 'semua', label: 'Semua', test: () => true },
  { key: 'baru', label: 'Baru', test: (r) => !r.heard },
  { key: 'pernah', label: 'Pernah didengar', test: (r) => r.heard },
  { key: 'cocok', label: 'Cocok dengan sesi asli', test: (r) => r.hit },
]

export default function Discover() {
  const { data, lookup, showNames } = usePlayer()
  const [filter, setFilter] = useState('semua')
  const rows = data.playlist.filter(FILTERS.find((f) => f.key === filter).test)
  const who = (showNames && data.user.name) || `User ${data.user.id}`

  useEffect(() => { document.title = 'Discover Weekly | REACTA' }, [])

  return (
    <div className="album">
      <header className="album-head">
        <ScoreStrips rows={data.playlist} lookup={lookup} />
        <div className="album-text">
          <h1>Discover Weekly</h1>
          <p>Tebakan {data.model_name} untuk sesi {dateTime(data.target.time)}.</p>
          <p>Dibuat untuk <strong>{who}</strong> · {data.playlist.length} lagu, {data.stats.hits_playlist} cocok dengan sesi asli</p>
        </div>
      </header>
      <div className="album-body">
        <div className="chips" role="group" aria-label="Saring lagu">
          {FILTERS.map((f) => (
            <button key={f.key} type="button" className="chip" aria-pressed={filter === f.key} onClick={() => setFilter(f.key)}>{f.label}</button>
          ))}
        </div>
        {rows.length > 0
          ? <TrackTable rows={rows} queue={rows.map((r) => r.track)} queueName="Discover Weekly" scored />
          : <p className="empty">Tidak ada lagu di playlist ini yang masuk saringan itu. Pilih Semua untuk melihat {data.playlist.length} lagu.</p>}
      </div>
    </div>
  )
}
