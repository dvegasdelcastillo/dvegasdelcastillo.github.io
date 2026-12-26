"""CC5 scraper: weekly wholesale food prices in Lima, 2019-2026.

Source: MIDAGRI, "Reporte de Ingreso y Precios en el Gran Mercado Mayorista de
Lima (GMML)", a daily PDF bulletin published on gob.pe (data from EMMSA).
https://www.gob.pe/institucion/midagri/colecciones/335-reporte-de-ingreso-y-precios-en-el-gran-mercado-mayorista-de-lima

Steps (web scraping, three levels):
  1. Read the collection pages (HTML) and collect the link of each month.
  2. Read each month page (HTML) and collect the link of each daily PDF.
  3. Keep one bulletin per week (the first of the week), download it and read
     its table with pdfplumber: product, tonnes entering today, unit, kg per
     unit and average price today.

Output: data/portfolio/cc5/gmml_weekly_prices.csv, tidy (one row per product
and week): date, product, unit, kg_per_unit, price (S/ per unit),
price_kg (S/ per kg), volume_t (tonnes that entered that day).

Polite scraping: identifies itself, waits between requests and keeps the PDFs
in a local cache, so a second run downloads nothing.
"""

# %% Setup
import re
import time
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import pdfplumber
import requests

BASE = "https://www.gob.pe"
COLLECTION = BASE + "/institucion/midagri/colecciones/335-reporte-de-ingreso-y-precios-en-el-gran-mercado-mayorista-de-lima"
HEADERS = {"User-Agent": "Mozilla/5.0 (LSE PP434 coursework; contact via github.com/dvegasdelcastillo)"}
WAIT = 0.5                                     # seconds between requests
ROOT = Path(__file__).resolve().parents[2] if "__file__" in globals() else Path(".")
CACHE = Path("gmml_cache")                     # PDFs are kept here, outside the repository
OUT = ROOT / "data" / "portfolio" / "cc5" / "gmml_weekly_prices.csv"

session = requests.Session()
session.headers.update(HEADERS)


def get(url):
    time.sleep(WAIT)
    r = session.get(url, timeout=60)
    r.raise_for_status()
    return r


# %% 1. Month pages from the collection (the list has several sheets)
months = []
for sheet in range(1, 20):
    html = get(f"{COLLECTION}?sheet={sheet}").text
    found = re.findall(r'href="(/institucion/midagri/informes-publicaciones/\d+-reporte-de-ingreso[^"]+)"', html)
    if not found:
        break
    months += [u for u in dict.fromkeys(found) if u not in months]
print(f"Month pages: {len(months)}")

# %% 2. Daily PDFs in each month page; the date is at the end of the file name,
# as "30/11/22.pdf" (since 2020) or "sisap-ingreso-gmml-04nov19.pdf" (2019-2020)
DATE = re.compile(r"(\d{1,2})[-/_.](\d{1,2})[-/_.](\d{2,4})\.pdf", re.I)
SHORT = re.compile(r"(\d{2})(ene|feb|mar|abr|may|jun|jul|ago|set|sep|oct|nov|dic)(\d{2})\.pdf", re.I)
ABBR = {"ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8,
        "set": 9, "sep": 9, "oct": 10, "nov": 11, "dic": 12}
pdfs = []
for page in months:
    html = get(BASE + page).text
    for url in dict.fromkeys(re.findall(r'href="(https://cdn\.www\.gob\.pe/uploads/document/file/[^"]+?\.pdf)[^"]*"', html)):
        name = unquote(url)
        m, s = DATE.search(name), SHORT.search(name)
        if m or s:
            d, mth, y = (int(x) for x in m.groups()) if m else (int(s[1]), ABBR[s[2].lower()], int(s[3]))
            try:
                pdfs.append({"date": date(y + 2000 if y < 100 else y, mth, d), "url": url})
            except ValueError:
                pass
pdfs = pd.DataFrame(pdfs).drop_duplicates("date").sort_values("date")
print(f"Daily bulletins found: {len(pdfs)}, {pdfs.date.min()} to {pdfs.date.max()}")

# keep the first bulletin of each week (ISO week), so the panel is weekly
pdfs["week"] = pd.to_datetime(pdfs.date).dt.to_period("W-SUN")
weekly = pdfs.groupby("week").head(1).reset_index(drop=True)
print(f"Weekly sample: {len(weekly)} bulletins")


# %% 3. Download (with cache) and read the table of each bulletin
def number(x):
    x = (x or "").strip().replace(",", "")
    return float(x) if re.fullmatch(r"\d+(\.\d+)?", x) else None


# the same product under two names (MIDAGRI renamed some in 2024; a few typos)
RENAME = {"Tomate Katia": "Tomate", "Choclo Tipo Cusco": "Choclo (Tipo Cusco)", "Esparrago Fresco": "Esparrago",
          "Aji Escabeche Fresco": "Aji Escabeche", "Aji Seco Panca": "Aji Panca"}


def clean(name):
    name = (name or "").replace("\n", " ").replace(":", "")                    # the PDF text layer adds stray colons
    name = re.sub(r"\s*\d/\s*$", "", name).strip()                              # drop footnote marks "1/"
    name = unicodedata.normalize("NFC", re.sub(r"\s+", " ", name)).title()
    return RENAME.get(name, name)


def read_bulletin(path, day):
    rows = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for r in table:
                    if len(r) < 9 or not r[0] or r[0].strip().upper().startswith("PRODUCTO"):
                        continue
                    kg, price = number(r[6]), number(r[8])
                    if kg and price:
                        rows.append({"date": day, "product": clean(r[0]), "unit": (r[5] or "").strip().title(),
                                     "kg_per_unit": kg, "price": price, "volume_t": number(r[2])})
    return rows


CACHE.mkdir(exist_ok=True)
records, failed = [], []
for b in weekly.itertuples():
    path = CACHE / f"gmml_{b.date:%Y%m%d}.pdf"
    try:
        if not path.exists():
            path.write_bytes(get(b.url).content)
        records += read_bulletin(path, b.date)
    except Exception as e:                        # a damaged PDF should not stop the run
        failed.append((b.date, str(e)[:80]))
print(f"Rows read: {len(records)}; bulletins that failed: {len(failed)}")

# %% 4. Tidy panel and save
panel = pd.DataFrame(records)
panel["price_kg"] = (panel.price / panel.kg_per_unit).round(3)
panel = panel.sort_values(["product", "date"]).drop_duplicates(["product", "date"])
weeks_per_product = panel.groupby("product").date.transform("nunique")
panel = panel[weeks_per_product >= 52]          # keep products with at least a year of weeks
OUT.parent.mkdir(parents=True, exist_ok=True)
panel.to_csv(OUT, index=False)
weeks = panel.groupby("product").date.nunique().sort_values(ascending=False)
print(f"Saved {OUT.name}: {len(panel)} rows, {panel['product'].nunique()} products, "
      f"{panel.date.nunique()} weeks, {panel.date.min()} to {panel.date.max()}")
print("Products with the most weeks:\n", weeks.head(10).to_string())
