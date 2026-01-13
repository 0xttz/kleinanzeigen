# 🤖 Kleinanzeigen Automation Tool with AI

Ein modernes Python-Tool zur Automatisierung von Kleinanzeigen.de mit **AI-powered messaging** durch Anthropic Claude. Durchsuche Anzeigen, filtere Ergebnisse, und sende personalisierte, KI-generierte Nachrichten an Verkäufer - alles mit respektvollen Rate-Limits und Safety Features.

## ✨ Features

### 🧠 AI-Powered Messaging (NEU!)
- **Personalisierte Nachrichten** durch Claude AI
- Analysiert Anzeigendetails automatisch
- Verschiedene Styles: friendly, formal, casual
- Verschiedene Intents: interest, offer, question, pickup
- Fallback auf Templates bei Bedarf

### 🔎 Suche & Filtering
- Suche nach Keywords (z.B. "iPhone 13", "Gaming PC")
- Filter nach Preis (min/max)
- Filter nach Ort und Radius
- Filter nach Datum (nur neue Anzeigen der letzten X Tage)
- Ausschluss-Keywords (z.B. "defekt", "kaputt")

### 📊 Listings analysieren
- Extrahiert: Titel, Preis, Beschreibung, Bilder, Standort, Verkäufer-Info
- Speichert Ergebnisse in JSON/CSV
- Vermeidet Duplikate (SQLite-Tracking bereits gesehener IDs)
- Detailansicht einzelner Anzeigen

### 💬 Intelligentes Messaging
- AI-generierte, kontextbezogene Nachrichten
- Oder: Template-System mit Platzhaltern
- Rate-Limiting: Max 5 Nachrichten pro Stunde (konfigurierbar)
- Confirmation-Prompts vor dem Senden
- Tracking bereits kontaktierter Verkäufer

### 🔐 Login-Management
- Sichere Session-Speicherung (Cookies persistent)
- Automatisches Re-Login bei Bedarf
- Credentials in `.env` File

### 🛡️ Safety Features
- Dry-run Mode (zeigt nur was gemacht würde)
- Confirmation vor dem Senden von Nachrichten
- Rate-Limiting und random delays (3-8 Sekunden)
- User-Agent Rotation
- Anti-Detection Scripts für Playwright
- Respektvolle Server-Interaktion

## 📋 Voraussetzungen

- Python 3.10 oder höher
- Anthropic API Key (für AI-Features)
- pip (Python Package Manager)

## 🚀 Installation

See full installation guide and usage examples in the complete README.
