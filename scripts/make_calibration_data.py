#!/usr/bin/env python3
"""Erzeugt einen SYNTHETISCHEN Kalibrierungsdatensatz.

WARUM: In dieser Session ist arabam.com durch die Egress-Policy gesperrt
(403 auf CONNECT). Ohne echte Inserate laesst sich die Auswertungspipeline
weder ausfuehren noch pruefen. Dieser Generator erzeugt daher einen Datensatz
mit BEKANNTEN, eingebauten Parametern. Damit laesst sich zeigen, dass die
Analyse diese Parameter korrekt zurueckschaetzt.

Die Zahlen bilden NICHT den echten Markt ab. Sie beantworten keine einzige
inhaltliche Marktfrage. Die Datei heisst bewusst listings_CALIBRATION.csv und
nicht listings.csv.

Verankert an recherchierten Eckwerten (arabam.com, H1/2026):
  * marktweiter Durchschnittspreis April 2026: 912.045 TL -> unser Segment
    (<= 600.000 TL) liegt deutlich darunter, also aeltere Fahrzeuge
  * B-/C-Segment = 81,4 % des Marktes
  * Renault Clio ist das meistinserierte Modell
  * 300.000-500.000 TL entspricht 2008-2011er Clio 3 / Getz / Albea
"""
from __future__ import annotations

import csv
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import config as cfg

OUT = Path(__file__).resolve().parent.parent / "data" / "listings_CALIBRATION.csv"
SEED = 20260821

# --- eingebaute ("wahre") Parameter des Generators -------------------------
TRUE_BASE_PRICE = 350_000.0        # 2010er Fahrzeug, 200.000 km, mittlere Marke
TRUE_YEAR_COEF = 0.075             # +7,5 % je Modelljahr (log-linear)
TRUE_KM_COEF = -0.18               # Elastizitaet des Preises zur Laufleistung
TRUE_PROVINCE_GAP = 0.02           # Antalya 2 % teurer als Izmir
NOISE_SD = 0.16

# Modelle des guenstigen Segments mit Markeneffekt und Haeufigkeitsgewicht
MODELS = [
    # Marke, Modell, Markeneffekt (log), Gewicht, Produktionszeitraum in TR
    ("Renault", "Clio",     0.02, 13, (1998, 2019)),
    ("Renault", "Symbol",  -0.03,  8, (2000, 2018)),
    ("Renault", "Megane",   0.04,  7, (1999, 2018)),
    ("Fiat",    "Egea",     0.10,  5, (2015, 2018)),
    ("Fiat",    "Linea",    0.00,  8, (2007, 2016)),
    ("Fiat",    "Albea",   -0.10,  7, (2002, 2012)),
    ("Fiat",    "Doblo",   -0.02,  3, (2001, 2018)),
    ("Hyundai", "Accent",  -0.01,  7, (2000, 2018)),
    ("Hyundai", "Getz",    -0.08,  4, (2002, 2011)),
    ("Opel",    "Astra",    0.01,  6, (2000, 2018)),
    ("Opel",    "Corsa",   -0.02,  5, (2000, 2018)),
    ("Ford",    "Fiesta",   0.00,  5, (2000, 2018)),
    ("Ford",    "Focus",    0.03,  6, (2000, 2018)),
    ("Peugeot", "301",     -0.01,  4, (2012, 2018)),
    ("Peugeot", "206",     -0.09,  4, (1999, 2012)),
    ("Toyota",  "Corolla",  0.09,  5, (2000, 2018)),
    ("Volkswagen", "Polo",  0.06,  4, (2000, 2018)),
    ("Volkswagen", "Golf",  0.08,  4, (2000, 2018)),
    ("Dacia",   "Sandero", -0.01,  4, (2008, 2018)),
    ("Honda",   "Civic",    0.07,  3, (2000, 2018)),
    ("Tofaş",   "Şahin",   -0.22,  2, (1990, 2002)),
]

FUELS = [("Dizel", 46), ("Benzin", 22), ("Benzin & LPG", 30), ("Hibrit", 2)]
TRANS = [("Manuel", 78), ("Otomatik", 22)]
TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
             "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

