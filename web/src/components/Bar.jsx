/** Horizontal bar. The number next to it carries the value, so the bar itself is decorative for screen readers. */
export function Bar({ value, max, tone = '' }) {
  const pct = max > 0 ? Math.max(0, Math.min(1, value / max)) * 100 : 0
  return (
    <span className="bar" aria-hidden="true">
      <span className={`bar-fill ${tone}`} style={{ width: `${pct}%` }} />
    </span>
  )
}

export function BarRow({ label, value, text, max, tone, strong }) {
  return (
    <div className={`bar-row ${strong ? 'is-strong' : ''}`}>
      <dt>{label}</dt>
      <dd>{text}</dd>
      <Bar value={value} max={max} tone={tone} />
    </div>
  )
}
