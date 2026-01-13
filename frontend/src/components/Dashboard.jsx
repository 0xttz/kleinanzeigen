import { useState, useEffect } from 'react'
import './Dashboard.css'

const API_URL = 'http://localhost:8000'

export default function Dashboard({ queries, onSelectQuery }) {
  const [stats, setStats] = useState({})
  const [contactAttempts, setContactAttempts] = useState([])

  useEffect(() => {
    fetchAllStats()
    fetchContactAttempts()
  }, [queries])

  const fetchAllStats = async () => {
    const statsData = {}
    for (const query of queries) {
      try {
        const response = await fetch(`${API_URL}/queries/${query.id}/stats`)
        statsData[query.id] = await response.json()
      } catch (error) {
        console.error(`Error fetching stats for ${query.id}:`, error)
      }
    }
    setStats(statsData)
  }

  const fetchContactAttempts = async () => {
    try {
      const response = await fetch(`${API_URL}/contact-attempts`)
      const data = await response.json()
      setContactAttempts(data)
    } catch (error) {
      console.error('Error fetching contact attempts:', error)
    }
  }

  const totalListings = Object.values(stats).reduce(
    (sum, s) => sum + (s.total_listings_found || 0),
    0
  )
  const totalContacted = Object.values(stats).reduce(
    (sum, s) => sum + (s.total_contacted || 0),
    0
  )
  const activeQueries = queries.filter((q) => q.status === 'active').length

  return (
    <div className="dashboard">
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{queries.length}</div>
          <div className="stat-label">Total Queries</div>
        </div>

        <div className="stat-card">
          <div className="stat-value" style={{ color: '#4ade80' }}>
            {activeQueries}
          </div>
          <div className="stat-label">Aktive Queries</div>
        </div>

        <div className="stat-card">
          <div className="stat-value">{totalListings}</div>
          <div className="stat-label">Gefundene Listings</div>
        </div>

        <div className="stat-card">
          <div className="stat-value" style={{ color: '#fbbf24' }}>
            {totalContacted}
          </div>
          <div className="stat-label">Kontaktiert</div>
        </div>
      </div>

      <div className="dashboard-grid">
        <div className="card">
          <h2 className="card-header">Aktive Queries</h2>
          {queries.length === 0 ? (
            <div className="empty-state">
              <p>Keine Queries vorhanden</p>
            </div>
          ) : (
            <div className="query-cards">
              {queries.map((query) => {
                const queryStat = stats[query.id] || {}
                return (
                  <div
                    key={query.id}
                    className="query-card"
                    onClick={() => onSelectQuery(query)}
                  >
                    <div className="query-card-header">
                      <h3>{query.keywords}</h3>
                      <span
                        className={`badge ${
                          query.status === 'active'
                            ? 'badge-success'
                            : query.status === 'paused'
                            ? 'badge-warning'
                            : 'badge-error'
                        }`}
                      >
                        {query.status}
                      </span>
                    </div>

                    <div className="query-card-stats">
                      <div className="query-card-stat">
                        <span className="stat-number">
                          {queryStat.total_listings_found || 0}
                        </span>
                        <span className="stat-text">Listings</span>
                      </div>
                      <div className="query-card-stat">
                        <span className="stat-number">
                          {queryStat.total_contacted || 0}
                        </span>
                        <span className="stat-text">Kontaktiert</span>
                      </div>
                      <div className="query-card-stat">
                        <span className="stat-number">{query.lowball_percentage}%</span>
                        <span className="stat-text">Lowball</span>
                      </div>
                    </div>

                    {queryStat.last_checked && (
                      <div className="query-card-footer">
                        Zuletzt geprüft:{' '}
                        {new Date(queryStat.last_checked).toLocaleTimeString('de-DE')}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="card-header">Letzte Kontakte</h2>
          {contactAttempts.length === 0 ? (
            <div className="empty-state">
              <p>Noch keine Kontaktversuche</p>
            </div>
          ) : (
            <div className="contact-list">
              {contactAttempts.slice(-10).reverse().map((attempt, idx) => (
                <div key={idx} className="contact-item">
                  <div className="contact-header">
                    <span className="contact-id">Listing #{attempt.listing_id.slice(0, 8)}</span>
                    {attempt.offer_price && (
                      <span className="contact-offer">{attempt.offer_price}€</span>
                    )}
                  </div>
                  <div className="contact-message">{attempt.message}</div>
                  <div className="contact-footer">
                    <span className={`badge badge-${attempt.status === 'sent' ? 'info' : 'success'}`}>
                      {attempt.status}
                    </span>
                    <span className="contact-time">
                      {new Date(attempt.sent_at).toLocaleString('de-DE')}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
