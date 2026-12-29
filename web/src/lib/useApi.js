import { useCallback, useEffect, useState } from 'react'
import { getJson } from './api.js'

const LOADING_RETRY_MS = 1500

/** Fetch a JSON path. path = null means "nothing to load". Retries by itself while the backend loads the model. */
export function useApi(path) {
  const [result, setResult] = useState({ path: null, data: null, error: null })
  const [attempt, setAttempt] = useState(0)
  const retry = useCallback(() => {
    setResult({ path: null, data: null, error: null })
    setAttempt((n) => n + 1)
  }, [])

  useEffect(() => {
    if (!path) return undefined
    const ctrl = new AbortController()
    let timer
    const load = () =>
      getJson(path, ctrl.signal)
        .then((data) => setResult({ path, data, error: null }))
        .catch((error) => {
          if (error.name === 'AbortError') return
          if (error.state === 'loading') timer = setTimeout(load, LOADING_RETRY_MS)
          else setResult({ path, data: null, error })
        })
    load()
    return () => {
      ctrl.abort()
      clearTimeout(timer)
    }
  }, [path, attempt])

  const current = result.path === path
  return {
    data: current ? result.data : null,
    error: current ? result.error : null,
    loading: Boolean(path) && !current,
    retry,
  }
}
