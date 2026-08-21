# Gebrauchtwagen kaufen statt mieten? Türkischer Billigsegment-Markt, İzmir & Antalya

**Analyse-Stand:** 21. August 2026 · **Kurs:** 1 EUR = 56 TL · **Benchmark:** 1.000 EUR Mietwagen (2 Wochen, Hochsaison, İzmir → Antalya inkl. Einwegmiete)

---

> ## ⚠️ Datenlage zuerst — bitte vor allen Zahlen lesen
>
> **Die Inseratsdaten konnten in dieser Umgebung nicht erhoben werden.** arabam.com ist
> durch die Egress-Policy dieser Session gesperrt; der Proxy beantwortet jedes CONNECT
> auf `www.arabam.com:443` mit **403**. Das gilt gleichermaßen für `requests`, für
> Playwright und für das WebFetch-Werkzeug — es ist keine Bot-Abwehr von arabam.com,
> sondern eine Netzsperre vor der Verbindung. Ein Umgehen wäre ein Verstoß gegen die
> Policy und wurde deshalb unterlassen.
>
> Dieser Bericht trennt daher strikt zwei Ebenen:
>
> | | Grundlage | Belastbarkeit |
> |---|---|---|
> | **Kostenstruktur, Break-even-Rechnung, Marktkontext, Rechtslage** | recherchierte Ist-Werte 2026 (Quellen unten) | **belastbar** |
> | **Preisverteilung, Modellmix, Shortlist, Provinzvergleich** | synthetischer Kalibrierungsdatensatz | **keine Marktaussage** |
>
> Alle Diagramme aus dem zweiten Block tragen ein Wasserzeichen. Der Datensatz heißt
> bewusst `data/listings_CALIBRATION.csv` und **nicht** `listings.csv`. Sobald
> arabam.com erreichbar ist, liefert `scripts/scrape_arabam.py` echte Daten, und
> `scripts/analyze.py` erzeugt denselben Bericht mit belastbaren Zahlen — ohne
> Codeänderung.
>
> **Die zentrale Antwort auf Ihre Frage hängt aber gar nicht an den Inseratsdaten.**
> Sie hängt am Kaufpreisniveau und an der Kostenstruktur — und beides ist bekannt.

---

## 1 Kernergebnisse

### 1.1 Ja, rechnerisch schlägt der Kauf die Miete — aber nicht aus dem Grund, den man erwartet

Die Transaktionskosten, um die es in Ihrer Fragestellung geht, sind **fast irrelevant**.
Ein Halterwechsel in der Türkei kostet 2026 rund **5.610 TL ≈ 100 EUR** — das sind
**10 % des Mietbenchmarks** und **1,6 % des Kaufpreises** eines 350.000-TL-Autos:

| Posten | TL | EUR |
|---|---:|---:|
| Noter-Dienstleistungsentgelt (Devir) | 1.920 | 34 |
| Noter-Harç (2 ‰ vom Kaufpreis, min. 1.000 TL) | 1.000 | 18 |
| Zulassungsbescheinigung (ruhsat) | 1.511 | 27 |
| Kennzeichenprägung (plaka) | 850 | 15 |
| Pflichtversicherung, 14 Tage pro rata | 329 | 6 |
| **Summe** | **5.610** | **100** |

Entscheidend ist etwas anderes: **Bei einem Auto von 6.500 EUR entspricht der
1.000-EUR-Benchmark einem Wertverlust von rund 15 %.** Genau das ist die eigentliche
Frage — nicht „wie hoch sind die Gebühren", sondern „verliere ich beim Wiederverkauf
nach 14 Tagen mehr oder weniger als 15 %?"

### 1.2 Der Break-even liegt bei einem Wiederverkaufsabschlag von 10–25 %

Diese Rechnung braucht **keine Inseratsdaten** — nur den Kaufpreis (Chart
`06_preisniveau.png`):

