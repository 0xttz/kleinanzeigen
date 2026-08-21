#!/usr/bin/env python3
"""Hoeflicher Scraper fuer arabam.com (Gebrauchtwagen, Izmir + Antalya).

Designprinzipien:
  * robots.txt wird vor jedem Abruf geprueft (urllib.robotparser).
  * Mindestabstand 2 s zwischen zwei Netzabrufen (global, nicht pro Host-Thread).
  * Jede abgerufene Seite wird als Roh-HTML unter data/cache/ abgelegt.
    Ein erneuter Lauf liest aus dem Cache und erzeugt keinen Netzverkehr.
  * Zuerst plain requests; erst wenn arabam.com blockt (403/429/Bot-Wall),
    wird auf Playwright mit realistischen Headern umgeschaltet.
  * Harte Obergrenze von 500 Inseraten je Provinz.

Aufruf:
    python3 scripts/scrape_arabam.py                    # Listen + Detailseiten
    python3 scripts/scrape_arabam.py --no-details       # nur Listenseiten (schnell)
    python3 scripts/scrape_arabam.py --limit 100        # kleiner Testlauf
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
import re
import sys
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).parent))
import config as cfg

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
OUT_CSV = ROOT / "data" / "listings.csv"

BASE = "https://www.arabam.com"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
}

MIN_DELAY = 2.0          # Sekunden zwischen Netzabrufen (Vorgabe: ~1 Req / 2 s)
PAGE_SIZE = 50           # arabam.com: take=50 ist das Maximum der Listenansicht

CSV_FIELDS = [
    "province", "brand", "model", "year", "km", "price_tl",
    "city", "district", "fuel", "transmission", "damage_record",
    "listing_date", "url",
]

_last_fetch = 0.0


# --------------------------------------------------------------------------
# Netzwerk-Schicht
# --------------------------------------------------------------------------
class Fetcher:
    """Kapselt Cache, Ratenbegrenzung, robots.txt und den Playwright-Fallback."""

    def __init__(self, use_playwright: bool = False, offline: bool = False):
        self.offline = offline
        self.use_playwright = use_playwright
        self._session = None
        self._pw = None
        self._browser = None
        self._page = None
        self._robots = self._load_robots()
        self.net_requests = 0
        self.cache_hits = 0

    # -- robots.txt --------------------------------------------------------
    def _load_robots(self):
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(f"{BASE}/robots.txt")
        cached = CACHE_DIR / "robots.txt"
        try:
            if cached.exists():
                rp.parse(cached.read_text(encoding="utf-8", errors="replace").splitlines())
                print(f"[robots] aus Cache: {cached}")
                return rp
            if self.offline:
                print("[robots] offline und kein Cache -> Abrufe werden blockiert")
                return None
            import requests
            r = requests.get(f"{BASE}/robots.txt", headers=HEADERS, timeout=30)
            r.raise_for_status()
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cached.write_text(r.text, encoding="utf-8")
            rp.parse(r.text.splitlines())
            print(f"[robots] geladen ({len(r.text)} Bytes) und gecached")
            return rp
        except Exception as exc:                                  # pragma: no cover
            print(f"[robots] WARNUNG: nicht ladbar ({exc}).")
            return None

    def allowed(self, url: str) -> bool:
        if self._robots is None:
            # Kein robots.txt verfuegbar -> defensiv: nur mit --force weitermachen.
            return False
        return self._robots.can_fetch(USER_AGENT, url)

    # -- Cache -------------------------------------------------------------
    @staticmethod
    def _cache_path(url: str) -> Path:
        h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:20]
        return CACHE_DIR / f"{h}.html"

    # -- Abruf -------------------------------------------------------------
    def get(self, url: str) -> str | None:
        path = self._cache_path(url)
        if path.exists():
            self.cache_hits += 1
            return path.read_text(encoding="utf-8", errors="replace")
        if self.offline:
            return None
        if not self.allowed(url):
            print(f"[robots] VERBOTEN, uebersprungen: {url}")
            return None

        self._throttle()
        html = self._fetch_playwright(url) if self.use_playwright else self._fetch_requests(url)
        if html and self._looks_blocked(html):
            if not self.use_playwright:
                print("[fetch] Bot-Wall erkannt -> Umschaltung auf Playwright")
                self.use_playwright = True
                self._throttle()
                html = self._fetch_playwright(url)
            if html and self._looks_blocked(html):
                print(f"[fetch] weiterhin blockiert: {url}")
                return None
        if html:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding="utf-8")
            self.net_requests += 1
        return html

    def _throttle(self):
        global _last_fetch
        wait = MIN_DELAY - (time.monotonic() - _last_fetch)
        if wait > 0:
            time.sleep(wait)
        # kleiner Jitter -> weniger maschinelles Timing
        time.sleep(random.uniform(0.15, 0.75))
        _last_fetch = time.monotonic()

    def _fetch_requests(self, url: str) -> str | None:
        import requests
        if self._session is None:
            self._session = requests.Session()
            self._session.headers.update(HEADERS)
        try:
            r = self._session.get(url, timeout=45)
            if r.status_code in (403, 429, 503):
                print(f"[fetch] HTTP {r.status_code} bei {url}")
                return None
            r.raise_for_status()
            return r.text
        except Exception as exc:
            print(f"[fetch] Fehler bei {url}: {exc}")
            return None

    def _fetch_playwright(self, url: str) -> str | None:
        try:
            if self._page is None:
                from playwright.sync_api import sync_playwright
                self._pw = sync_playwright().start()
                self._browser = self._pw.chromium.launch(
                    headless=True,
                    args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
                )
                ctx = self._browser.new_context(
                    user_agent=USER_AGENT,
                    locale="tr-TR",
                    timezone_id="Europe/Istanbul",
                    viewport={"width": 1440, "height": 900},
                    extra_http_headers={"Accept-Language": HEADERS["Accept-Language"]},
                )
                ctx.add_init_script(
                    "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
                )
                self._page = ctx.new_page()
            self._page.goto(url, wait_until="domcontentloaded", timeout=60_000)
            # menschenaehnliches Verweilen + Scrollen (Lazy-Loading)
            self._page.wait_for_timeout(random.randint(1200, 2600))
            self._page.mouse.wheel(0, random.randint(600, 1800))
            self._page.wait_for_timeout(random.randint(700, 1500))
            return self._page.content()
        except Exception as exc:
            print(f"[playwright] Fehler bei {url}: {exc}")
            return None

    @staticmethod
    def _looks_blocked(html: str) -> bool:
        markers = ("Just a moment", "cf-browser-verification", "Access Denied",
                   "Bot Protection", "captcha", "Request unsuccessful")
        head = html[:4000].lower()
        return any(m.lower() in head for m in markers) or len(html) < 1500

    def close(self):
        for obj, meth in ((self._browser, "close"), (self._pw, "stop")):
            try:
                if obj:
                    getattr(obj, meth)()
            except Exception:
                pass


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------
def _int_or_none(text: str | None):
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def parse_list_page(html: str, province: str) -> list[dict]:
    """Zerlegt eine arabam.com-Listenseite in Inserats-Datensaetze.

    Struktur (Stand 2026): <tr class="listing-list-item"> je Inserat,
    Spalten: [0] Bild, [3] Jahr, [4] km, [6] Preis, Datum in
    td.listing-text.tac, Ort in der vorletzten Spalte.
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("tr.listing-list-item")
    out: list[dict] = []

    for row in rows:
        tds = row.find_all("td")
        if len(tds) < 7:
            continue
        rec = {k: None for k in CSV_FIELDS}
        rec["province"] = province

        # Marke + Modell + Detail-URL
        name_td = row.find("td", class_=re.compile(r"listing-modelname"))
        if name_td:
            h = name_td.find(["h2", "h3"])
            if h:
                full = " ".join(h.get_text(" ", strip=True).split())
                parts = full.split(" ", 1)
                rec["brand"] = parts[0]
                rec["model"] = parts[1] if len(parts) > 1 else None
            a = name_td.find("a", href=True)
            if a:
                rec["url"] = urljoin(BASE, a["href"])
        if not rec["url"]:
            a = row.find("a", href=True)
            if a:
                rec["url"] = urljoin(BASE, a["href"])

        def cell_text(idx):
            if idx < len(tds):
                return " ".join(tds[idx].get_text(" ", strip=True).split())
            return None

        rec["year"] = _int_or_none(cell_text(3))
        rec["km"] = _int_or_none(cell_text(4))

        price_span = row.find("span", class_=re.compile(r"listing-price"))
        rec["price_tl"] = _int_or_none(
            price_span.get_text(strip=True) if price_span else cell_text(6)
        )

        # Datum: die Jahres- und die Datumsspalte teilen sich dieselbe CSS-Klasse,
        # daher ueber das Textmuster identifizieren statt ueber die Klasse.
        for td in tds:
            txt = " ".join(td.get_text(" ", strip=True).split())
            if TR_DATE_RE.search(txt):
                rec["listing_date"] = txt
                break

        # Ort steht in der letzten bzw. vorletzten Spalte als "Stadt / Bezirk"
        for idx in (len(tds) - 1, len(tds) - 2, 8):
            txt = cell_text(idx)
            if txt and re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", txt) and not re.fullmatch(r"[\d.]+", txt):
                spans = tds[idx].find_all("span") if idx < len(tds) else []
                if len(spans) >= 2:
                    rec["city"] = spans[0].get_text(strip=True)
                    rec["district"] = spans[1].get_text(strip=True)
                else:
                    bits = [b.strip() for b in re.split(r"[/\n]", txt) if b.strip()]
                    if bits:
                        rec["city"] = bits[0]
                        rec["district"] = bits[1] if len(bits) > 1 else None
                if rec["city"]:
                    break

        # Sanity: Jahr plausibel, Preis vorhanden
        if rec["year"] and not (1970 <= rec["year"] <= 2027):
            rec["year"] = None
        if rec["price_tl"]:
            out.append(rec)

    return out


