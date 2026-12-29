import { useEffect } from 'react'
import { Link, useParams } from 'react-router-dom'
import { usePlayer } from '../lib/player.js'
import { dateTime } from '../lib/format.js'
import { Mosaic } from '../components/Fingerprint.jsx'
import TrackTable from '../components/TrackTable.jsx'

export default function Session() {
  const { id } = useParams()
  const { data, base, lookup } = usePlayer()
  const s = data.sessions.find((x) => String(x.session_id) === id)

  useEffect(() => { document.title = `Sesi ${id} | REACTA` }, [id])

  if (!s) {
    return (
      <div className="album-body">
        <h1>Sesi {id} tidak ada di riwayat ini</h1>
        <p>Yang bisa dibuka hanya 30 sesi terakhir sebelum sesi yang ditebak.</p>
        <Link className="btn" to={base}>Kembali ke beranda</Link>
      </div>
    )
  }
  const name = `Sesi ${dateTime(s.time)}`
  return (
    <div className="album">
      <header className="session-head">
        <Mosaic tracks={s.tracks} lookup={lookup} />
        <div>
          <h1>{name}</h1>
          <p>Sesi {s.session_id} · {s.tracks.length} lagu yang didengar user</p>
        </div>
      </header>
      <div className="album-body">
        <TrackTable rows={s.tracks.map((track) => ({ track }))} queue={s.tracks} queueName={name} />
      </div>
    </div>
  )
}
