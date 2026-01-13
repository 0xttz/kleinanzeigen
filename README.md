# 🎯 Kleinanzeigen Lowball Bot

Ein automatisiertes Tool zum Finden und Kontaktieren von Kleinanzeigen mit intelligenten Lowball-Angeboten, powered by Claude AI.

## ✨ Features

- 🔍 **Automatische Suche**: Konfiguriere Queries und lass den Bot automatisch nach neuen Listings suchen
- 💰 **Smart Lowballing**: Konfigurierbare Lowball-Prozentsätze (z.B. 50% des Angebotspreises)
- 🤖 **AI-Generated Messages**: Claude generiert personalisierte, freundliche Nachrichten auf Deutsch
- 📊 **Live Dashboard**: Überwache alle Queries und Kontakte in Echtzeit
- 🎨 **Modern UI**: Sleek, dark-themed React Frontend
- ⚡ **FastAPI Backend**: Schnelle, async Python API

## 🚀 Quick Start

### 1. Installation

```bash
# Backend Dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend Dependencies
cd frontend
npm install
cd ..
```

### 2. Konfiguration

```bash
# API Key in .env eintragen
nano .env
```

Füge deinen Anthropic API Key ein:
```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

### 3. Starten

**Option A - Alles auf einmal:**
```bash
chmod +x start_all.sh
./start_all.sh
```

**Option B - Separat starten:**
```bash
# Terminal 1 - Backend
chmod +x start_backend.sh
./start_backend.sh

# Terminal 2 - Frontend
chmod +x start_frontend.sh
./start_frontend.sh
```

### 4. Öffnen

- 🎨 **Frontend**: http://localhost:5173
- 📡 **API Docs**: http://localhost:8000/docs

## 📖 Verwendung

### Query erstellen

1. Klicke auf "Queries" im Menü
2. Fülle das Formular aus:
   - **Suchbegriffe**: z.B. "iPhone 13 Pro"
   - **Ort**: z.B. "Berlin" (optional)
   - **Umkreis**: Suchradius in km
   - **Preisrange**: Min/Max Preis
   - **Lowball %**: 50% = halber Preis
3. Query wird automatisch erstellt

### Listings finden

- **Manuell**: Klicke "Jetzt suchen" in der Listings-Ansicht
- **Automatisch**: Starte die Query - sie sucht alle 5 Minuten nach neuen Listings

### Kontaktieren

1. Gehe zu Listings einer Query
2. Klicke "Kontaktieren" bei einem Listing
3. Claude generiert automatisch eine personalisierte Nachricht
4. Die Nachricht wird angezeigt (in Production würde sie gesendet)

## 🏗️ Architektur

```
kleinanzeigen/
├── backend/
│   ├── main.py              # FastAPI App & Endpoints
│   ├── models.py            # Pydantic Models
│   ├── scraper.py           # Kleinanzeigen Scraper
│   └── anthropic_client.py  # Claude AI Integration
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main App
│   │   ├── components/
│   │   │   ├── Dashboard.jsx    # Overview Dashboard
│   │   │   ├── QueryForm.jsx    # Query Creation
│   │   │   ├── QueryList.jsx    # Query Management
│   │   │   └── ListingsView.jsx # Listings & Contact
│   └── package.json
├── .env                     # API Keys (nicht committen!)
└── requirements.txt         # Python Dependencies
```

## 🔧 API Endpoints

### Queries
- `POST /queries` - Create query
- `GET /queries` - List all queries
- `GET /queries/{id}` - Get query
- `PUT /queries/{id}` - Update query
- `DELETE /queries/{id}` - Delete query
- `POST /queries/{id}/start` - Start monitoring
- `POST /queries/{id}/pause` - Pause query
- `POST /queries/{id}/stop` - Stop query

### Listings
- `GET /queries/{id}/listings` - Get listings
- `POST /queries/{id}/manual-search` - Manual search
- `POST /listings/{id}/contact` - Contact listing

### Stats & Monitoring
- `GET /queries/{id}/stats` - Query statistics
- `GET /contact-attempts` - All contact attempts

## ⚙️ Konfiguration

### Query Parameters

| Parameter | Typ | Beschreibung |
|-----------|-----|--------------|
| `keywords` | string | Suchbegriffe (required) |
| `location` | string | Ort (optional) |
| `radius` | int | Umkreis in km (default: 50) |
| `category` | string | Kategorie ID (optional) |
| `price_min` | float | Min. Preis (optional) |
| `price_max` | float | Max. Preis (optional) |
| `lowball_percentage` | float | Lowball % (default: 50) |
| `custom_message_template` | string | Custom Template (optional) |

### Custom Message Template

Verwende Platzhalter:
- `{title}` - Artikeltitel
- `{price}` - Angebotspreis
- `{offer}` - Dein Angebot
- `{location}` - Standort

Beispiel:
```
Hallo! Ich interessiere mich für {title}.
Würden Sie {offer}€ akzeptieren?
Ich kann in {location} abholen.
```

## 🛡️ Hinweise

⚠️ **Wichtig**: Dieses Tool ist für **Bildungszwecke** gedacht.

- Respektiere die Terms of Service von Kleinanzeigen
- Verwende keine aggressiven oder beleidigenden Nachrichten
- Rate-Limiting beachten (5 Min. zwischen Searches)
- Keine Spam-Nachrichten versenden

## 📝 TODO

- [ ] Database statt In-Memory Storage
- [ ] Tatsächliche Nachrichtenversendung via Kleinanzeigen API
- [ ] Email-Benachrichtigungen bei Antworten
- [ ] Erweiterte Filter-Optionen
- [ ] Preis-Historie und Trend-Analyse
- [ ] Multi-User Support mit Authentication

## 🤝 Contributing

Pull Requests sind willkommen! Für größere Änderungen öffne bitte erst ein Issue.

## 📄 Lizenz

MIT

---

Made with 💙 and Claude AI