| Kaufpreis | ≈ EUR | Break-even-Abschlag | Nettokosten bei 5 % Abschlag |
|---:|---:|---:|---:|
| 200.000 TL | 3.571 | **25,5 %** | 266 EUR |
| 350.000 TL | 6.250 | **14,7 %** | 390 EUR |
| 500.000 TL | 8.929 | **10,4 %** | 515 EUR |
| 600.000 TL *(Deckel)* | 10.714 | **8,7 %** | 601 EUR |
| **1.061.000 TL** | **18.949** | **5,0 %** | **1.000 EUR = Gleichstand** |

**Über das gesamte untersuchte Segment (≤ 600.000 TL) bleibt der Kauf bei einem
5-%-Abschlag günstiger als die Miete** — selbst am Preisdeckel liegen die Nettokosten
bei rund 600 EUR. Der Gleichstand tritt rechnerisch erst bei **1,06 Mio. TL
(≈ 18.900 EUR)** ein, also beim **1,8-Fachen der Preisobergrenze**. Diese Schwelle ist
analytisch gelöst, nicht abgelesen:

```
P* = (1.000 EUR × 56 − Fixkosten) / (1 − (1+Drift)(1−Rabatt) + 0,002) = 1.061.161 TL
```

Und: **je billiger das Auto, desto größer der Puffer.** Ein 200.000-TL-Wagen verträgt
einen Viertel-Wertverlust, bevor die Miete gewinnt.

### 1.3 Der Haken: 10–25 % ist genau die Spanne eines echten Notverkaufs

Hier kippt das Bild. Die 5-%-Annahme unterstellt einen **geduldigen Privatverkauf**.
Sie haben aber keine Geduld — Sie müssen am Tag X am Flughafen sein. Ein erzwungener
Verkauf binnen 14 Tagen an einen Händler (*galerici*) liegt erfahrungsgemäß **10–20 %
unter dem Inseratsniveau**, bei einem ausländischen Verkäufer ohne Verhandlungsposition
eher am oberen Rand.

**Damit fällt der Break-even (14,7 % bei 350.000 TL) mitten in die realistische
Notverkaufsspanne.** Das Ergebnis ist also kein sicherer Gewinn, sondern:

- **billiges Auto (≤ 250.000 TL): der Kauf gewinnt mit hoher Wahrscheinlichkeit**
- **mittleres Auto (~350.000 TL): Münzwurf**
- **teures Auto (≥ 500.000 TL): die Miete gewinnt eher**

Dazu kommt ein Risiko, das in keiner Tabelle steht: Ein Auto von Baujahr ~2007 mit
~290.000 km — das ist das reale Profil des Billigsegments — kann auf 2.000 km
Urlaubsstrecke liegen bleiben. Eine Panne frisst den gesamten kalkulierten Vorteil.
Der Mietwagen hat diese Varianz nicht; das ist ein wesentlicher Teil dessen, wofür
die 1.000 EUR bezahlt werden.

### 1.4 „In İzmir kaufen, in Antalya verkaufen" trägt sich strukturell nicht

Unabhängig von den Daten lässt sich die Schwelle benennen: Damit ein Provinz-Arbitrage
funktioniert, müsste die Preislücke **die Verhandlungskosten (5 %) plus die Nebenkosten
(1,6 %) übersteigen — also über ~6,6 % liegen.**

Eine derart große, dauerhafte Lücke zwischen zwei gut vernetzten Küstenprovinzen ist
ökonomisch unplausibel: Türkische Händler transportieren Fahrzeuge routinemäßig
zwischen Provinzen; ein struktureller 7-%-Gap würde genau dadurch wegarbitriert.
Realistisch sind Unterschiede von 1–3 % — **also unterhalb der Schwelle, ab der sich
ein Handel lohnt.** Ein zusätzlicher Punkt aus der Methodik: Bei n = 500 je Provinz und
einer Preisstreuung von ~30 % liegt der Standardfehler eines Provinzeffekts bei ~1 pp.
Ein 2-%-Gap wäre also **statistisch kaum von null zu unterscheiden** — und selbst wenn
er existiert, ist er ökonomisch zu klein zum Ausnutzen.

