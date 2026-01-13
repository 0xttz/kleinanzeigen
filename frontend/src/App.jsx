import { useState, useEffect } from 'react'
import './App.css'
import QueryForm from './components/QueryForm'
import QueryList from './components/QueryList'
import Dashboard from './components/Dashboard'
import ListingsView from './components/ListingsView'

const API_URL = 'http://localhost:8000'

function App() {
  const [queries, setQueries] = useState([])
  const [selectedQuery, setSelectedQuery] = useState(null)
  const [view, setView] = useState('dashboard') // dashboard, queries, listings
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchQueries()
    // Refresh queries every 10 seconds
    const interval = setInterval(fetchQueries, 10000)
    return () => clearInterval(interval)
  }, [])

  const fetchQueries = async () => {
    try {
      const response = await fetch(`${API_URL}/queries`)
      const data = await response.json()
      setQueries(data)
    } catch (error) {
      console.error('Error fetching queries:', error)
    }
  }

  const createQuery = async (queryData) => {
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/queries`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(queryData)
      })
      const newQuery = await response.json()
      setQueries([...queries, newQuery])
      return newQuery
    } catch (error) {
      console.error('Error creating query:', error)
      alert('Fehler beim Erstellen der Query')
    } finally {
      setLoading(false)
    }
  }

  const updateQuery = async (queryId, queryData) => {
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/queries/${queryId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(queryData)
      })
      const updatedQuery = await response.json()
      setQueries(queries.map(q => q.id === queryId ? updatedQuery : q))
      return updatedQuery
    } catch (error) {
      console.error('Error updating query:', error)
      alert('Fehler beim Aktualisieren der Query')
    } finally {
      setLoading(false)
    }
  }

  const deleteQuery = async (queryId) => {
    if (!confirm('Query wirklich löschen?')) return

    try {
      await fetch(`${API_URL}/queries/${queryId}`, {
        method: 'DELETE'
      })
      setQueries(queries.filter(q => q.id !== queryId))
      if (selectedQuery?.id === queryId) {
        setSelectedQuery(null)
        setView('dashboard')
      }
    } catch (error) {
      console.error('Error deleting query:', error)
      alert('Fehler beim Löschen der Query')
    }
  }

  const startQuery = async (queryId) => {
    try {
      await fetch(`${API_URL}/queries/${queryId}/start`, {
        method: 'POST'
      })
      fetchQueries()
    } catch (error) {
      console.error('Error starting query:', error)
    }
  }

  const pauseQuery = async (queryId) => {
    try {
      await fetch(`${API_URL}/queries/${queryId}/pause`, {
        method: 'POST'
      })
      fetchQueries()
    } catch (error) {
      console.error('Error pausing query:', error)
    }
  }

  const stopQuery = async (queryId) => {
    try {
      await fetch(`${API_URL}/queries/${queryId}/stop`, {
        method: 'POST'
      })
      fetchQueries()
    } catch (error) {
      console.error('Error stopping query:', error)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🎯 Kleinanzeigen Lowball Bot</h1>
        <nav className="nav">
          <button
            className={view === 'dashboard' ? 'active' : ''}
            onClick={() => setView('dashboard')}
          >
            Dashboard
          </button>
          <button
            className={view === 'queries' ? 'active' : ''}
            onClick={() => setView('queries')}
          >
            Queries
          </button>
          {selectedQuery && (
            <button
              className={view === 'listings' ? 'active' : ''}
              onClick={() => setView('listings')}
            >
              Listings ({selectedQuery.keywords})
            </button>
          )}
        </nav>
      </header>

      <main className="main container">
        {view === 'dashboard' && (
          <Dashboard
            queries={queries}
            onSelectQuery={(q) => {
              setSelectedQuery(q)
              setView('listings')
            }}
          />
        )}

        {view === 'queries' && (
          <div className="queries-view">
            <div className="card">
              <h2 className="card-header">Neue Query erstellen</h2>
              <QueryForm onSubmit={createQuery} loading={loading} />
            </div>

            <div className="card">
              <h2 className="card-header">Alle Queries</h2>
              <QueryList
                queries={queries}
                onEdit={updateQuery}
                onDelete={deleteQuery}
                onStart={startQuery}
                onPause={pauseQuery}
                onStop={stopQuery}
                onSelect={(q) => {
                  setSelectedQuery(q)
                  setView('listings')
                }}
              />
            </div>
          </div>
        )}

        {view === 'listings' && selectedQuery && (
          <ListingsView
            query={selectedQuery}
            onBack={() => setView('dashboard')}
          />
        )}
      </main>
    </div>
  )
}

export default App
