import { usePlayer } from '../lib/player.js'
import { num } from '../lib/format.js'
import { Bar } from './Bar.jsx'
import { Fingerprint } from './Fingerprint.jsx'
import Icon from './Icon.jsx'
import SongText from './SongText.jsx'

/** rows: [{ track, rank?, score?, heard?, hit? }]. queue: songs that previous/next step through. */
export default function TrackTable({ rows, queue, queueName, scored = false }) {
  const { lookup, current, select, data } = usePlayer()
  const max = data.playlist[0].score
  return (
    <ol className={`tracks ${scored ? 'is-scored' : ''}`}>
      <li className="tracks-head" aria-hidden="true">
        <span>#</span><span>Judul</span>
        {scored && <><span>Riwayat</span><span>Skor</span><span>Sesi asli</span></>}
      </li>
      {rows.map((r, i) => {
        const active = current === r.track
        return (
          <li key={`${r.track}-${i}`}>
            <button type="button" className={`track ${active ? 'is-active' : ''}`} aria-pressed={active}
              onClick={() => select(r.track, queue, queueName)}>
              <span className="track-n">{r.rank ?? i + 1}</span>
              <span className="track-song">
                <Fingerprint fp={lookup(r.track)?.fp} />
                <SongText track={r.track} />
              </span>
              {scored && (
                <>
                  <span className={`track-kind ${r.heard ? '' : 'is-new'}`}>{r.heard ? 'Pernah didengar' : 'Baru'}</span>
                  <span className="track-score">
                    <Bar value={r.score} max={max} />
                    <span><span className="sr-only">Skor </span>{num(r.score)}</span>
                  </span>
                  <span className="track-hit">{r.hit && <><Icon name="check" size={18} />Cocok</>}</span>
                </>
              )}
            </button>
          </li>
        )
      })}
    </ol>
  )
}