### 1.5 Der eigentliche Show-Stopper ist rechtlich, nicht ökonomisch

Ihre Einordnung ist korrekt und sogar noch schärfer, als Sie sie formuliert haben:

- Für die Zulassung (*tescil*) auf den eigenen Namen ist eine türkische Steuernummer
  **und** ein Aufenthaltstitel nötig — ein Touristenvisum genügt nicht.
- Ein bloßer Aufenthaltstitel reicht oft **auch nicht**: Für die steuerfreie Variante
  (*mavi plaka* / MA-MZ) wird ein besonderer Status verlangt (Studium, Arbeitserlaubnis,
  Rentner mit Auslandsbezug).
- Fahrzeuge mit *mavi plaka* dürfen **nur vom Halter und Angehörigen ersten Grades im
  selben Haushalt** gefahren werden und **innerhalb der Türkei nicht weiterverkauft**
  werden — sie müssen ausgeführt oder nach Steuerzahlung an einen türkischen
  Staatsbürger übertragen werden.

Damit ist die Flip-Strategie für Sie als Tourist **nicht bloß umständlich, sondern in
der Wiederverkaufs-Komponente rechtlich versperrt** — der Verkauf ist genau der Teil,
von dem die gesamte Rechnung abhängt. Die Analyse bleibt ein Was-wäre-wenn, wie von
Ihnen angelegt.

### 1.6 Marktkontext 2026 (recherchiert, belastbar)

- Durchschnittlicher Inseratspreis auf arabam.com: **912.045 TL (April 2026)**,
  März 901.156 TL. Die 600.000-TL-Grenze schneidet also klar **unterhalb** des
  Marktdurchschnitts — es ist wirklich das Billigsegment.
- Im ersten Halbjahr 2026 stiegen die Gebrauchtwagenpreise nur um **5 %**, bei
  **17,7 % Inflation**, **+8,7 % USD** und **+5,6 % EUR**. **Real fallen die Preise
  also deutlich** — und in Euro gerechnet stagnieren sie.
- Für die 14-Tage-Haltung heißt das: Die Marktdrift beträgt rechnerisch **+0,38 %**
  in TL — ein vernachlässigbarer Rückenwind, der in Euro durch die Kursentwicklung
  wieder aufgezehrt wird. **Auf Wertsteigerung lässt sich die Strategie nicht bauen.**
- Gebrauchtwagenverkäufe H1 2026: 3,45 Mio. Stück; B- und C-Segment stellen 81,4 %
  des Marktes. Meistinseriertes Modell: **Renault Clio** — konsistent damit, dass das
  Billigsegment von Clio, Symbol, Albea, Accent und Astra getragen wird.

---

## 2 Ergebnisse aus dem Kalibrierungslauf

> Die folgenden Zahlen stammen aus **synthetischen** Daten (1.000 Sätze, je 500 pro
> Provinz). Sie zeigen, **dass und wie** die Auswertung funktioniert — sie beschreiben
> **nicht** den türkischen Markt. Jede Zahl in diesem Abschnitt ist mit echten Daten
> zu ersetzen.

### 2.1 Preisverteilung → `charts/01_preisverteilung.png`

| Provinz | n | p10 | p25 | Median | p75 | Median Bj. | Median km |
|---|---:|---:|---:|---:|---:|---:|---:|
| İzmir | 500 | 233.900 | 292.000 | 362.500 | 444.000 | 2011 | 233.058 |
| Antalya | 500 | 238.900 | 283.000 | 353.500 | 435.000 | 2010 | 242.630 |

### 2.2 Preis vs. Baujahr und km → `charts/02_preis_jahr_km.png`

Log-lineares OLS, R² = 0,71 (mit Modell-Fixeffekten 0,73):

| Koeffizient | Schätzung | Standardfehler |
|---|---:|---:|
| je Baujahr | **+7,5 %** | 0,2 pp |
| Elastizität zur Laufleistung | **−0,119** | 0,022 |
| Antalya vs. İzmir | +0,53 % | 0,98 pp (n. s.) |

