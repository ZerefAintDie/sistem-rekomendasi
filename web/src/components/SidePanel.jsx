import { usePlayer } from '../lib/player.js'
import { integer, num } from '../lib/format.js'
import { BarRow } from './Bar.jsx'
import { Fingerprint } from './Fingerprint.jsx'
import ModelStats from './ModelStats.jsx'
import SongText from './SongText.jsx'

const PARTS = [
  { key: 'bl', label: 'Sering dan baru didengar' },
  { key: 'spr', label: 'Terkait sesi terakhir' },
  { key: 'p', label: 'Cocok dengan selera' },
]

function SelectedSong() {
  const { data, current, lookup, scoreOf } = usePlayer()
  const row = scoreOf(current)
  const maxOf = (key) => Math.max(...data.playlist.map((r) => r[key]), row?.[key] ?? 0)
  return (
    <section className="selected" aria-label="Lagu terpilih">
      <Fingerprint fp={lookup(current)?.fp} className="selected-cover" />
      <SongText track={current} note={row && (row.heard ? 'Pernah didengar' : 'Lagu baru')} />
      <div className="card">
        <h2>Skor lagu ini</h2>
        {row ? (
          <>
            <dl className="bars">
              <BarRow label="Skor total" value={row.score} max={maxOf('score')} text={num(row.score)} tone="is-accent" strong />
              {PARTS.map((p) => (
                <BarRow key={p.key} label={p.label} value={row[p.key]} max={maxOf(p.key)} text={num(row[p.key])} tone={`is-${p.key}`} />
              ))}
            </dl>
            <p className="fine">Batang penuh berarti nilai tertinggi di playlist ini untuk baris itu.</p>
          </>
        ) : (
          <p>Lagu ini tidak masuk rekomendasi teratas, jadi skornya tidak ditampilkan.</p>
        )}
      </div>
    </section>
  )
}

function ThisResult() {
  const { stats, playlist } = usePlayer().data
  const heard = playlist.filter((r) => r.heard).length
  const n = playlist.length
  return (
    <section className="card" aria-labelledby="result-title">
      <h2 id="result-title">Hasil untuk sesi ini</h2>
      <p className="big-stat">
        <strong>{stats.hits_top_k} dari {stats.k}</strong> lagu teratas benar-benar didengar user di sesi asli.
      </p>
      <dl className="bars">
        <BarRow label="Recall" value={stats.recall ?? 0} max={100} text={stats.recall === null ? 'tidak ada' : `${num(stats.recall, 1)}%`} tone="is-accent" />
        <BarRow label="NDCG" value={stats.ndcg ?? 0} max={100} text={stats.ndcg === null ? 'tidak ada' : `${num(stats.ndcg, 1)}%`} tone="is-accent" />
        <BarRow label="Pernah didengar" value={heard} max={n} text={`${integer(heard)} dari ${n}`} />
        <BarRow label="Lagu baru" value={n - heard} max={n} text={`${integer(n - heard)} dari ${n}`} />
      </dl>
      <p className="fine">Recall dan NDCG dihitung dari {stats.k} lagu teratas. Sesi asli berisi {stats.n_truth} lagu.</p>
    </section>
  )
}

export default function SidePanel() {
  const { data } = usePlayer()
  return (
    <>
      <SelectedSong />
      <ThisResult />
      <ModelStats modelName={data.model_name} />
    </>
  )
}
