export function Loading({ title, children }) {
  return (
    <div className="state" role="status">
      <span className="spinner" aria-hidden="true" />
      <h1>{title}</h1>
      {children && <p>{children}</p>}
    </div>
  )
}

export function ErrorState({ title, error, onRetry, children }) {
  return (
    <div className="state" role="alert">
      <h1>{title}</h1>
      <p>{error.message}</p>
      <div className="state-actions">
        {onRetry && <button type="button" className="btn btn-primary" onClick={onRetry}>Coba lagi</button>}
        {children}
      </div>
    </div>
  )
}