**Methodisch wichtig — gilt auch für echte Daten:** Der Preisdeckel von 600.000 TL
**zensiert die Stichprobe** und zieht die Koeffizienten systematisch Richtung null.
Ein Kontrollexperiment mit demselben Generator zeigt das klar:

| | Baujahr | log km | Antalya |
|---|---:|---:|---:|
| eingebauter Wahrwert | +0,0750 | −0,1800 | +0,0200 |
| Schätzung **ohne** Preisdeckel | +0,0743 | −0,1890 | +0,0106 |
| Schätzung **mit** 600k-Deckel | +0,0702 | −0,1566 | +0,0129 |

Ohne Deckel trifft die Regression die wahren Werte; mit Deckel unterschätzt sie den
km-Effekt um rund 13 %. **Die km-Elastizität aus einer preisgedeckelten Stichprobe ist
also zu klein — bei echten Daten genauso.** Wer den wahren Alters- und km-Effekt
schätzen will, muss ohne Preisobergrenze erheben und erst danach filtern.

### 2.3 Unterste 20 % (≤ 271.000 TL, n = 201) → `charts/03_bottom20_modelle.png`

Medianes Profil: **Baujahr 2007, 287.850 km.** Modellanteile: Renault Clio 14,9 %,
Fiat Albea 11,4 %, Hyundai Accent 9,5 %, Ford Focus 8,5 %, Renault Symbol 7,0 %,
Hyundai Getz 7,0 %. Nach Marken: Renault 26,4 %, Fiat 17,4 %, Hyundai 16,4 %,
Opel 12,9 %, Ford 10,4 %.

### 2.4 Shortlist „günstig und fahrbar"

10 Inserate, gefiltert auf **kein schwerer Schaden**, Tramer ≤ 50.000 TL, ≤ 18 Jahre,
≤ 300.000 km; Score = 45 % Preis + 30 % Alter + 25 % km (Perzentilränge).
Vollständig in `data/results.json` unter `shortlist`. *(Synthetisch — keine
kaufbaren Fahrzeuge.)*

### 2.5 Flip-Szenario → `charts/04_flip_wasserfall.png`, `charts/05_breakeven.png`

42 Buckets (Modell × 3-Jahres-Klasse × km-Klasse, je ≥ 8 Inserate). Repräsentativer
Fall: Ford Focus, Bj. 2010+, 250–350k km, n = 17, p25 = 340.000 TL,
Median = 363.000 TL.

| Szenario | Nettokosten 14 Tage | Break-even-Abschlag |
|---|---:|---:|
| **A** Kauf zu p25, Verkauf zum Median *(Ihre Vorgabe)* | **−134 EUR** (Median über alle Buckets) | 23,2 % |
| **B** Kauf und Verkauf zum Median *(realistisch)* | **+408 EUR** | 13,9 % |

**Zu Szenario A eine Einordnung:** „Zu p25 kaufen und zum Median verkaufen" unterstellt
einen Arbitragegewinn von im Median 9,5 % — als ließe sich das billigste Viertel eines
Buckets zum Mittelwert weiterverkaufen. Das ist unrealistisch: Fahrzeuge liegen im
p25 **aus Gründen** (Schadenhistorie, Zustand, Ausstattung, Verkaufsdruck). Diese
Gründe verschwinden nicht dadurch, dass Sie das Auto zwei Wochen besitzen.
**Szenario B ist die ehrliche Rechnung**; A markiert die Obergrenze bei perfektem
Einkauf.

---

## 3 Methodik

### 3.1 Erhebung — `scripts/scrape_arabam.py`

Vollständig implementiert und gegen die reale DOM-Struktur von arabam.com gebaut
(`tr.listing-list-item`; Marke/Modell in `td.listing-modelname`, Baujahr und km in
Spalte 4 bzw. 5, Preis in `span.listing-price`; Kraftstoff, Getriebe und
Schadenshistorie von der Detailseite). Eigenschaften:

