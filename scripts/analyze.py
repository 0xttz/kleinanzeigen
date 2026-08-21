#!/usr/bin/env python3
"""Auswertung des tuerkischen Gebrauchtwagenmarkts (Izmir / Antalya).

Laeuft gegen jede CSV im Schema von scripts/scrape_arabam.py.

    python3 scripts/analyze.py --input data/listings.csv
    python3 scripts/analyze.py --input data/listings_CALIBRATION.csv

Erzeugt: charts/*.png und data/results.json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, str(Path(__file__).parent))
import config as cfg

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "charts"

# Palette: Slots 1-3 der validierten kategorialen Palette (all-pairs geprueft)
C_IZMIR, C_ANTALYA, C_ACCENT = "#2a78d6", "#eb6834", "#1baf7a"
C_INK, C_MUTED, C_GRID = "#0b0b0b", "#52514e", "#dedddb"
C_SURFACE = "#fcfcfb"
PROV_COLOR = {"Izmir": C_IZMIR, "Antalya": C_ANTALYA}

plt.rcParams.update({
    "figure.facecolor": C_SURFACE, "axes.facecolor": C_SURFACE,
    "savefig.facecolor": C_SURFACE, "font.size": 10,
    "axes.edgecolor": C_GRID, "axes.labelcolor": C_INK,
    "text.color": C_INK, "xtick.color": C_MUTED, "ytick.color": C_MUTED,
    "axes.grid": True, "grid.color": C_GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
})

WATERMARK = None  # wird gesetzt, wenn Kalibrierungsdaten geladen werden


def _fmt_tl(x, _pos=None):
    return f"{x/1000:,.0f}k".replace(",", ".")


def finish(fig, path: Path, watermark: bool = True):
    """Speichert die Figur. watermark=False fuer Charts, die gar keine
    Inseratsdaten verwenden (reine Kostenrechnung)."""
    if WATERMARK and watermark:
        fig.text(0.5, 0.5, WATERMARK, fontsize=26, color="#c8241f", alpha=0.13,
                 ha="center", va="center", rotation=24, weight="bold", zorder=99)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  -> {path.relative_to(ROOT)}")


# --------------------------------------------------------------------------
# Laden und Aufbereiten
# --------------------------------------------------------------------------
def load(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path)
    for col in ("year", "km", "price_tl"):
        d[col] = pd.to_numeric(d[col], errors="coerce")
    d = d.dropna(subset=["price_tl", "year", "km"])
    d = d[(d.price_tl <= cfg.PRICE_CEILING_TL) & (d.price_tl > 20_000)]
    d = d[(d.year.between(1990, 2027)) & (d.km.between(1_000, 900_000))]
    d["year"] = d.year.astype(int)
    d["km"] = d.km.astype(int)
    d["price_tl"] = d.price_tl.astype(int)
    d["age"] = 2026 - d.year
    d["model_full"] = d.brand.astype(str).str.strip() + " " + d.model.astype(str).str.strip()

    dr = d.get("damage_record", pd.Series("", index=d.index)).fillna("").astype(str)
    d["heavy_damage"] = dr.str.contains(r"Ağır Hasar[^:]*:\s*Evet", case=False, regex=True)
    d["tramer_tl"] = dr.str.extract(r"Tramer[^:]*:\s*([\d.]+)", expand=False) \
                       .str.replace(".", "", regex=False).astype(float)
    d["hat_schaden_info"] = dr.str.len() > 0
    return d.reset_index(drop=True)


def pctl(s: pd.Series, q: float) -> float:
    return float(np.percentile(s.values, q))


# --------------------------------------------------------------------------
# 1 Preisverteilung
# --------------------------------------------------------------------------
def verteilung(d: pd.DataFrame) -> dict:
    out = {}
    for prov, g in d.groupby("province"):
        out[prov] = {
            "n": int(len(g)),
            "p10_tl": pctl(g.price_tl, 10), "p25_tl": pctl(g.price_tl, 25),
            "median_tl": pctl(g.price_tl, 50), "p75_tl": pctl(g.price_tl, 75),
            "mean_tl": float(g.price_tl.mean()),
            "median_year": int(g.year.median()), "median_km": int(g.km.median()),
        }
        for k in ("p10", "p25", "median", "p75", "mean"):
            out[prov][f"{k}_eur"] = out[prov][f"{k}_tl"] / cfg.EUR_TRY

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    bins = np.linspace(d.price_tl.min(), cfg.PRICE_CEILING_TL, 34)
    for ax, (prov, g) in zip(axes, d.groupby("province")):
        ax.hist(g.price_tl, bins=bins, color=PROV_COLOR[prov], alpha=0.85,
                edgecolor=C_SURFACE, linewidth=0.8)
        st = out[prov]
        for key, style, lbl in (("median_tl", "-", "Median"),
                                ("p25_tl", "--", "p25"), ("p10_tl", ":", "p10")):
            ax.axvline(st[key], color=C_INK, linestyle=style, linewidth=1.4)
            ax.annotate(f"{lbl} {st[key]/1000:.0f}k", xy=(st[key], ax.get_ylim()[1]*0.94),
                        xytext=(4, 0), textcoords="offset points", fontsize=8.5,
                        color=C_INK, rotation=90, va="top")
        ax.set_title(f"{prov}  (n={st['n']})", loc="left", fontsize=11, weight="bold")
        ax.set_xlabel("Inseratspreis (TL)")
        ax.xaxis.set_major_formatter(FuncFormatter(_fmt_tl))
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Anzahl Inserate")
    fig.suptitle(f"Preisverteilung im guenstigen Segment (Deckel {cfg.PRICE_CEILING_TL/1000:.0f}k TL)",
                 x=0.011, ha="left", fontsize=12.5, weight="bold")
    finish(fig, CHARTS / "01_preisverteilung.png")
    return out


# --------------------------------------------------------------------------
# 2 Preis vs. Baujahr und Laufleistung
# --------------------------------------------------------------------------
def regression(d: pd.DataFrame) -> dict:
    y = np.log(d.price_tl.values)
    prov_a = (d.province == "Antalya").astype(float).values
    X = np.column_stack([np.ones(len(d)), d.year.values - 2010,
                         np.log(d.km.values) - math.log(200_000), prov_a])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(d) - X.shape[1]
    sigma2 = float(resid @ resid) / dof
    se = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - float(resid @ resid) / float(((y - y.mean()) ** 2).sum())

    # mit Modell-Fixeffekten (kontrolliert die Modellzusammensetzung)
    M = pd.get_dummies(d.model_full, drop_first=True).astype(float).values
    X2 = np.column_stack([X, M])
    beta2, *_ = np.linalg.lstsq(X2, y, rcond=None)
    resid2 = y - X2 @ beta2
    dof2 = len(d) - X2.shape[1]
    se2 = np.sqrt(np.diag(float(resid2 @ resid2) / dof2 * np.linalg.pinv(X2.T @ X2)))
    r2_2 = 1 - float(resid2 @ resid2) / float(((y - y.mean()) ** 2).sum())

    res = {
        "n": int(len(d)), "r2": r2, "r2_mit_modell_fe": r2_2,
        "jahr_koef": float(beta[1]), "jahr_se": float(se[1]),
        "logkm_koef": float(beta[2]), "logkm_se": float(se[2]),
        "antalya_koef": float(beta[3]), "antalya_se": float(se[3]),
        "jahr_koef_fe": float(beta2[1]), "logkm_koef_fe": float(beta2[2]),
        "antalya_koef_fe": float(beta2[3]), "antalya_se_fe": float(se2[3]),
    }

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    for prov, g in d.groupby("province"):
        axes[0].scatter(g.year, g.price_tl, s=13, alpha=0.42,
                        color=PROV_COLOR[prov], edgecolors="none", label=prov)
        axes[1].scatter(g.km / 1000, g.price_tl, s=13, alpha=0.42,
                        color=PROV_COLOR[prov], edgecolors="none", label=prov)

    # Regressionslinien: jeweils andere Variable auf dem Median gehalten
    yr = np.arange(d.year.min(), d.year.max() + 1)
    fit_y = np.exp(beta[0] + beta[1]*(yr-2010)
                   + beta[2]*(math.log(d.km.median())-math.log(200_000)))
    axes[0].plot(yr, fit_y, color=C_INK, linewidth=2,
                 label=f"OLS: {beta[1]*100:+.1f} %/Jahr")
    kms = np.linspace(max(d.km.min(), 20_000), d.km.max(), 60)
    fit_k = np.exp(beta[0] + beta[1]*(d.year.median()-2010)
                   + beta[2]*(np.log(kms)-math.log(200_000)))
    axes[1].plot(kms/1000, fit_k, color=C_INK, linewidth=2,
                 label=f"OLS-Elastizitaet {beta[2]:.2f}")

    axes[0].set_xlabel("Baujahr"); axes[1].set_xlabel("Laufleistung (Tsd. km)")
    from matplotlib.ticker import MaxNLocator
    axes[0].xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))
    for ax in axes:
        ax.set_ylabel("Preis (TL)")
        ax.yaxis.set_major_formatter(FuncFormatter(_fmt_tl))
        ax.legend(frameon=False, fontsize=9, loc="upper left" if ax is axes[0] else "upper right")
    fig.suptitle(f"Preis vs. Baujahr und Laufleistung   (log-lineares OLS, R²={r2:.2f})",
                 x=0.011, ha="left", fontsize=12.5, weight="bold")
    finish(fig, CHARTS / "02_preis_jahr_km.png")
    return res


# --------------------------------------------------------------------------
# 3 Wer dominiert die untersten 20 %?
# --------------------------------------------------------------------------
def bottom20(d: pd.DataFrame) -> dict:
    cut = pctl(d.price_tl, 20)
    b = d[d.price_tl <= cut]
    share = (b.model_full.value_counts(normalize=True) * 100).round(1)
    counts = b.model_full.value_counts()
    top = [{"modell": m, "n": int(counts[m]), "anteil_pct": float(share[m]),
            "median_preis_tl": float(b[b.model_full == m].price_tl.median()),
            "median_jahr": int(b[b.model_full == m].year.median()),
            "median_km": int(b[b.model_full == m].km.median())}
           for m in counts.head(12).index]
    res = {"schwelle_p20_tl": cut, "schwelle_p20_eur": cut / cfg.EUR_TRY,
           "n": int(len(b)), "top_modelle": top,
           "median_jahr": int(b.year.median()), "median_km": int(b.km.median()),
           "marken_anteil": (b.brand.value_counts(normalize=True) * 100).round(1).head(8).to_dict()}

    sel = top[:10][::-1]
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    ypos = np.arange(len(sel))
    ax.barh(ypos, [s["anteil_pct"] for s in sel], color=C_IZMIR, height=0.68)
    ax.set_yticks(ypos, [s["modell"] for s in sel], fontsize=9.5)
    for i, s in enumerate(sel):
        ax.annotate(f"{s['anteil_pct']:.1f} %   (Bj. {s['median_jahr']}, "
                    f"{s['median_km']/1000:.0f}k km, {s['median_preis_tl']/1000:.0f}k TL)",
                    xy=(s["anteil_pct"], i), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color=C_MUTED)
    ax.set_xlim(0, max(s["anteil_pct"] for s in sel) * 1.85)
    ax.set_xlabel("Anteil an den untersten 20 % der Preise (%)")
    ax.grid(axis="y", visible=False)
    fig.suptitle(f"Was das Billigsegment traegt  (Preise <= {cut/1000:.0f}k TL, n={len(b)})",
                 x=0.011, ha="left", fontsize=12.5, weight="bold")
    finish(fig, CHARTS / "03_bottom20_modelle.png")
    return res


# --------------------------------------------------------------------------
# 4 Shortlist "guenstig und fahrbar"
# --------------------------------------------------------------------------
def shortlist(d: pd.DataFrame, n: int = 10) -> list[dict]:
    c = d[~d.heavy_damage].copy()
    c = c[(c.tramer_tl.isna()) | (c.tramer_tl <= 50_000)]
    c = c[(c.age <= 18) & (c.km <= 300_000)]
    if len(c) < n:
        c = d[~d.heavy_damage].copy()

    def rank(s, invert=False):
        r = s.rank(pct=True)
        return (1 - r) if invert else r

    # niedriger Score = besser: guenstig, jung, wenig km
    c["score"] = (0.45 * rank(c.price_tl) + 0.30 * rank(c.age) + 0.25 * rank(c.km))
    best = c.nsmallest(n, "score")
    return [{
        "rang": i, "province": r.province, "modell": r.model_full, "jahr": int(r.year),
        "km": int(r.km), "preis_tl": int(r.price_tl), "preis_eur": round(r.price_tl / cfg.EUR_TRY),
        "kraftstoff": r.get("fuel"), "getriebe": r.get("transmission"),
        "ort": f"{r.get('city')}/{r.get('district')}", "schaden": r.get("damage_record"),
        "url": r.get("url"),
    } for i, (_, r) in enumerate(best.iterrows(), 1)]


# --------------------------------------------------------------------------
# 5+6 Flip-Szenario und Break-even
# --------------------------------------------------------------------------
KM_BINS = [0, 150_000, 250_000, 350_000, 10**9]
KM_LABELS = ["<150k", "150-250k", "250-350k", ">350k"]


def buckets(d: pd.DataFrame, min_n: int = 8) -> pd.DataFrame:
    b = d.copy()
    b["jahr_bin"] = (b.year // 3) * 3
    b["km_bin"] = pd.cut(b.km, KM_BINS, labels=KM_LABELS)
    g = b.groupby(["model_full", "jahr_bin", "km_bin"], observed=True)["price_tl"]
    agg = g.agg(n="count", p25=lambda s: np.percentile(s, 25),
                median="median", p75=lambda s: np.percentile(s, 75))
    return agg[agg.n >= min_n].reset_index()


def flip_kosten(kaufpreis: float) -> dict:
    return cfg.kaufnebenkosten(kaufpreis, plakawechsel=True)


def flip(kaufpreis: float, verkaufsbasis: float, rabatt: float = cfg.HAGGLING_DISCOUNT) -> dict:
    """Nettokosten der Zwei-Wochen-Haltung in TL."""
    kosten = flip_kosten(kaufpreis)
    erloes = verkaufsbasis * (1 + cfg.MARKTDRIFT_14T) * (1 - rabatt)
    netto = kaufpreis - erloes + sum(kosten.values())
    return {"kaufpreis_tl": kaufpreis, "verkaufsbasis_tl": verkaufsbasis,
            "erloes_tl": erloes, "nebenkosten_tl": sum(kosten.values()),
            "nebenkosten_detail": kosten, "netto_tl": netto,
            "netto_eur": netto / cfg.EUR_TRY}


def breakeven_rabatt(kaufpreis: float, verkaufsbasis: float,
                     ziel_eur: float = cfg.RENTAL_BENCHMARK_EUR) -> float:
    """Rabatt d, bei dem die Nettokosten exakt dem Mietbenchmark entsprechen."""
    c = sum(flip_kosten(kaufpreis).values())
    noetiger_erloes = kaufpreis + c - ziel_eur * cfg.EUR_TRY
    return 1 - noetiger_erloes / (verkaufsbasis * (1 + cfg.MARKTDRIFT_14T))


def szenario(d: pd.DataFrame) -> dict:
    bk = buckets(d)
    if bk.empty:
        return {"fehler": "keine Buckets mit ausreichender Besetzung"}

    zeilen = []
    for _, r in bk.iterrows():
        a = flip(r.p25, r["median"])          # Auftragsvariante: kaufe p25, verkaufe Median
        b = flip(r["median"], r["median"])    # realistisch: kaufe zum Marktpreis
        zeilen.append({
            "modell": r.model_full, "jahr_bin": int(r.jahr_bin), "km_bin": str(r.km_bin),
            "n": int(r.n), "p25_tl": float(r.p25), "median_tl": float(r["median"]),
            "spread_pct": float(r["median"] / r.p25 - 1) * 100,
            "A_netto_eur": a["netto_eur"], "B_netto_eur": b["netto_eur"],
            "A_breakeven_rabatt": breakeven_rabatt(r.p25, r["median"]),
            "B_breakeven_rabatt": breakeven_rabatt(r["median"], r["median"]),
        })
    t = pd.DataFrame(zeilen)

    # repraesentativer Fall: Bucket mit dem medianen p25-Preis
    rep = t.iloc[(t.p25_tl - t.p25_tl.median()).abs().argsort().iloc[0]]
    rep_a = flip(rep.p25_tl, rep.median_tl)
    rep_b = flip(rep.median_tl, rep.median_tl)

    res = {
        "n_buckets": int(len(t)),
        "spread_p25_median_pct_median": float(t.spread_pct.median()),
        "A_netto_eur_median": float(t.A_netto_eur.median()),
        "A_netto_eur_p25": float(np.percentile(t.A_netto_eur, 25)),
        "A_netto_eur_p75": float(np.percentile(t.A_netto_eur, 75)),
        "B_netto_eur_median": float(t.B_netto_eur.median()),
        "A_anteil_unter_benchmark_pct": float((t.A_netto_eur < cfg.RENTAL_BENCHMARK_EUR).mean()*100),
        "B_anteil_unter_benchmark_pct": float((t.B_netto_eur < cfg.RENTAL_BENCHMARK_EUR).mean()*100),
        "A_breakeven_rabatt_median": float(t.A_breakeven_rabatt.median()),
        "B_breakeven_rabatt_median": float(t.B_breakeven_rabatt.median()),
        "repraesentativ": {
            "modell": rep.modell, "jahr_bin": int(rep.jahr_bin), "km_bin": rep.km_bin,
            "n": int(rep.n), "p25_tl": float(rep.p25_tl), "median_tl": float(rep.median_tl),
            "A": rep_a, "B": rep_b,
            "A_breakeven_rabatt": float(rep.A_breakeven_rabatt),
            "B_breakeven_rabatt": float(rep.B_breakeven_rabatt),
        },
    }
    _chart_wasserfall(rep_a, rep_b, rep)
    _chart_breakeven(rep, t)
    return res


def _wasserfall_posten(kaufpreis: float, verkaufsbasis: float,
                       rabatt: float = cfg.HAGGLING_DISCOUNT) -> list[tuple]:
    """Zerlegt die Nettokosten in additive Komponenten (Summe = Nettokosten)."""
    k = flip_kosten(kaufpreis)
    drift = cfg.MARKTDRIFT_14T
    posten = []
    spread = kaufpreis - verkaufsbasis
    if abs(spread) > 1:
        posten.append(("Einkauf unter\nMarkt (p25)", spread / cfg.EUR_TRY, C_ACCENT))
    posten += [
        ("Markt-\ndrift", -verkaufsbasis * drift / cfg.EUR_TRY, C_ACCENT),
        (f"Verhandlungs-\nabschlag {rabatt*100:.0f} %",
         verkaufsbasis * (1 + drift) * rabatt / cfg.EUR_TRY, C_IZMIR),
        ("Noter\n+ Harç", (k["noter_dienstleistung"] + k["noter_harc"]) / cfg.EUR_TRY, C_IZMIR),
        ("Ruhsat\n+ Plaka",
         (k["tescil_belgesi"] + k.get("plaka_basim", 0)) / cfg.EUR_TRY, C_IZMIR),
        ("Versich.\n14 Tage", k["trafik_sigorta_pro_rata"] / cfg.EUR_TRY, C_IZMIR),
    ]
    return posten


def _draw_wasserfall(ax, posten: list[tuple], titel: str):
    lauf = 0.0
    for i, (lbl, val, col) in enumerate(posten):
        ax.bar(i, val, bottom=lauf, color=col, width=0.6,
               edgecolor=C_SURFACE, linewidth=1.2)
        ende = lauf + val
        ax.annotate(f"{val:+,.0f}".replace(",", "."),
                    xy=(i, max(ende, lauf)), xytext=(0, 5),
                    textcoords="offset points", ha="center", fontsize=8.8,
                    color=C_INK, weight="bold")
        if i < len(posten) - 1:
            ax.plot([i + 0.3, i + 1 - 0.3], [lauf + val, lauf + val],
                    color=C_MUTED, linewidth=0.9, linestyle=":")
        lauf += val
    n = len(posten)
    ax.bar(n, lauf, color=C_INK, width=0.6)
    ax.annotate(f"{lauf:,.0f} EUR".replace(",", "."), xy=(n, max(lauf, 0)),
                xytext=(0, 7), textcoords="offset points",
                ha="center", fontsize=11, weight="bold", color=C_INK)
    ax.axhline(cfg.RENTAL_BENCHMARK_EUR, color="#c8241f", linewidth=1.7, linestyle="--")
    ax.axhline(0, color=C_MUTED, linewidth=1)
    ax.set_xticks(range(n + 1), [p[0] for p in posten] + ["NETTO\n14 Tage"],
                  fontsize=8.4)
    ax.tick_params(axis="x", labelrotation=0)
    ax.grid(axis="x", visible=False)
    ax.set_title(titel, loc="left", fontsize=10.5, weight="bold")
    return lauf


def _chart_wasserfall(a: dict, b: dict, rep):
    """Wasserfall auf der Netto-Skala: der Kaufpreis selbst hebt sich weitgehend auf,
    sichtbar bleibt nur, was am Ende wirklich Geld kostet."""
    pa = _wasserfall_posten(rep.p25_tl, rep.median_tl)
    pb = _wasserfall_posten(rep.median_tl, rep.median_tl)
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.4), sharey=True)
    _draw_wasserfall(axes[0], pa, "A  Kauf zu p25, Verkauf zum Median")
    _draw_wasserfall(axes[1], pb, "B  Kauf und Verkauf zum Median")
    lo = min(ax.get_ylim()[0] for ax in axes) * 1.12
    hi = max(cfg.RENTAL_BENCHMARK_EUR * 1.25, max(ax.get_ylim()[1] for ax in axes))
    for ax in axes:
        ax.set_ylim(lo, hi)
        ax.annotate("Mietwagen 1.000 EUR", xy=(0.98, cfg.RENTAL_BENCHMARK_EUR),
                    xycoords=("axes fraction", "data"), xytext=(0, 6),
                    textcoords="offset points", fontsize=9, color="#c8241f",
                    weight="bold", ha="right")
    axes[0].set_ylabel("EUR (Kurs 56 TL)")
    fig.suptitle(
        f"Woraus die 14 Tage wirklich bestehen — {rep.modell}, Bj. {int(rep.jahr_bin)}+, "
        f"{rep.km_bin} km  (Kaufpreis {rep.median_tl/1000:.0f}k TL)",
        x=0.011, ha="left", fontsize=12.5, weight="bold")
    fig.text(0.011, 0.005,
             "Gruen = entlastet, Blau = belastet. Der Kaufpreis selbst taucht nicht auf: "
             "er kehrt beim Wiederverkauf fast vollstaendig zurueck.",
             fontsize=8.8, color=C_MUTED)
    finish(fig, CHARTS / "04_flip_wasserfall.png")


def _chart_breakeven(rep, t: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8))
    ax = axes[0]
    ds = np.linspace(0, 0.40, 160)
    for basis, kauf, col, lbl in ((rep.median_tl, rep.p25_tl, C_IZMIR, "A  Kauf zu p25"),
                                  (rep.median_tl, rep.median_tl, C_ANTALYA, "B  Kauf zum Median")):
        netto = [flip(kauf, basis, rabatt=x)["netto_eur"] for x in ds]
        ax.plot(ds * 100, netto, color=col, linewidth=2.2, label=lbl)
        be = breakeven_rabatt(kauf, basis)
        if 0 <= be <= 0.40:
            ax.plot(be * 100, cfg.RENTAL_BENCHMARK_EUR, "o", color=col, markersize=9,
                    markeredgecolor=C_SURFACE, markeredgewidth=2)
            ax.annotate(f"{be*100:.1f} %", xy=(be*100, cfg.RENTAL_BENCHMARK_EUR),
                        xytext=(6, -16), textcoords="offset points",
                        fontsize=9.5, weight="bold", color=col)
    ax.axhline(cfg.RENTAL_BENCHMARK_EUR, color="#c8241f", linestyle="--", linewidth=1.6)
    ax.annotate("Mietwagen 1.000 EUR", xy=(0.55, cfg.RENTAL_BENCHMARK_EUR), xytext=(0, 6),
                textcoords="offset points", fontsize=9, color="#c8241f", weight="bold")
    ax.axvline(cfg.HAGGLING_DISCOUNT * 100, color=C_MUTED, linestyle=":", linewidth=1.4)
    ax.annotate("Basisannahme 5 %", xy=(cfg.HAGGLING_DISCOUNT*100, ax.get_ylim()[0]),
                xytext=(5, 12), textcoords="offset points", fontsize=8.8, color=C_MUTED)
    ax.set_xlabel("Wiederverkaufsabschlag (%)"); ax.set_ylabel("Nettokosten 14 Tage (EUR)")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title("Sensitivitaet: ab welchem Abschlag kippt es?", loc="left",
                 fontsize=10.5, weight="bold")

    ax2 = axes[1]
    lo = min(t.A_netto_eur.min(), t.B_netto_eur.min())
    hi = max(t.A_netto_eur.max(), t.B_netto_eur.max(), cfg.RENTAL_BENCHMARK_EUR * 1.05)
    gbins = np.linspace(lo, hi, 30)
    ax2.hist(t.A_netto_eur, bins=gbins, color=C_IZMIR, alpha=0.8, label="A  Kauf zu p25",
             edgecolor=C_SURFACE, linewidth=0.8)
    ax2.hist(t.B_netto_eur, bins=gbins, color=C_ANTALYA, alpha=0.72, label="B  Kauf zum Median",
             edgecolor=C_SURFACE, linewidth=0.8)
    ax2.annotate("Mietwagen\n1.000 EUR", xy=(cfg.RENTAL_BENCHMARK_EUR, ax2.get_ylim()[1]),
                 xytext=(-6, -6), textcoords="offset points", fontsize=8.8,
                 color="#c8241f", weight="bold", ha="right", va="top")
    ax2.axvline(cfg.RENTAL_BENCHMARK_EUR, color="#c8241f", linestyle="--", linewidth=1.6)
    ax2.set_xlabel("Nettokosten 14 Tage (EUR)"); ax2.set_ylabel(f"Anzahl Buckets (n={len(t)})")
    ax2.legend(frameon=False, fontsize=9)
    ax2.set_title("Streuung ueber alle Modell/Jahr/km-Buckets", loc="left",
                  fontsize=10.5, weight="bold")
    ax2.grid(axis="x", visible=False)
    fig.suptitle("Break-even gegen den Mietwagen-Benchmark", x=0.011, ha="left",
                 fontsize=12.5, weight="bold")
    finish(fig, CHARTS / "05_breakeven.png")


# --------------------------------------------------------------------------
# 6b Preisniveau-Sensitivitaet (unabhaengig von der Stichprobe)
# --------------------------------------------------------------------------
def gleichstand_kaufpreis(rabatt: float = cfg.HAGGLING_DISCOUNT,
                          ziel_eur: float = cfg.RENTAL_BENCHMARK_EUR) -> float:
    """Kaufpreis, bei dem die Nettokosten genau dem Mietbenchmark entsprechen.

    netto(P) = P - P*(1+drift)*(1-rabatt) + C(P) = Ziel,
    mit C(P) = fix + max(1.000 TL; 0,002*P). Beide Aeste werden geloest;
    zurueckgegeben wird die gueltige Wurzel (inf, falls es keine gibt).
    """
    drift = cfg.MARKTDRIFT_14T
    a = 1 - (1 + drift) * (1 - rabatt)
    fix = (cfg.NOTAR_DIENSTLEISTUNG_TL + cfg.TESCIL_BELGESI_TL
           + cfg.PLAKA_BASIM_TL + cfg.versicherung_pro_rata())
    ziel_tl = ziel_eur * cfg.EUR_TRY
    schwelle = cfg.NOTAR_HARC_MIN_TL / cfg.NOTAR_HARC_RATE  # 500.000 TL
    if a <= 0:
        return float("inf")
    p1 = (ziel_tl - fix - cfg.NOTAR_HARC_MIN_TL) / a          # Mindestharç greift
    if 0 < p1 <= schwelle:
        return p1
    p2 = (ziel_tl - fix) / (a + cfg.NOTAR_HARC_RATE)          # 2-Promille-Harç greift
    return p2 if p2 > schwelle else float("inf")


def preisniveau(d: pd.DataFrame | None = None) -> dict:
    """Wie haengt das Ergebnis allein vom Kaufpreisniveau ab?

    Diese Rechnung braucht keine Inseratsdaten: Sie zeigt, welcher
    Wiederverkaufsabschlag bei welchem Kaufpreis noetig ist, damit die
    Zwei-Wochen-Haltung genauso teuer wird wie der Mietwagen fuer 1.000 EUR.
    """
    preise = np.arange(100_000, 620_000, 5_000, dtype=float)
    be = np.array([breakeven_rabatt(p, p) for p in preise])
    netto5 = np.array([flip(p, p)["netto_eur"] for p in preise])

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.6))
    ax = axes[0]
    ax.plot(preise / 1000, be * 100, color=C_IZMIR, linewidth=2.4)
    ax.fill_between(preise / 1000, 0, be * 100, color=C_IZMIR, alpha=0.12)
    ax.axhline(cfg.HAGGLING_DISCOUNT * 100, color="#c8241f", linestyle="--", linewidth=1.6)
    ax.annotate("angenommener Abschlag 5 %", xy=(0.03, cfg.HAGGLING_DISCOUNT * 100),
                xycoords=("axes fraction", "data"), xytext=(0, 6),
                textcoords="offset points", fontsize=9, color="#c8241f", weight="bold")
    ax.set_xlabel("Kaufpreis (Tsd. TL)")
    ax.set_ylabel("Break-even-Abschlag (%)")
    ax.set_title("Ab welchem Wertverlust lohnt der Mietwagen?", loc="left",
                 fontsize=10.5, weight="bold")
    for pv in (200_000, 350_000, 500_000):
        b = breakeven_rabatt(pv, pv)
        ax.plot(pv / 1000, b * 100, "o", color=C_INK, markersize=7,
                markeredgecolor=C_SURFACE, markeredgewidth=2)
        ax.annotate(f"{pv/1000:.0f}k TL: {b*100:.1f} %", xy=(pv / 1000, b * 100),
                    xytext=(6, 8), textcoords="offset points", fontsize=9,
                    color=C_INK, weight="bold")

    ax2 = axes[1]
    ax2.plot(preise / 1000, netto5, color=C_ANTALYA, linewidth=2.4)
    ax2.axhline(cfg.RENTAL_BENCHMARK_EUR, color="#c8241f", linestyle="--", linewidth=1.6)
    ax2.annotate("Mietwagen 1.000 EUR", xy=(0.03, cfg.RENTAL_BENCHMARK_EUR),
                 xycoords=("axes fraction", "data"), xytext=(0, 6),
                 textcoords="offset points", fontsize=9, color="#c8241f", weight="bold")
    kreuz = gleichstand_kaufpreis()
    if preise[0] <= kreuz <= preise[-1]:
        ax2.axvline(kreuz / 1000, color=C_MUTED, linestyle=":", linewidth=1.4)
        ax2.annotate(f"Gleichstand bei\n{kreuz/1000:.0f}k TL",
                     xy=(kreuz / 1000, cfg.RENTAL_BENCHMARK_EUR),
                     xytext=(8, 30), textcoords="offset points", fontsize=9.5,
                     color=C_INK, weight="bold")
    else:
        ax2.annotate(
            "Im gesamten Segment kein Gleichstand.\n"
            f"Rechnerisch erst bei {kreuz/1000:,.0f}k TL".replace(",", ".")
            + f" ({kreuz/cfg.EUR_TRY:,.0f} EUR)".replace(",", ".")
            + f"\n— dem {kreuz/cfg.PRICE_CEILING_TL:.1f}-fachen des 600k-Deckels.",
            xy=(0.5, 0.45), xycoords="axes fraction", fontsize=10.5,
            color=C_INK, weight="bold", ha="center")
    ax2.set_xlabel("Kaufpreis (Tsd. TL)")
    ax2.set_ylabel("Nettokosten 14 Tage (EUR)")
    ax2.set_ylim(0, cfg.RENTAL_BENCHMARK_EUR * 1.18)
    ax2.set_title("Nettokosten bei 5 % Wiederverkaufsabschlag", loc="left",
                  fontsize=10.5, weight="bold")
    fig.suptitle("Alles haengt am Kaufpreisniveau (Rechnung ohne Inseratsdaten)",
                 x=0.011, ha="left", fontsize=12.5, weight="bold")
    finish(fig, CHARTS / "06_preisniveau.png", watermark=False)

    return {
        "gleichstand_kaufpreis_tl": float(kreuz),
        "gleichstand_kaufpreis_eur": float(kreuz) / cfg.EUR_TRY,
        "gleichstand_ueber_deckel": bool(kreuz > cfg.PRICE_CEILING_TL),
        "netto_eur_bei_200k_5pct": float(flip(200_000, 200_000)["netto_eur"]),
        "netto_eur_bei_500k_5pct": float(flip(500_000, 500_000)["netto_eur"]),
        "breakeven_bei_200k_pct": float(breakeven_rabatt(200_000, 200_000) * 100),
        "breakeven_bei_350k_pct": float(breakeven_rabatt(350_000, 350_000) * 100),
        "breakeven_bei_500k_pct": float(breakeven_rabatt(500_000, 500_000) * 100),
        "netto_eur_bei_350k_5pct": float(flip(350_000, 350_000)["netto_eur"]),
        "nebenkosten_tl_bei_350k": float(sum(flip_kosten(350_000).values())),
    }


# --------------------------------------------------------------------------
# 7 Izmir vs. Antalya
# --------------------------------------------------------------------------
def provinzvergleich(d: pd.DataFrame, reg: dict) -> dict:
    iz, an = d[d.province == "Izmir"], d[d.province == "Antalya"]
    roh = float(an.price_tl.median() / iz.price_tl.median() - 1)
    adj = reg["antalya_koef_fe"]
    se = reg["antalya_se_fe"]
    # Welcher Gap traegt einen Handel? 5 % Verhandlung + Nebenkosten
    rep_preis = float(d.price_tl.median())
    kosten_pct = sum(flip_kosten(rep_preis).values()) / rep_preis
    noetig = cfg.HAGGLING_DISCOUNT + kosten_pct
    return {
        "median_izmir_tl": float(iz.price_tl.median()),
        "median_antalya_tl": float(an.price_tl.median()),
        "roher_gap_pct": roh * 100,
        "bereinigter_gap_pct": adj * 100,
        "bereinigter_gap_se_pct": se * 100,
        "signifikant_5pct": bool(abs(adj) > 1.96 * se),
        "noetiger_gap_fuer_handel_pct": noetig * 100,
        "nebenkosten_pct_vom_preis": kosten_pct * 100,
        "traegt_arbitrage": bool(adj > noetig),
    }


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/listings.csv")
    ap.add_argument("--out", default="data/results.json")
    args = ap.parse_args()

    path = ROOT / args.input
    if not path.exists():
        sys.exit(f"Eingabedatei fehlt: {path}")

    global WATERMARK
    if "CALIBRATION" in path.name.upper() or "SYNTH" in path.name.upper():
        WATERMARK = "SYNTHETISCHE KALIBRIERUNGSDATEN\nKEINE ECHTEN MARKTDATEN"
        print("!! Kalibrierungsdatensatz — Ergebnisse sind KEINE Marktaussagen !!\n")

    CHARTS.mkdir(exist_ok=True)
    d = load(path)
    print(f"{len(d)} Inserate geladen aus {path.name}\n")

    print("Charts:")
    res = {
        "quelle": path.name,
        "synthetisch": WATERMARK is not None,
        "eur_try": cfg.EUR_TRY,
        "n": int(len(d)),
        "verteilung": verteilung(d),
        "regression": regression(d),
        "bottom20": bottom20(d),
    }
    res["shortlist"] = shortlist(d)
    res["flip"] = szenario(d)
    res["preisniveau"] = preisniveau(d)
    res["provinzvergleich"] = provinzvergleich(d, res["regression"])

    outp = ROOT / args.out
    outp.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"\nErgebnisse -> {outp.relative_to(ROOT)}")

    v, f, p = res["verteilung"], res["flip"], res["provinzvergleich"]
    print("\n--- Kurzfassung ---")
    for prov, s in v.items():
        print(f"{prov:8s} Median {s['median_tl']:>9,.0f} TL ({s['median_eur']:>6,.0f} EUR)"
              f" | p25 {s['p25_tl']:>9,.0f} | p10 {s['p10_tl']:>9,.0f}")
    r = res["regression"]
    print(f"Regression: {r['jahr_koef']*100:+.1f} %/Baujahr, km-Elastizitaet {r['logkm_koef']:.3f}, R²={r['r2']:.2f}")
    if "fehler" not in f:
        print(f"Flip A (p25->Median): Netto {f['A_netto_eur_median']:+,.0f} EUR "
              f"| unter Benchmark in {f['A_anteil_unter_benchmark_pct']:.0f} % der Buckets")
        print(f"Flip B (Median->Median): Netto {f['B_netto_eur_median']:+,.0f} EUR "
              f"| unter Benchmark in {f['B_anteil_unter_benchmark_pct']:.0f} % der Buckets")
        print(f"Break-even-Abschlag: A {f['A_breakeven_rabatt_median']*100:.1f} % "
              f"| B {f['B_breakeven_rabatt_median']*100:.1f} %")
    pn = res["preisniveau"]
    print(f"Preisniveau: Gleichstand mit Mietwagen bei Kaufpreis {pn['gleichstand_kaufpreis_tl']:,.0f} TL"
          f" | Break-even-Abschlag bei 350k: {pn['breakeven_bei_350k_pct']:.1f} %")
    print(f"Provinz-Gap roh {p['roher_gap_pct']:+.1f} % | bereinigt {p['bereinigter_gap_pct']:+.2f} %"
          f" (SE {p['bereinigter_gap_se_pct']:.2f}) | noetig fuer Handel {p['noetiger_gap_fuer_handel_pct']:.1f} %")


if __name__ == "__main__":
    main()
