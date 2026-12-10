# dvegasdelcastillo.github.io

Website for PP434 Automated Data Visualisation for Policymaking (LSE).
Live site: https://dvegasdelcastillo.github.io

| Page | File | Graded |
|---|---|---|
| Home (personal site: about, research, contact) | `index.html` | No |
| Portfolio (CC1–CC10) | `portfolio.html` | Yes, 20% |
| Project | `project.html` | Yes, 80% |

<!-- TEXTO DE DAVID: 2–3 líneas sobre el proyecto (pregunta y alcance). -->

## Repository structure

```
index.html  portfolio.html  project.html
CSS/styles.css            one stylesheet for all pages
js/theme.js               dark (default) / light theme switch
js/home.js                live chart preview on the home page
js/charts.js              shared vegaEmbed helper and chart theme
js/portfolio.js           list of portfolio charts (CC1–CC10)
js/cc4-improved.js        CC4 improved chart with sector buttons
js/project.js             list of project figures
js/checks.js              development checks (console only)
specs/portfolio/          Vega-Lite specs for the portfolio (ccN_*.vl.json)
specs/project/            Vega-Lite specs for the project (pNN_*.vl.json)
data/raw/                 data as downloaded (never edited by hand)
data/clean/               tidy (long) data used by the project charts
data/geo/                 boundary files (GeoJSON/TopoJSON) with source and licence
data/portfolio/ccN/       data for each portfolio challenge
notebooks/                public Colab notebooks (project)
notebooks/portfolio/      public Colab notebooks (portfolio)
scripts/                  fetch_*.py download scripts
docs/codebook.md          variables, units, sources and transformations
docs/portafolio_CC_2025.md  task requirements and checklists (working document)
```

## Profile photo

Save the photo as `assets/images/david-vegas.jpg` (square, at least 600x600 px, under 200 KB). Until the file exists, the home page shows the initials.

## Run the site locally

1. Clone: `git clone https://github.com/dvegasdelcastillo/dvegasdelcastillo.github.io.git`
2. Open the folder in Visual Studio Code.
3. Right-click `index.html` → **Open with Live Server**. Opening the HTML file directly (`file://`) blocks the chart specs from loading.

## Update the data

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/fetch_<source>.py   # one script per source; see the header of each script
```

Each script header states its purpose, source, URL, access date and output file.

## Conventions

- Charts read their data by URL (relative path or `raw.githubusercontent.com`); no hand-typed data inside specs (exception: CC4, where the task allows tracing).
- Clean file names: `{country}_{source}_{level}_{period}.csv`.
- Tidy columns: `geo_code, geo_name, country, year, period, indicator, sex, age_group, value, unit, source_id`.
- Fixed random seed in analysis: `random_state=434`.

## Sources

| ID | Source | Access | Files |
|---|---|---|---|
| | | | |

## Use of AI tools

<!-- TEXTO DE DAVID: declaración de uso de IA (misma que en el sitio). -->
