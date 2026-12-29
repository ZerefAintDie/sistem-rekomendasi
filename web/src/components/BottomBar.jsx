import { usePlayer } from '../lib/player.js'
import { num } from '../lib/format.js'
import { Bar } from './Bar.jsx'
import { Fingerprint } from './Fingerprint.jsx'
import Icon from './Icon.jsx'
import SongText from './SongText.jsx'

export default function BottomBar({ onOpenPanel }) {
  const { data, current, lookup, scoreOf, queue, step } = usePlayer()
  const row = scoreOf(current)
  const at = queue.tracks.indexOf(current)
  return (
    <section className="bottom" aria-label="Lagu terpilih dan navigasi">
      <div className="bottom-song">
        <Fingerprint fp={lookup(current)?.fp} />
        <SongText track={current} />
      </div>
      <div className="bottom-mid">
        <div className="bottom-ctrl">
          <button type="button" className="icon-btn" aria-label="Lagu sebelumnya" disabled={at <= 0} onClick={() => step(-1)}>
            <Icon name="previous" filled />
          </button>
          <span className="bottom-pos" aria-live="polite">{at + 1} dari {queue.tracks.length}<span className="bottom-queue"> · {queue.name}</span></span>
          <button type="button" className="icon-btn" aria-label="Lagu berikutnya" disabled={at >= queue.tracks.length - 1} onClick={() => step(1)}>
            <Icon name="next" filled />
          </button>
        </div>
        <div className="bottom-score">
          <span>Skor</span>
          <Bar value={row?.score ?? 0} max={data.playlist[0].score} tone="is-accent" />
          <span>{row ? num(row.score) : 'tidak ada'}</span>
        </div>
      </div>
      <button type="button" className="btn bottom-stats" onClick={onOpenPanel}><Icon name="stats" size={18} />Statistik</button>
    </section>
  )
}