TR_MONTHS = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
             "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
TR_DATE_RE = re.compile(
    r"\d{1,2}\s+(?:" + "|".join(TR_MONTHS) + r")\s+\d{4}|\d{2}[./]\d{2}[./]\d{4}"
)


DETAIL_LABELS = {
    "yakıt tipi": "fuel",
    "yakit tipi": "fuel",
    "vites tipi": "transmission",
    "vites": "transmission",
}
DAMAGE_LABELS = ("ağır hasar", "agir hasar", "hasar kay", "tramer", "boya", "değişen", "degisen")


def parse_detail_page(html: str) -> dict:
    """Zieht Kraftstoff, Getriebe und Schadensangaben aus einer Detailseite."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    found: dict = {}
    damage_bits: list[str] = []

    # arabam.com rendert Eigenschaften als Label/Wert-Paare in <li>/<div>-Zeilen.
    for node in soup.find_all(["li", "div", "tr"]):
        txt = " ".join(node.get_text(" ", strip=True).split())
        if not txt or len(txt) > 120:
            continue
        low = txt.lower()
        for label, key in DETAIL_LABELS.items():
            if low.startswith(label) and key not in found:
                val = txt[len(label):].strip(" : ")
                if val:
                    found[key] = val
        if any(d in low for d in DAMAGE_LABELS):
            if txt not in damage_bits and len(damage_bits) < 6:
                damage_bits.append(txt)

    if damage_bits:
        found["damage_record"] = " | ".join(damage_bits)
    return found


# --------------------------------------------------------------------------
# Ablaufsteuerung
# --------------------------------------------------------------------------
def list_url(slug: str, page: int) -> str:
    return (f"{BASE}/ikinci-el/{slug}?currency=TL&maxPrice={cfg.PRICE_CEILING_TL}"
            f"&take={PAGE_SIZE}&page={page}")


def scrape(limit_per_province: int, with_details: bool, fetcher: Fetcher) -> list[dict]:
    all_rows: list[dict] = []
    for province, meta in cfg.PROVINCES.items():
        print(f"\n=== {province} (max. {limit_per_province} Inserate) ===")
        rows: list[dict] = []
        page = 1
        while len(rows) < limit_per_province and page <= 40:
            url = list_url(meta["slug"], page)
            html = fetcher.get(url)
            if not html:
                print(f"[{province}] Seite {page}: kein HTML -> Abbruch")
                break
            batch = parse_list_page(html, province)
            if not batch:
                print(f"[{province}] Seite {page}: 0 Inserate -> Ende der Liste")
                break
            rows.extend(batch)
            print(f"[{province}] Seite {page}: +{len(batch)} (gesamt {len(rows)})")
            page += 1

        rows = rows[:limit_per_province]

        if with_details:
            for i, rec in enumerate(rows, 1):
                if not rec.get("url"):
                    continue
                dhtml = fetcher.get(rec["url"])
                if dhtml:
                    rec.update(parse_detail_page(dhtml))
                if i % 25 == 0:
                    print(f"[{province}] Detailseiten: {i}/{len(rows)}")

        all_rows.extend(rows)
    return all_rows


def write_csv(rows: list[dict], path: Path = OUT_CSV):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in CSV_FIELDS})
    print(f"\n{len(rows)} Inserate -> {path}")


def main():
    ap = argparse.ArgumentParser(description="arabam.com Scraper (Izmir/Antalya)")
    ap.add_argument("--limit", type=int, default=cfg.MAX_LISTINGS_PER_PROVINCE)
    ap.add_argument("--no-details", action="store_true",
                    help="nur Listenseiten, keine Detailseiten abrufen")
    ap.add_argument("--playwright", action="store_true",
                    help="direkt mit Playwright starten statt mit requests")
    ap.add_argument("--offline", action="store_true",
                    help="ausschliesslich aus dem Cache lesen, kein Netzverkehr")
    args = ap.parse_args()

    fetcher = Fetcher(use_playwright=args.playwright, offline=args.offline)
    try:
        rows = scrape(args.limit, not args.no_details, fetcher)
    finally:
        fetcher.close()
    print(f"[stats] Netzabrufe: {fetcher.net_requests}, Cache-Treffer: {fetcher.cache_hits}")
    if rows:
        write_csv(rows)
    else:
        print("Keine Inserate erfasst - siehe Meldungen oben.")
        sys.exit(2)


if __name__ == "__main__":
    main()
