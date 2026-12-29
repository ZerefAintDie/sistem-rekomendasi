import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate, useNavigationType, useParams, useSearchParams } from 'react-router-dom'
import { PlayerContext } from '../lib/player.js'
import { useApi } from '../lib/useApi.js'
import { dateTime } from '../lib/format.js'
import BottomBar from './BottomBar.jsx'
import { Mosaic } from './Fingerprint.jsx'
import Icon from './Icon.jsx'
import ScoreStrips from './ScoreStrips.jsx'
import SidePanel from './SidePanel.jsx'
import { ErrorState, Loading } from './State.jsx'
import UserMenu from './UserMenu.jsx'

const NAMES_KEY = 'reacta-show-names'
const RAIL_SESSIONS = 8

function readShowNames() {
  try { return localStorage.getItem(NAMES_KEY) !== 'off' } catch { return true }
}

/** Runs the model for the user and session in the URL, then shows the app around the result. */
export default function Shell() {
  const { user, sesi } = useParams()
  const { data, error, retry } = useApi(`/api/player/${user}/${sesi}`)
  if (error) {
    return (
      <main className="full">
        <ErrorState title="Rekomendasi belum bisa ditampilkan" error={error} onRetry={retry}>
          <Link className="btn" to="/">Pilih user lain</Link>
        </ErrorState>
      </main>
    )
  }
  if (!data) {
    return (
      <main className="full">
        <Loading title="Menghitung rekomendasi">Model REACTA memberi skor ke setiap lagu di katalog untuk user {user}.</Loading>
      </main>
    )
  }
  return <Player key={`${user}/${sesi}`} data={data} />
}

function SearchBox({ base }) {
  const navigate = useNavigate()
  const location = useLocation()
  const [params] = useSearchParams()
  const navType = useNavigationType()
  const onSearch = location.pathname === `${base}/cari`
  const urlQuery = onSearch ? params.get('q') ?? '' : ''
  // The router updates the URL a moment later, so typing goes to local state first.
  const [text, setText] = useState(urlQuery)
  useEffect(() => {
    // Follow the URL only when something other than typing changed it: back, forward, or leaving the search page.
    if (navType === 'POP' || !onSearch) setText(urlQuery)
  }, [navType, onSearch, urlQuery, location.key])
  const change = (value) => {
    setText(value)
    navigate(value ? `${base}/cari?q=${encodeURIComponent(value)}` : base, { replace: onSearch })
  }
  return (
    <div className="search" role="search">
      <Icon name="search" />
      <input type="search" value={text} onChange={(e) => change(e.target.value)}
        placeholder="Cari judul atau ID lagu" aria-label="Cari judul atau ID lagu" />
    </div>
  )
}

function Player({ data }) {
  const navigate = useNavigate()
  const location = useLocation()
  const base = `/u/${data.user.id}/${data.target.session_id}`
  const [showNames, setShowNamesState] = useState(readShowNames)
  const [queue, setQueue] = useState({ name: 'Discover Weekly', tracks: data.playlist.map((r) => r.track) })
  const [current, setCurrent] = useState(data.playlist[0].track)
  const main = useRef(null)
  const dialog = useRef(null)

  const scores = useMemo(() => new Map([...data.new_songs, ...data.playlist].map((r) => [r.track, r])), [data])
  const lookup = useCallback((t) => data.tracks[t], [data])

  useEffect(() => { main.current?.scrollTo(0, 0) }, [location.pathname])

  const value = {
    data, base, lookup, showNames, current, queue,
    scoreOf: (t) => scores.get(t),
    setShowNames: (on) => {
      setShowNamesState(on)
      try { localStorage.setItem(NAMES_KEY, on ? 'on' : 'off') } catch { /* private mode: setting lasts for this visit */ }
    },
    select: (track, tracks, name) => {
      setCurrent(track)
      setQueue({ name, tracks: [...new Set(tracks)] })
    },
    step: (d) => setCurrent((t) => queue.tracks[queue.tracks.indexOf(t) + d] ?? t),
  }

  return (
    <PlayerContext.Provider value={value}>
      <a className="skip" href="#isi" onClick={(e) => { e.preventDefault(); main.current.focus() }}>Lewati ke isi</a>
      <div className="shell">
        <header className="top">
          <div className="top-left">
            <Link className="brand" to={base}>REACTA</Link>
            <button type="button" className="icon-btn hide-s" aria-label="Kembali" onClick={() => navigate(-1)}><Icon name="back" /></button>
            <button type="button" className="icon-btn hide-s" aria-label="Maju" onClick={() => navigate(1)}><Icon name="forward" /></button>
          </div>
          <div className="top-mid">
            <NavLink end className="icon-btn home-btn" to={base} aria-label="Beranda"><Icon name="home" /></NavLink>
            <SearchBox base={base} />
          </div>
          <UserMenu />
        </header>

        <nav className="rail" aria-label="Playlist dan sesi">
          <NavLink to={`${base}/discover`} aria-label="Discover Weekly" title="Discover Weekly">
            <ScoreStrips rows={data.playlist.slice(0, 5)} lookup={lookup} />
          </NavLink>
          {data.sessions.slice(0, RAIL_SESSIONS).map((s) => (
            <NavLink key={s.session_id} to={`${base}/sesi/${s.session_id}`}
              aria-label={`Sesi ${dateTime(s.time)}`} title={`Sesi ${dateTime(s.time)}`}>
              <Mosaic tracks={s.tracks} lookup={lookup} />
            </NavLink>
          ))}
        </nav>

        <main id="isi" ref={main} tabIndex={-1}><Outlet /></main>
        <aside className="panel" aria-label="Statistik"><SidePanel /></aside>
        <BottomBar onOpenPanel={() => dialog.current.showModal()} />
      </div>

      {/* Same panel for narrow screens, where the right column does not fit. */}
      <dialog ref={dialog} className="sheet" aria-label="Statistik"
        onClick={(e) => { if (e.target === dialog.current) dialog.current.close() }}>
        <div className="sheet-in">
          <button type="button" className="btn sheet-close" onClick={() => dialog.current.close()}><Icon name="close" size={18} />Tutup</button>
          <SidePanel />
        </div>
      </dialog>
    </PlayerContext.Provider>
  )
}
