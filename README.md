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
data/raw/                 inputs of the project scripts (never edited by hand)
data/clean/               tidy (long) data used by the project charts
data/geo/                 boundary files (GeoJSON/TopoJSON) with source and licence
data/portfolio/ccN/       data for each portfolio challenge
notebooks/                public Colab notebooks (project)
notebooks/portfolio/      public Colab notebooks (portfolio)
scripts/project/          analysis scripts of the project (run_all.sh runs them in order)
scripts/project/fetch/    scripts that download the sources and build data/raw/t1/ (see its README)
docs/regressions.md       regression tables behind figures 3 and 6
docs/results/             output of each analysis script
docs/codebook.md          variables, units, sources and transformations
LICENSE                   licence of the code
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
bash scripts/project/run_all.sh    # rebuilds docs/results/, docs/regressions.md and data/clean/ from data/raw/t1/
bash scripts/project/run_all.sh --scrape    # the same, after refreshing the EFS list from GOV.UK
```

`run_all.sh` starts from `data/raw/t1/`. To rebuild those files from the original sources, or to add a new year, follow [`scripts/project/fetch/README.md`](scripts/project/fetch/README.md).

The same steps run in the browser with `notebooks/project_replication.ipynb` (Colab).

| Figure | Spec | Data | Script |
|---|---|---|---|
| 1 | `p01_canon_calendar` | `peru_mef_canon_department_month_2012-2026.csv` | `build_figures.py` |
| 2 | `p02_canon_map` | `peru_mef_canon_district_2012-2026.csv` | `build_figures.py` |
| 3 | `p03_response_curve` | `peru_mef_cumulative_response_2014-2025.csv` | `13_royalties_control.py`, `build_figures.py` |
| 4 | `p04_timing_by_dependence` | `peru_mef_timing_by_dependence_2012-2025.csv` | `build_figures.py` |
| 5 | `p05_peru_england` | `peru_england_investment_by_quarter_2022-2025.csv` | `build_figures.py` |
| 6 | `p06_england_efs` | `england_mhclg_first_efs_by_reserves_2020-2026.csv` | `10_england_efs_risk.py`, `build_figures.py` |

## Conventions

- Charts read their data by URL (relative path or `raw.githubusercontent.com`); no hand-typed data inside specs, except reference lines and labels.
- Clean file names: `{country}_{source}_{level}_{period}.csv`.
- Tidy data: one observation per row. The variables of each file are in [`docs/codebook.md`](docs/codebook.md).
- Bootstraps use a fixed seed, so running the scripts again gives the same results.

## Sources

| ID | Source | Access | Files |
|---|---|---|---|
| S1 | MEF (Peru), monthly accrued spending | One CSV per year, 2012–2026, for example [2025](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Gasto-Devengado-Mensual.csv) | `data/raw/t1/panel.csv.gz`, `ppto.csv` |
| S2 | MEF (Peru), transfers to municipalities | One CSV per year, 2012–2026, for example [2025](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Transferencias.csv); `12_royalties_colab.py` | `data/raw/t1/panel.csv.gz`, `rubro18_muni_mes.csv.gz` |
| S3 | INEI (Peru), district population | [XLSX, 2018–2026](https://www.gob.pe/institucion/inei/informes-publicaciones/6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026) | `data/raw/t1/pob.xlsx`, `panel.csv.gz` |
| S4 | MHCLG (England), revenue outturn | [CSV, 2017-18 to 2025-26](https://assets.publishing.service.gov.uk/media/6b1963d0aa474bcabefc4493/Revenue_Outturn_time_series_data_v4.1.csv); one workbook per year before that, listed in `fetch/descargar_eng.sh` | `data/raw/t1/eng_panel_largo.csv` |
| S5 | MHCLG (England), capital payments and receipts | [ODS, quarterly by council](https://assets.publishing.service.gov.uk/media/6afc385c45d3e238322843f9/CPR2_2026-27.ods); [yearly series](https://www.gov.uk/government/statistics/local-authority-capital-expenditure-and-receipts-in-england-final-outturn-time-series) | `data/raw/t1/eng_cap_trim.csv` |
| S6 | MHCLG (England), Exceptional Financial Support | Web scraping of [GOV.UK pages](https://www.gov.uk/government/collections/exceptional-financial-support-for-local-authorities): `00_scrape_efs.py`, `notebooks/efs_scraper.ipynb` | `data/raw/t1/efs_all.csv` |
| S7 | INEI (Peru), departmental, provincial and district census boundaries, updated to 2023 (reference only, no legal demarcation effect: Law 27795) | GeoPackage, [`ide.inei.gob.pe`](https://ide.inei.gob.pe/), published Fri, 06 Mar 2026 20:13:47 GMT, accessed 2026-12-25 | `data/geo/peru_districts_departments.topojson`, `data/geo/inei_boundaries_manifest.json` |

## Licence and attribution

- The code is under the [MIT licence](LICENSE).
- Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/): MHCLG (S4, S5, S6) and the Office for National Statistics (portfolio, CC4, including the original chart image).
- Peruvian data come from the MEF and INEI (S1, S2, S3, S7). Census boundaries are for reference only.
- Data from other sources in the portfolio keep the terms of each source.

## Use of AI tools

<!-- TEXTO DE DAVID: declaración de uso de IA (misma que en el sitio). -->
