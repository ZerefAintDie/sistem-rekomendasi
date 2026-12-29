import { useState } from 'react'
import { useApi } from '../lib/useApi.js'
import { num } from '../lib/format.js'
import { BarRow } from './Bar.jsx'

const METRICS = [
  { key: 'ndcg', label: 'NDCG, semua lagu', help: 'Makin tinggi, makin banyak tebakan benar yang ada di urutan atas.' },
  { key: 'ndcg_exp', label: 'NDCG, lagu baru saja', help: 'Seberapa baik model menebak lagu yang tidak ada di riwayat latih user.' },
  { key: 'recall', label: 'Recall, semua lagu', help: 'Berapa persen lagu di sesi asli yang berhasil ditebak.' },
  { key: 'recall_exp', label: 'Recall, lagu baru saja', help: 'Berapa persen lagu di luar riwayat latih user yang berhasil ditebak.' },
]

export default function ModelStats({ modelName }) {
  const { data, error, loading, retry } = useApi('/api/model-stats')
  const [key, setKey] = useState('ndcg')
  const metric = METRICS.find((m) => m.key === key)
  const rows = (data?.models ?? [])
    .filter((m) => !m.model.includes('skor resmi') && m[key] !== null && m[key] !== undefined)
    .sort((a, b) => b[key] - a[key])
  const max = Math.max(...rows.map((m) => m[key]), 0)

  return (
    <section className="card" aria-labelledby="model-stats-title">
      <h2 id="model-stats-title">Perbandingan model</h2>
      {loading && <p role="status">Memuat hasil evaluasi.</p>}
      {error && (
        <div role="alert">
          <p>{error.message}</p>
          <button type="button" className="btn" onClick={retry}>Coba lagi</button>
        </div>
      )}
      {data && (
        <>
          <label className="field-label" htmlFor="metric">Metrik</label>
          <select id="metric" value={key} onChange={(e) => setKey(e.target.value)}>
            {METRICS.map((m) => <option key={m.key} value={m.key}>{m.label}</option>)}
          </select>
          <p className="fine">{metric.help}</p>
          <dl className="bars">
            {rows.map((m) => (
              <BarRow key={m.model} label={m.model} value={m[key]} max={max} text={`${num(m[key])}%`}
                strong={m.model === modelName} tone={m.model === modelName ? 'is-accent' : ''} />
            ))}
          </dl>
          <p className="fine">Rata-rata seluruh sesi uji pada sampel data, 10 lagu teratas. Yang dipakai aplikasi ini: {modelName}.</p>
        </>
      )}
    </section>
  )
}
