import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { usePlayer } from '../lib/player.js'
import { BACKEND } from '../lib/api.js'
import { initials } from '../lib/format.js'

export default function UserMenu() {
  const { data, showNames, setShowNames } = usePlayer()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const root = useRef(null)
  const button = useRef(null)
  const { user, target } = data
  const name = (showNames && user.name) || `User ${user.id}`

  useEffect(() => {
    if (!open) return undefined
    const onDown = (e) => { if (!root.current.contains(e.target)) setOpen(false) }
    const onKey = (e) => {
      if (e.key === 'Escape') {
        setOpen(false)
        button.current.focus()
      }
    }
    document.addEventListener('pointerdown', onDown)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('pointerdown', onDown)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])

  return (
    <div className="user-menu" ref={root} onBlur={(e) => { if (e.relatedTarget && !root.current.contains(e.relatedTarget)) setOpen(false) }}>
      <button ref={button} type="button" className="avatar" aria-expanded={open} aria-label={`Akun ${name}`} onClick={() => setOpen(!open)}>
        {showNames && user.name ? initials(user.name) : 'U'}
      </button>
      {open && (
        <div className="menu">
          <p className="menu-who"><strong>{name}</strong><span>ID {user.id}, sesi {target.session_id}</span></p>
          <label className="menu-item">
            <input type="checkbox" checked={showNames} onChange={(e) => setShowNames(e.target.checked)} />
            Tampilkan nama samaran
          </label>
          <a className="menu-item" href={`${BACKEND}/trace/${user.id}/${target.session_id}`} target="_blank" rel="noreferrer">
            Lihat proses perhitungan (tab baru)
          </a>
          <button type="button" className="menu-item" onClick={() => navigate('/')}>Ganti user atau sesi</button>
        </div>
      )}
    </div>
  )
}