DISTRICTS = {
    "Izmir": ["Karşıyaka", "Bornova", "Konak", "Buca", "Karabağlar", "Bayraklı",
              "Çiğli", "Gaziemir", "Menemen", "Torbalı"],
    "Antalya": ["Muratpaşa", "Kepez", "Konyaaltı", "Alanya", "Manavgat",
                "Serik", "Döşemealtı", "Aksu", "Side", "Kemer"],
}
CITY_TR = {"Izmir": "İzmir", "Antalya": "Antalya"}


def weighted(rng, items, weight_idx=-1):
    """Zieht einen Eintrag proportional zum Gewicht an Position weight_idx."""
    total = sum(e[weight_idx] for e in items)
    x = rng.uniform(0, total)
    upto = 0.0
    for entry in items:
        upto += entry[weight_idx]
        if x <= upto:
            return entry
    return items[-1]


def make_rows(n_per_province: int = cfg.MAX_LISTINGS_PER_PROVINCE) -> list[dict]:
    rng = random.Random(SEED)
    rows: list[dict] = []

    for province in cfg.PROVINCES:
        prov_eff = TRUE_PROVINCE_GAP if province == "Antalya" else 0.0
        made = 0
        guard = 0
        while made < n_per_province and guard < n_per_province * 40:
            guard += 1
            brand, model, brand_eff, _, (y_min, y_max) = weighted(rng, MODELS, 3)

            # Baujahr: Schwerpunkt 2008-2014, lange Schwanz nach unten
            year = int(round(rng.gauss(2011, 3.4)))
            if not (y_min <= year <= y_max):
                continue  # Modell wurde in diesem Jahr nicht gebaut
            age = 2026 - year
            # Laufleistung waechst mit dem Alter, stark streuend
            km = int(max(45_000, min(520_000,
                                     rng.gauss(13_500 * age + 30_000, 48_000))))

            log_price = (
                math.log(TRUE_BASE_PRICE)
                + TRUE_YEAR_COEF * (year - 2010)
                + TRUE_KM_COEF * (math.log(km) - math.log(200_000))
                + brand_eff
                + prov_eff
                + rng.gauss(0, NOISE_SD)
            )
            price = math.exp(log_price)

            # Preisdeckel der Erhebung spiegeln
            if price > cfg.PRICE_CEILING_TL or price < 60_000:
                continue
            price = int(round(price, -3))

            # Schadenshistorie (tramer): haeufig, aber meist leicht
            r = rng.random()
            if r < 0.30:
                damage = "Ağır Hasar Kayıtlı : Hayır | Boya-değişen : Belirtilmemiş"
            elif r < 0.62:
                damage = (f"Ağır Hasar Kayıtlı : Hayır | Boya-değişen : "
                          f"{rng.randint(1, 5)} parça boyalı")
            elif r < 0.78:
                damage = (f"Ağır Hasar Kayıtlı : Hayır | Boya-değişen : "
                          f"{rng.randint(1, 4)} parça değişen")
            elif r < 0.90:
                damage = "Tramer Kaydı : %d TL" % (rng.randint(8, 90) * 1000)
            else:
                damage = "Ağır Hasar Kayıtlı : Evet | Tramer Kaydı : %d TL" % (
                    rng.randint(90, 400) * 1000)

            day = rng.randint(1, 21)
            rows.append({
                "province": province,
                "brand": brand,
                "model": model,
                "year": year,
                "km": km,
                "price_tl": price,
                "city": CITY_TR[province],
                "district": rng.choice(DISTRICTS[province]),
                "fuel": weighted(rng, FUELS)[0],
                "transmission": weighted(rng, TRANS)[0],
                "damage_record": damage,
                "listing_date": f"{day} {TR_MONTHS[7]} 2026",
                "url": f"https://www.arabam.com/ikinci-el/SYNTHETIC/ilan/{rng.randint(10**7, 10**8)}",
            })
            made += 1
    return rows


def main():
    rows = make_rows()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} SYNTHETISCHE Datensaetze -> {OUT}")
    print("Eingebaute Parameter:")
    print(f"  Jahreskoeffizient : {TRUE_YEAR_COEF:+.4f} (log-Preis je Modelljahr)")
    print(f"  km-Elastizitaet   : {TRUE_KM_COEF:+.4f}")
    print(f"  Provinz-Gap       : {TRUE_PROVINCE_GAP:+.4f} (Antalya vs. Izmir)")


if __name__ == "__main__":
    main()
