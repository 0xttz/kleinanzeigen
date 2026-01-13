import { useState, useEffect } from 'react'
import './ListingsView.css'

const API_URL = 'http://localhost:8000'

export default function ListingsView({ query, onBack }) {
  const [listings, setListings] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(false)
  const [selectedListing, setSelectedListing] = useState(null)
  const [generatedMessage, setGeneratedMessage] = useState(null)

  useEffect(() => {
    fetchListings()
    fetchStats()
  }, [query.id])

  const fetchListings = async () => {
    try {
      const response = await fetch(`${API_URL}/queries/${query.id}/listings`)
      const data = await response.json()
      setListings(data)
    } catch (error) {
      console.error('Error fetching listings:', error)
    }
  }

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_URL}/queries/${query.id}/stats`)
      const data = await response.json()
      setStats(data)
    } catch (error) {
      console.error('Error fetching stats:', error)
    }
  }

  const manualSearch = async () => {
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/queries/${query.id}/manual-search`, {
        method: 'POST'
      })
      const data = await response.json()
      alert(`Gefunden: ${data.new_listings} neue Listings`)
      fetchListings()
      fetchStats()
    } catch (error) {
      console.error('Error searching:', error)
      alert('Fehler beim Suchen')
    } finally {
      setLoading(false)
    }
  }

  const contactListing = async (listing) => {
    setLoading(true)
    setSelectedListing(listing)
    try {
      const response = await fetch(`${API_URL}/listings/${listing.id}/contact?query_id=${query.id}`, {
        method: 'POST'
      })
      const data = await response.json()
      setGeneratedMessage(data)
      fetchListings()
      fetchStats()
    } catch (error) {
      console.error('Error contacting:', error)
      alert('Fehler beim Kontaktieren')
    } finally {
      setLoading(false)
    }
  }

  const calculateOffer = (price) => {
    if (!price) return null
    return (price * (query.lowball_percentage / 100)).toFixed(2)
  }

  return (
    <div className="listings-view">
      <div className="listings-header">
        <button className="btn-secondary" onClick={onBack}>
          ← Zurück
        </button>
        <h2>{query.keywords}</h2>
        <button className="btn-primary" onClick={manualSearch} disabled={loading}>
          {loading ? <span className="loading"></span> : '🔍 Jetzt suchen'}
        </button>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.total_listings_found || 0}</div>
            <div className="stat-label">Listings gefunden</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.total_contacted || 0}</div>
            <div className="stat-label">Kontaktiert</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.total_responses || 0}</div>
            <div className="stat-label">Antworten</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">
              {stats.success_rate ? `${stats.success_rate.toFixed(1)}%` : '0%'}
            </div>
            <div className="stat-label">Erfolgsrate</div>
          </div>
        </div>
      )}

      {listings.length === 0 ? (
        <div className="empty-state">
          <h3>Keine Listings gefunden</h3>
          <p>Klicke auf "Jetzt suchen" um nach Listings zu suchen</p>
        </div>
      ) : (
        <div className="listings-grid">
          {listings.map((listing) => {
            const offerPrice = calculateOffer(listing.price)
            return (
              <div key={listing.id} className="listing-card">
                {listing.images.length > 0 && (
                  <div className="listing-image">
                    <img src={listing.images[0]} alt={listing.title} />
                  </div>
                )}

                <div className="listing-content">
                  <h3 className="listing-title">{listing.title}</h3>

                  <div className="listing-meta">
                    {listing.price && (
                      <div className="listing-price">
                        <span className="original-price">{listing.price}€</span>
                        {offerPrice && (
                          <span className="offer-price">→ {offerPrice}€</span>
                        )}
                      </div>
                    )}
                    {listing.location && (
                      <div className="listing-location">📍 {listing.location}</div>
                    )}
                  </div>

                  {listing.description && (
                    <p className="listing-description">{listing.description}</p>
                  )}

                  <div className="listing-actions">
                    <a
                      href={listing.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn-secondary"
                    >
                      Anzeige öffnen
                    </a>
                    {!listing.contacted ? (
                      <button
                        className="btn-primary"
                        onClick={() => contactListing(listing)}
                        disabled={loading}
                      >
                        Kontaktieren
                      </button>
                    ) : (
                      <button className="btn-success" disabled>
                        ✓ Kontaktiert
                      </button>
                    )}
                  </div>

                  {listing.contacted && listing.contact_sent_at && (
                    <div className="listing-footer">
                      Kontaktiert am{' '}
                      {new Date(listing.contact_sent_at).toLocaleString('de-DE')}
                    </div>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      {generatedMessage && (
        <div className="modal-overlay" onClick={() => setGeneratedMessage(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>Nachricht generiert!</h2>
            <div className="message-preview">
              <h3>An: {selectedListing?.title}</h3>
              {generatedMessage.offer_price && (
                <p className="offer-display">
                  Angebot: <strong>{generatedMessage.offer_price}€</strong>
                </p>
              )}
              <div className="message-text">{generatedMessage.message}</div>
            </div>
            <p className="modal-note">
              ⚠️ Diese Nachricht wurde simuliert. In der Production würde sie jetzt
              gesendet werden.
            </p>
            <button
              className="btn-primary"
              onClick={() => setGeneratedMessage(null)}
            >
              Schließen
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
