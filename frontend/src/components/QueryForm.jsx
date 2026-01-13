import { useState } from 'react'

export default function QueryForm({ onSubmit, initialData = null, loading = false }) {
  const [formData, setFormData] = useState(initialData || {
    keywords: '',
    location: '',
    radius: 50,
    category: '',
    price_min: '',
    price_max: '',
    lowball_percentage: 50,
    custom_message_template: ''
  })

  const handleChange = (e) => {
    const { name, value, type } = e.target
    setFormData({
      ...formData,
      [name]: type === 'number' ? (value === '' ? '' : parseFloat(value)) : value
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    // Clean up empty values
    const cleanData = Object.fromEntries(
      Object.entries(formData).filter(([_, v]) => v !== '' && v !== null)
    )

    await onSubmit(cleanData)

    // Reset form if it's a create form
    if (!initialData) {
      setFormData({
        keywords: '',
        location: '',
        radius: 50,
        category: '',
        price_min: '',
        price_max: '',
        lowball_percentage: 50,
        custom_message_template: ''
      })
    }
  }

  return (
    <form onSubmit={handleSubmit} className="form-grid">
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="keywords">Suchbegriffe *</label>
          <input
            type="text"
            id="keywords"
            name="keywords"
            value={formData.keywords}
            onChange={handleChange}
            required
            placeholder="z.B. iPhone 13 Pro"
          />
        </div>

        <div className="form-group">
          <label htmlFor="location">Ort</label>
          <input
            type="text"
            id="location"
            name="location"
            value={formData.location}
            onChange={handleChange}
            placeholder="z.B. Berlin"
          />
        </div>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="radius">Umkreis (km)</label>
          <input
            type="number"
            id="radius"
            name="radius"
            value={formData.radius}
            onChange={handleChange}
            min="0"
            max="500"
          />
        </div>

        <div className="form-group">
          <label htmlFor="category">Kategorie ID (optional)</label>
          <input
            type="text"
            id="category"
            name="category"
            value={formData.category}
            onChange={handleChange}
            placeholder="z.B. 161"
          />
        </div>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="price_min">Min. Preis (€)</label>
          <input
            type="number"
            id="price_min"
            name="price_min"
            value={formData.price_min}
            onChange={handleChange}
            min="0"
            step="0.01"
            placeholder="0.00"
          />
        </div>

        <div className="form-group">
          <label htmlFor="price_max">Max. Preis (€)</label>
          <input
            type="number"
            id="price_max"
            name="price_max"
            value={formData.price_max}
            onChange={handleChange}
            min="0"
            step="0.01"
            placeholder="999.99"
          />
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="lowball_percentage">
          Lowball Prozent: {formData.lowball_percentage}%
        </label>
        <input
          type="range"
          id="lowball_percentage"
          name="lowball_percentage"
          value={formData.lowball_percentage}
          onChange={handleChange}
          min="10"
          max="90"
          step="5"
          style={{ width: '100%' }}
        />
        <small style={{ color: '#888' }}>
          Beispiel: Bei 100€ Angebotspreis = {formData.lowball_percentage}€ Angebot
        </small>
      </div>

      <div className="form-group">
        <label htmlFor="custom_message_template">
          Custom Message Template (optional)
        </label>
        <textarea
          id="custom_message_template"
          name="custom_message_template"
          value={formData.custom_message_template}
          onChange={handleChange}
          rows="4"
          placeholder="Verwende {title}, {price}, {offer}, {location} als Platzhalter. Leer lassen für AI-generierte Nachrichten."
        />
      </div>

      <div className="form-actions">
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? <span className="loading"></span> : initialData ? 'Aktualisieren' : 'Query erstellen'}
        </button>
      </div>
    </form>
  )
}
