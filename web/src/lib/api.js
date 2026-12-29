export const BACKEND = import.meta.env.VITE_BACKEND || 'http://127.0.0.1:8000'

export class ApiError extends Error {
  constructor(message, { status = 0, state = '' } = {}) {
    super(message)
    this.status = status
    this.state = state
  }
}

const OFFLINE = 'Backend tidak bisa dihubungi. Jalankan "python scripts/run_app.py" di folder project, lalu coba lagi.'

export async function getJson(path, signal) {
  let res
  try {
    res = await fetch(path, { signal })
  } catch (err) {
    if (err.name === 'AbortError') throw err
    throw new ApiError(OFFLINE)
  }
  let body
  try {
    body = await res.json()
  } catch (err) {
    if (err.name === 'AbortError') throw err
    // The Vite proxy answers without JSON when nothing listens on the backend port.
    throw new ApiError(OFFLINE, { status: res.status })
  }
  if (!res.ok) throw new ApiError(body.error || `Permintaan gagal (${res.status}).`, { status: res.status, state: body.state })
  return body
}
