# Türkischer Gebrauchtwagenmarkt — İzmir & Antalya

Lohnt sich der Kauf eines billigen Gebrauchtwagens mit Wiederverkauf nach zwei Wochen
gegenüber einem Mietwagen für 1.000 EUR? Analyse des Billigsegments (≤ 600.000 TL)
auf arabam.com.

**→ Ergebnisse und Einordnung: [REPORT.md](REPORT.md)**

> ⚠️ In der Umgebung, in der diese Analyse entstand, war arabam.com durch die
> Netz-Policy gesperrt (403 auf CONNECT). Die Inseratsdaten konnten daher **nicht**
> erhoben werden. Der Scraper ist vollständig implementiert und getestet; die
> ausgewiesenen Marktzahlen stammen aus einem als solchen gekennzeichneten
> synthetischen Kalibrierungsdatensatz. Details im Kopf von REPORT.md.

## Nutzung

```bash
pip install -r requirements.txt
playwright install chromium          # nur falls der Fallback gebraucht wird

# 1) Erhebung (sobald arabam.com erreichbar ist)
python3 scripts/scrape_arabam.py               # ~500 Inserate je Provinz
python3 scripts/scrape_arabam.py --no-details  # schneller, ohne Detailseiten
python3 scripts/scrape_arabam.py --offline     # nur aus dem HTML-Cache

# 2) Auswertung
python3 scripts/analyze.py --input data/listings.csv

# ohne echte Daten: Pipeline gegen den Kalibrierungsdatensatz laufen lassen
python3 scripts/make_calibration_data.py
python3 scripts/analyze.py --input data/listings_CALIBRATION.csv
```

## Aufbau

| Pfad | Inhalt |
|---|---|
| `scripts/scrape_arabam.py` | Scraper: robots.txt, 2-s-Limit, HTML-Cache, Playwright-Fallback |
| `scripts/analyze.py` | Verteilung, OLS, Flip-Szenario, Break-even, Charts |
| `scripts/config.py` | Kurs, recherchierte Kostenparameter 2026 |
| `scripts/make_calibration_data.py` | synthetischer Datensatz zur Pipeline-Verifikation |
| `charts/` | sechs PNGs |
| `data/results.json` | alle Kennzahlen maschinenlesbar |
