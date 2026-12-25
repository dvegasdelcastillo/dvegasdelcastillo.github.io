"""Download UK GDP (FRED series UKNGDP) and rewrite the CC1 chart data.

Series: Gross Domestic Product for United Kingdom, millions of pounds,
seasonally adjusted, quarterly. Original source: Office for National
Statistics, via FRED (https://fred.stlouisfed.org/series/UKNGDP).

The API key is read from the FRED_API_KEY environment variable (a GitHub
Actions secret), never written in the code. Standard library only.

Run locally (PowerShell):
    $env:FRED_API_KEY = "your key"; python scripts/update_fred_ukngdp.py
"""

import csv
import io
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

SERIES = "UKNGDP"
OUT = Path(__file__).resolve().parents[1] / "data" / "portfolio" / "cc1" / "uk-gdp-quarterly.csv"
API = "https://api.stlouisfed.org/fred/series/observations"


def main() -> int:
    key = os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        print("FRED_API_KEY is not set.", file=sys.stderr)
        return 1

    query = urllib.parse.urlencode({"series_id": SERIES, "api_key": key, "file_type": "json"})
    with urllib.request.urlopen(f"{API}?{query}", timeout=60) as resp:
        observations = json.load(resp)["observations"]

    # FRED marks missing values with "."; skip them
    rows = [(o["date"], o["value"]) for o in observations if o["value"] != "."]
    if len(rows) < 200:  # the series has about 290 quarters; stop if the answer looks wrong
        print(f"Only {len(rows)} observations received; file not changed.", file=sys.stderr)
        return 1

    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["observation_date", SERIES])
    writer.writerows(rows)
    OUT.write_text(buffer.getvalue(), encoding="utf-8", newline="")

    print(f"{OUT.name}: {len(rows)} quarters, {rows[0][0]} to {rows[-1][0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
