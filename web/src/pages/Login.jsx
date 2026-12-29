import { useDeferredValue, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApi } from '../lib/useApi.js'
import { dateTime, integer } from '../lib/format.js'

// Demo pair from README.md section 5: a session where many recommended songs match.
const EXAMPLE = { user: 422, session: 287 }

function ListError({ error, retry }) {
  return (
    <div className="pick-note" role="alert">
      <p>{error.message}</p>
      <button type="button" className="btn" onClick={retry}>Coba lagi</button>
    </div>
  )
}

export default function Login() {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [user, setUser] = useState(null)       // { user_id, name }
  const [session, setSession] = useState(null)
  const [problem, setProblem] = useState('')
  const q = useDeferredValue(query.trim())
  const users = useApi(`/api/users?q=${encodeURIComponent(q)}`)
  const targets = useApi(user ? `/api/users/${user.user_id}/targets` : null)

  useEffect(() => { document.title = 'Masuk | REACTA' }, [])

  const pickUser = (u) => {
    setUser(u)
    setSession(null)
    setProblem('')
  }
  const submit = (e) => {
    e.preventDefault()
    if (!user) setProblem('Pilih user dulu.')
    else if (!session) setProblem('Pilih sesi untuk user ini dulu.')
    else navigate(`/u/${user.user_id}/${session}`)
  }

  return (
    <main className="login">
      <form className="login-box" onSubmit={submit}>
        <header>
          <p className="brand">REACTA</p>
          <h1>Masuk sebagai pendengar</h1>
          <p>Pilih user dan sesi yang mau ditebak. Model hanya memakai riwayat sebelum sesi itu.</p>
        </header>

        <fieldset className="pick">
          <legend>User</legend>
          <input type="search" value={query} onChange={(e) => setQuery(e.target.value)}
            placeholder="Cari nama atau ID" aria-label="Cari nama atau ID user" />
          <div className="pick-list" aria-busy={users.loading}>
            {users.loading && <p className="pick-note" role="status">Memuat daftar user.</p>}
            {users.error && <ListError {...users} />}
            {users.data?.users.length === 0 && <p className="pick-note">Tidak ada user yang cocok dengan &quot;{q}&quot;. Coba ID atau nama lain.</p>}
            {users.data?.users.map((u) => (
              <label key={u.user_id} className="pick-row">
                <input type="radio" name="user" checked={user?.user_id === u.user_id} onChange={() => pickUser(u)} />
                <span className="song-text">
                  <span className="song-title">{u.name || `User ${u.user_id}`}</span>
                  <span className="song-sub">ID {u.user_id} · {integer(u.n_sessions)} sesi</span>
                </span>
              </label>
            ))}
          </div>
          {users.data && users.data.total > users.data.users.length && (
            <p className="fine">Menampilkan {integer(users.data.users.length)} dari {integer(users.data.total)} user. Pakai pencarian untuk yang lain.</p>
          )}
        </fieldset>

        <fieldset className="pick">
          <legend>Sesi{user ? ` milik ${user.name || `user ${user.user_id}`}` : ''}</legend>
          <div className="pick-list" aria-busy={targets.loading}>
            {!user && <p className="pick-note">Daftar sesi muncul setelah kamu memilih user.</p>}
            {targets.loading && <p className="pick-note" role="status">Memuat daftar sesi.</p>}
            {targets.error && <ListError {...targets} />}
            {targets.data?.targets.length === 0 && <p className="pick-note">User ini tidak punya sesi uji. Pilih user lain.</p>}
            {targets.data?.targets.slice().reverse().map((t) => (
              <label key={t.session_id} className="pick-row">
                <input type="radio" name="session" checked={session === t.session_id}
                  onChange={() => { setSession(t.session_id); setProblem('') }} />
                <span className="song-text">
                  <span className="song-title">{dateTime(t.time)}</span>
                  <span className="song-sub">Sesi {t.session_id}</span>
                </span>
              </label>
            ))}
          </div>
        </fieldset>

        <footer>
          <p className="problem" role="alert">{problem}</p>
          <button type="submit" className="btn btn-primary btn-login">Login</button>
          <button type="button" className="btn-text" onClick={() => navigate(`/u/${EXAMPLE.user}/${EXAMPLE.session}`)}>
            Pakai contoh yang tebakannya bagus: user {EXAMPLE.user}, sesi {EXAMPLE.session}
          </button>
          <p className="fine">Nama user dan judul lagu adalah nama samaran. ID berasal dari dataset Deezer.</p>
        </footer>
      </form>
    </main>
  )
}