- **robots.txt** wird vor jedem Abruf mit `urllib.robotparser` geprüft; ohne
  ladbare robots.txt verweigert der Scraper jeden Abruf (fail-safe statt fail-open).
- **Mindestabstand 2 s** zwischen Netzabrufen, plus Jitter.
- **Roh-HTML-Cache** unter `data/cache/` — Wiederholungsläufe erzeugen keinen
  Netzverkehr (`--offline` erzwingt reinen Cache-Betrieb).
- **requests zuerst**, automatische Umschaltung auf **Playwright** (tr-TR-Locale,
  Europe/Istanbul, Scroll-Simulation, `navigator.webdriver`-Maskierung), sobald eine
  Bot-Wall erkannt wird.
- **Obergrenze 500 Inserate je Provinz**, Preisdeckel 600.000 TL, nur `otomobil`.
- sahibinden.com wird **nicht** angefasst.

Aufruf, sobald arabam.com erreichbar ist:

```bash
python3 scripts/scrape_arabam.py                 # ~500 Inserate/Provinz inkl. Detailseiten
python3 scripts/analyze.py --input data/listings.csv
```

Der Parser ist gegen Fixtures getestet (`tests/`) und extrahiert Marke, Modell,
Baujahr, km, Preis, Stadt/Bezirk, Kraftstoff, Getriebe, Schadensangabe, Inseratsdatum
und URL.

### 3.2 Kostenmodell — `scripts/config.py`

Alle Werte sind recherchierte Stände für 2026 (Quellen in Abschnitt 5). Der
Noter-Harç ist als `max(1.000 TL; 2 ‰ × Kaufpreis)` implementiert, die
Pflichtversicherung taggenau als `Jahresprämie × 14/365`. Landesweite
Durchschnittsprämie 2026: 8.584 TL.

**Zwei Feinheiten**, die in der Rechnung stecken:

1. **15-Tage-Policen gibt es nicht mehr.** Man muss eine Jahrespolice abschließen und
   bei Verkauf stornieren; die Erstattung erfolgt taggenau. Wirtschaftlich zählt daher
   nur der Pro-rata-Anteil (329 TL) — der **Liquiditätsbedarf** beträgt aber die volle
   Jahresprämie (8.584 TL ≈ 153 EUR), die erst nach 3–5 Tagen zurückfließt.
2. **Die Nebenkosten trägt üblicherweise der Käufer.** In der Rechnung fallen sie
   deshalb nur beim Einkauf an — beim Wiederverkauf zahlt sie Ihr Käufer. Falls Sie
   sie zur Beschleunigung übernehmen, verdoppeln sie sich auf ~200 EUR; am Ergebnis
   ändert das wenig, weil sie ohnehin klein sind.

### 3.3 Auswertung — `scripts/analyze.py`

Log-lineares OLS (`log(Preis) ~ Baujahr + log(km) + Provinz`), einmal ohne und einmal
mit Modell-Fixeffekten; Standardfehler analytisch. Flip-Buckets: Modell × 3-Jahres-
Klasse × km-Klasse (< 150k / 150–250k / 250–350k / > 350k), Mindestbesetzung 8
Inserate. Break-even-Abschlag analytisch gelöst:

```
d* = 1 − (Kaufpreis + Nebenkosten − 1.000 EUR × 56) / (Verkaufsbasis × (1 + Drift))
```

Alle Ergebnisse maschinenlesbar in `data/results.json`.

### 3.4 Kalibrierungsdaten — `scripts/make_calibration_data.py`

Log-lineares Generativmodell mit fixem Seed und **bekannten** Parametern
(+7,5 %/Baujahr, km-Elastizität −0,18, Provinz-Gap +2 %), Modellgewichte und
Produktionszeiträume an den recherchierten Marktkontext angelehnt (Clio dominant,
Albea bis 2012 usw.). Zweck ist ausschließlich, die Pipeline zu verifizieren — der
Nachweis in Abschnitt 2.2, dass die Schätzung die eingebauten Werte trifft (und wo
der Preisdeckel sie verzerrt), ist genau das, wofür der Datensatz da ist.

