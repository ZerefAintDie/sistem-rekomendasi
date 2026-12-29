import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { usePlayer } from '../lib/player.js'
import { dateTime, num } from '../lib/format.js'
import { Fingerprint, Mosaic } from '../components/Fingerprint.jsx'
import ScoreStrips from '../components/ScoreStrips.jsx'
import SongText from '../components/SongText.jsx'

const FILTERS = [
  { key: 'semua', label: 'Semua' },
  { key: 'riwayat', label: 'Riwayat' },
  { key: 'baru', label: 'Lagu baru' },
]
const HOME_SESSIONS = 7   // plus the Discover Weekly tile = 8

function Shelf({ title, sub, items, empty }) {
  const { current, select, lookup } = usePlayer()
  const queue = items.map((i) => i.track)
  return (
    <section className="shelf">
      <h2>{title}</h2>
      <p className="shelf-sub">{sub}</p>
      {items.length === 0 ? <p>{empty}</p> : (
        <ul className="shelf-row">
          {items.map((i) => (
            <li key={i.track}>
              <button type="button" className={`tile ${current === i.track ? 'is-active' : ''}`}
                aria-pressed={current === i.track} onClick={() => select(i.track, queue, title)}>
                <Fingerprint fp={lookup(i.track)?.fp} />
                <SongText track={i.track} note={i.note} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default function Home() {
  const { data, base, lookup, showNames } = usePlayer()
  const [filter, setFilter] = useState('semua')
  const who = (showNames && data.user.name) || `User ${data.user.id}`
  const fresh = data.playlist.filter((r) => !r.heard).length

  useEffect(() => { document.title = 'Beranda | REACTA' }, [])

  return (
    <div className="home">
      <section className="banner">
        <ScoreStrips rows={data.playlist.slice(0, 12)} lookup={lookup} />
        <div className="banner-text">
          <p>Dibuat untuk {who}</p>
          <h1>Discover Weekly</h1>
          <p>{data.playlist.length} lagu untuk sesi {dateTime(data.target.time)}, {fresh} di antaranya belum pernah kamu dengar.</p>
          <Link className="btn btn-primary" to={`${base}/discover`}>Buka playlist</Link>
        </div>
      </section>

      <div className="chips" role="group" aria-label="Saring isi beranda">
        {FILTERS.map((f) => (
          <button key={f.key} type="button" className="chip" aria-pressed={filter === f.key} onClick={() => setFilter(f.key)}>{f.label}</button>
        ))}
      </div>

      {filter !== 'baru' && (
        <section aria-label="Pintasan">
          <ul className="shortcuts">
            <li>
              <Link className="shortcut" to={`${base}/discover`}>
                <ScoreStrips rows={data.playlist.slice(0, 5)} lookup={lookup} />
                <span>Discover Weekly</span>
              </Link>
            </li>
            {data.sessions.slice(0, HOME_SESSIONS).map((s) => (
              <li key={s.session_id}>
                <Link className="shortcut" to={`${base}/sesi/${s.session_id}`}>
                  <Mosaic tracks={s.tracks} lookup={lookup} />
                  <span>{dateTime(s.time).split(',')[0]}<small>Sesi {s.time.slice(11, 16)} UTC</small></span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {filter !== 'riwayat' && (
        <Shelf title="Lagu baru untukmu" sub="Skor tertinggi di antara lagu yang belum pernah kamu dengar."
          items={data.new_songs.map((r) => ({ track: r.track, note: `skor ${num(r.score)}` }))}
          empty="Semua lagu di 50 skor teratas sudah pernah kamu dengar." />
      )}
      {filter !== 'baru' && (
        <Shelf title="Sering kamu dengar" sub="Dari riwayat sebelum sesi yang ditebak."
          items={data.often.map((o) => ({ track: o.track, note: `${o.count} kali` }))}
          empty="User ini belum punya riwayat lagu." />
      )}
      <p className="fine">Kotak berwarna adalah pola yang digambar dari embedding lagu, bukan cover album. {showNames && 'Judul dan nama user adalah nama samaran, ID-nya asli.'}</p>
    </div>
  )
}
