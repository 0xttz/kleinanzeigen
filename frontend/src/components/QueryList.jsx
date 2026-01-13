import { useState } from 'react'
import './QueryList.css'

export default function QueryList({
  queries,
  onEdit,
  onDelete,
  onStart,
  onPause,
  onStop,
  onSelect
}) {
  const [expandedId, setExpandedId] = useState(null)

  const getStatusBadge = (status) => {
    const badges = {
      active: 'badge-success',
      paused: 'badge-warning',
      stopped: 'badge-error'
    }
    return `badge ${badges[status] || 'badge-info'}`
  }

  const toggleExpand = (id) => {
    setExpandedId(expandedId === id ? null : id)
  }

  if (queries.length === 0) {
    return (
      <div className="empty-state">
        <h3>Keine Queries vorhanden</h3>
        <p>Erstelle deine erste Query um zu starten</p>
      </div>
    )
  }

  return (
    <div className="query-list">
      {queries.map((query) => (
        <div key={query.id} className="query-item">
          <div className="query-header" onClick={() => toggleExpand(query.id)}>
            <div className="query-title">
              <h3>{query.keywords}</h3>
              <span className={getStatusBadge(query.status)}>{query.status}</span>
            </div>
            <div className="query-meta">
              {query.location && <span>📍 {query.location}</span>}
              {query.price_min && <span>💰 {query.price_min}€+</span>}
              {query.price_max && <span>💰 bis {query.price_max}€</span>}
              <span>🎯 {query.lowball_percentage}% Lowball</span>
            </div>
          </div>

          {expandedId === query.id && (
            <div className="query-details">
              <div className="detail-grid">
                <div>
                  <strong>Suchbegriffe:</strong> {query.keywords}
                </div>
                {query.location && (
                  <div>
                    <strong>Ort:</strong> {query.location} ({query.radius}km)
                  </div>
                )}
                {query.category && (
                  <div>
                    <strong>Kategorie:</strong> {query.category}
                  </div>
                )}
                {(query.price_min || query.price_max) && (
                  <div>
                    <strong>Preisrange:</strong>{' '}
                    {query.price_min || 0}€ - {query.price_max || '∞'}€
                  </div>
                )}
                <div>
                  <strong>Lowball:</strong> {query.lowball_percentage}%
                </div>
                {query.custom_message_template && (
                  <div className="full-width">
                    <strong>Custom Template:</strong>
                    <pre>{query.custom_message_template}</pre>
                  </div>
                )}
              </div>

              <div className="query-actions">
                <button
                  className="btn-primary"
                  onClick={() => onSelect(query)}
                >
                  Listings anzeigen
                </button>

                {query.status === 'active' ? (
                  <>
                    <button
                      className="btn-warning"
                      onClick={() => onPause(query.id)}
                    >
                      Pausieren
                    </button>
                    <button
                      className="btn-danger"
                      onClick={() => onStop(query.id)}
                    >
                      Stoppen
                    </button>
                  </>
                ) : (
                  <button
                    className="btn-success"
                    onClick={() => onStart(query.id)}
                  >
                    Starten
                  </button>
                )}

                <button
                  className="btn-danger"
                  onClick={() => onDelete(query.id)}
                >
                  Löschen
                </button>
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