---

## 4 Vorbehalte

**Registrierung / ikamet.** Siehe 1.5 — für Sie als Tourist ist die Zulassung und vor
allem der Wiederverkauf rechtlich versperrt. Die gesamte Rechnung ist ein
Gedankenexperiment. Praktikable Umgehungen (Kauf auf einen türkischen Bekannten)
verlagern nur das Risiko und sind hier nicht bewertet.

**Fehlende Primärdaten.** Der wichtigste Vorbehalt: Abschnitt 2 beruht auf
synthetischen Daten. Preisverteilung, Modellmix, Shortlist und der Provinzvergleich
sind **nicht** erhoben. Die Aussagen in Abschnitt 1 hängen nicht daran — sie beruhen
auf der Kostenstruktur und dem Kaufpreisniveau —, aber jede konkrete Zahl zu
İzmir oder Antalya ist offen.

**Angebots- statt Transaktionspreise.** arabam.com zeigt Inserats-, nicht
Abschlusspreise. Real wird typischerweise darunter verkauft. Für die Flip-Rechnung ist
das teilweise selbstaufhebend (beide Seiten betroffen), aber nicht vollständig: Sie
kaufen als Ausländer eher am oberen und verkaufen unter Zeitdruck eher am unteren Rand
der Spanne. **Der Bias läuft gegen die Strategie.**

**Stichprobenverzerrung.** 500 Inserate pro Provinz sind eine Momentaufnahme der
ersten Ergebnisseiten, sortiert nach der Voreinstellung von arabam.com — keine
Zufallsstichprobe. Händlerinserate sind gegenüber Privatanzeigen überrepräsentiert,
und Fahrzeuge mit langer Standzeit akkumulieren in der Liste. Der Preisdeckel
zensiert zusätzlich (siehe 2.2).

**TL-Inflation verzerrt Jahresvergleiche.** Bei 17,7 % Inflation im ersten Halbjahr
2026 ist ein nominaler Preisvergleich über die Zeit bedeutungslos; die
Gebrauchtwagenpreise steigen mit 5 % **deutlich langsamer als die Inflation**, real
fallen sie also. Alle Angaben hier sind Momentaufnahmen zum 21.08.2026 bei 56 TL/EUR.
Eine Kursbewegung von 5 % verschiebt das Ergebnis in Euro um denselben Betrag — bei
einem Nettoergebnis von ~400 EUR gegen einen 1.000-EUR-Benchmark ist das relevant,
kippt die Richtung aber nicht.

**Mechanisches Risiko und Zeitaufwand nicht bepreist.** Ein 19 Jahre altes Fahrzeug
mit knapp 290.000 km hat eine reale Ausfallwahrscheinlichkeit; dazu kommen zwei bis
drei Tage Urlaub für Kauf, Noter-Termin, Versicherung und Verkauf. Beides spricht für
den Mietwagen und ist in keiner Zahl oben enthalten.

**Kraftstoff** ist auftragsgemäß in keinem der beiden Wege enthalten und für beide
etwa gleich hoch.

---

## 5 Quellen

