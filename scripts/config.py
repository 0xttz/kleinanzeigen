"""Zentrale Parameter fuer die Analyse des tuerkischen Gebrauchtwagenmarkts.

Alle Kostenwerte sind recherchierte Staende fuer 2026 (Quellen siehe REPORT.md).
Geldbetraege in TL, sofern nicht anders angegeben.
"""

# --- Wechselkurs -----------------------------------------------------------
EUR_TRY = 56.0  # vom Auftraggeber vorgegeben

# --- Erhebungsumfang -------------------------------------------------------
PRICE_CEILING_TL = 600_000
MAX_LISTINGS_PER_PROVINCE = 500

# arabam.com nutzt SEO-Slugs pro Provinz; die Plakennummer dient als ID.
PROVINCES = {
    "Izmir": {"slug": "otomobil-izmir", "plate": 35},
    "Antalya": {"slug": "otomobil-antalya", "plate": 7},
}

# --- Transaktionskosten 2026 (TL) ------------------------------------------
# Noter-Dienstleistungsentgelt fuer den Fahrzeug-Eigentumsuebergang.
# Recherchiert: Spanne 1.870-1.970 TL -> Mittelwert.
NOTAR_DIENSTLEISTUNG_TL = 1_920.0

# Noter-Gebuehr auf den Kaufpreis: 2 Promille, Mindestbetrag 1.000 TL
# (gueltig ab 01.01.2026).
NOTAR_HARC_RATE = 0.002
NOTAR_HARC_MIN_TL = 1_000.0

# Zulassungsbescheinigung / ruhsat (motorlu arac tescil belgesi) 2026.
TESCIL_BELGESI_TL = 1_511.0

# Kennzeichenpraegung 2026 (faellt bei Halterwechsel mit Provinzwechsel an).
PLAKA_BASIM_TL = 850.0

# Zorunlu trafik sigortasi: landesweiter Durchschnittsbeitrag 2026 p.a.
# Kurzzeitpolicen (15 Tage) gibt es nicht mehr -> Jahrespolice, Storno
# taggenau (pro rata) erstattet.
TRAFIK_SIGORTA_JAHR_TL = 8_584.0
HALTEDAUER_TAGE = 14

# --- Flip-Szenario ---------------------------------------------------------
HAGGLING_DISCOUNT = 0.05      # 5 % Abschlag auf den Wiederverkaufspreis
RENTAL_BENCHMARK_EUR = 1_000.0

# --- Marktdrift (recherchiert, arabam.com H1/2026) -------------------------
# Inseratspreise +5 % im ersten Halbjahr 2026 -> auf 14 Tage hochgerechnet.
H1_2026_PREISANSTIEG = 0.05
MARKTDRIFT_14T = (1 + H1_2026_PREISANSTIEG) ** (HALTEDAUER_TAGE / 182.0) - 1


def notar_harc(preis_tl: float) -> float:
    """Noter-Gebuehr auf den Kaufpreis (2 Promille, min. 1.000 TL)."""
    return max(NOTAR_HARC_MIN_TL, NOTAR_HARC_RATE * preis_tl)


def versicherung_pro_rata(tage: int = HALTEDAUER_TAGE) -> float:
    """Taggenauer Anteil der Pflichtversicherung fuer die Haltedauer."""
    return TRAFIK_SIGORTA_JAHR_TL * tage / 365.0


def kaufnebenkosten(preis_tl: float, plakawechsel: bool = True) -> dict:
    """Einmalige Nebenkosten beim Kauf (Kaeuferseite traegt sie ueblicherweise)."""
    posten = {
        "noter_dienstleistung": NOTAR_DIENSTLEISTUNG_TL,
        "noter_harc": notar_harc(preis_tl),
        "tescil_belgesi": TESCIL_BELGESI_TL,
        "trafik_sigorta_pro_rata": versicherung_pro_rata(),
    }
    if plakawechsel:
        posten["plaka_basim"] = PLAKA_BASIM_TL
    return posten


def tl(betrag: float) -> str:
    return f"{betrag:,.0f} TL".replace(",", ".")


def eur(betrag_tl: float) -> str:
    return f"{betrag_tl / EUR_TRY:,.0f} EUR".replace(",", ".")
