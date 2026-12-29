import { useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { usePlayer } from '../lib/player.js'
import TrackTable from '../components/TrackTable.jsx'

export default function Search() {
  const { data, showNames } = usePlayer()
  const [params] = useSearchParams()
  const q = (params.get('q') ?? '').trim()
  const needle = q.toLowerCase()

  useEffect(() => { document.title = 'Cari | REACTA' }, [])

  const found = !needle ? [] : Object.entries(data.tracks)
    .filter(([id, t]) => id.startsWith(needle) || (showNames && t.name.toLowerCase().includes(needle)))
    .map(([id]) => Number(id))
  return (
    <div className="album-body">
      <h1>{q ? `Hasil untuk "${q}"` : 'Cari lagu'}</h1>
      <p>Pencarian mencakup lagu di rekomendasi, 30 sesi riwayat, dan sesi asli user ini.</p>
      {q && (found.length > 0
        ? <TrackTable rows={found.map((track) => ({ track }))} queue={found} queueName="Hasil pencarian" />
        : <p className="empty">Tidak ada lagu yang cocok. Coba potongan judul atau angka awal ID.</p>)}
    </div>
  )
}