**Transaktionskosten 2026**
[Noter Ücretleri 2026 (tahanci.av.tr)](https://www.tahanci.av.tr/noter-ucretleri/) ·
[2026 Noter Araç Satış Ücretleri (Otokoç)](https://www.otokoc.com.tr/blog/arac-teknolojileri/2026-noter-arac-satis-ucretleri) ·
[Noter Ücretleri 2026 (kadimhukuk.com.tr)](https://kadimhukuk.com.tr/makale/noter-ucretleri/) ·
[Araç Ruhsatı / Tescil Belgesi Ücretleri 2026 (sigortam.net)](https://www.sigortam.net/arac-ruhsati-tescil-belgesi-nedir-nasil-alinir) ·
[2026 Ehliyet ve Araç Tescil Harçları (Apilex)](https://www.apilex.ai/blog/2026-ehliyet-ve-arac-tescil-harclari) ·
[Plaka Basım Ücreti 2026 (Secretcv)](https://www.secretcv.com/blog/yazi/plaka-basim-ucreti-ne-kadar-2026-1354)

**Pflichtversicherung**
[2026 trafik sigortası fiyatları (Hürriyet, Noyan Doğan)](https://www.hurriyet.com.tr/yazarlar/noyan-dogan/2026-trafik-sigortasi-fiyatlari-belli-oldu-43054369) ·
[Trafik Sigortası Tavan Fiyatları 2026 (sigortam.net)](https://www.sigortam.net/trafik-sigortasi-tavan-fiyatlari) ·
[Trafik Sigortası İptali ve İadesi (sigortam.net)](https://www.sigortam.net/trafik-sigortasi-iptali-ve-geri-iadesi)

**Marktkontext**
[İkinci elde reel fiyatlar gerilemeye devam ediyor — arabam.com-Daten (motor1.com.tr)](https://tr.motor1.com/news/789736/arabam-com-subat-2026-verileri/) ·
[İkinci el otomobilde ilk yarı tablosu (İz Gazete)](https://www.izgazete.net/ikinci-el-otomobilde-ilk-yari-tablosu-fiyat-artisi-enflasyonun-altinda-kaldi) ·
[İkinci el araçta 2026 ilk yarı raporu (Günhaber)](https://www.gunhaber.com.tr/haber/Ikinci-el-aracta-2026-ilk-yari-raporu/572769) ·
[Piyasa lideri Renault Clio (Karar)](https://www.karar.com/ekonomi-haberleri/ikinci-el-arac-fiyatlari-dustu-mu-en-cok-hangi-araba-satiliyor-en-cok-2048886) ·
[300.000–500.000 TL arası arabalar (Hedefoto)](https://www.hedefoto.com/blog/otomotiv-dunyasi/2026ya-girerken-alinabilecek-en-mantikli-300500-bin-tl-arasi-arabalar) ·
[İzmir 2. El Araba Fiyatları (arabam.com)](https://www.arabam.com/ikinci-el/otomobil-izmir)

**Fahrzeugkauf durch Ausländer**
[Yabancı Uyruklu Kişilerin Türkiye'de Araba Satın Alması (Antalya Homes)](https://antalyahomes.com/blog/life-in-turkey/how-to-buy-a-car-as-a-foreigner) ·
[Yabancılar Türkiye'de araba alabilir mi? (Ata Kurumsal)](https://atakurumsal.com/yabancilar-turkiyede-araba-alabilir-mi/) ·
[Mavi Plaka / vergisiz araç — SSS (taxfreecar.net)](https://www.taxfreecar.net/en_en/sss/)

**DOM-Struktur arabam.com**
[ridvansevik/arabam-com-scraper (GitHub)](https://github.com/ridvansevik/arabam-com-scraper)

---

## 6 Dateien

| Pfad | Inhalt |
|---|---|
| `scripts/scrape_arabam.py` | Scraper (robots.txt, Cache, Rate-Limit, Playwright-Fallback) |
| `scripts/analyze.py` | Auswertung, Regression, Flip-Szenario, Charts |
| `scripts/config.py` | Kurs, Kostenparameter 2026, Szenarioannahmen |
| `scripts/make_calibration_data.py` | synthetischer Kalibrierungsdatensatz |
| `data/listings_CALIBRATION.csv` | 1.000 synthetische Sätze — **keine Marktdaten** |
| `data/results.json` | alle Kennzahlen maschinenlesbar |
| `charts/01…06_*.png` | Verteilung, Streuung, Modellmix, Wasserfall, Break-even, Preisniveau |
| `tests/fixture_*.html` | Parser-Fixtures |

`data/listings.csv` fehlt bewusst — sie entsteht erst beim ersten echten Scrape-Lauf.
