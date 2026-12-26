# PP434: project and portfolio

<!-- TENGO PENDIENTE 01 · Replace the title above with the title of the project, the same as in project.html -->

[Live site](https://dvegasdelcastillo.github.io) · [Project](https://dvegasdelcastillo.github.io/project.html) · [Portfolio](https://dvegasdelcastillo.github.io/portfolio.html) · [Regression tables](docs/regressions.md) · [Codebook](docs/codebook.md)

<!-- TENGO PENDIENTE 02 · Summary: question and why it matters -->

[![Line chart of municipal investment to date per sol of mining canon, by month. By June it is about zero in 2014–2018 and 0.30 in 2019–2025.](assets/images/readme_figure3.png)](https://dvegasdelcastillo.github.io/project.html#figure-3)

*Figure 3 of the project. Select it to open the interactive version.*

## Findings

<!-- TENGO PENDIENTE 03 · Three to five findings -->

## Key terms

- **Mining canon:** half of the income tax paid by mining companies in Peru, shared with the governments of the area. Local governments must spend it on investment ([DS 005-2002-EF](https://www.mef.gob.pe/es/por-instrumento/decreto-supremo/1914-d-s-n-005-2002-ef/file), articles 2 and 8).
- **Advance payment:** since 2019, part of the canon arrives early in the year ([DS 033-2019-EF](https://www.mef.gob.pe/es/por-instrumento/decreto-supremo/19236-decreto-supremo-n-033-2019-ef/file), [DU 016-2019](https://mef.gob.pe/es/normatividad-sp-9867/por-instrumento/decretos-de-urgencia/21199-decreto-de-urgencia-n-016-2019-2/file), which adds the fourth final provision to Legislative Decree 1441).
- **EFS:** Exceptional Financial Support, agreed case by case with English councils (local authorities) that say they cannot balance their budget.

## Data

| ID | Source | Period | Access | Files in [`data/raw/t1/`](data/raw/t1/) |
|---|---|---|---|---|
| S1 | MEF (Peru), monthly accrued spending | 2012–2026 | One CSV per year, for example [2025](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Gasto-Devengado-Mensual.csv) | `panel.csv.gz`, `ppto.csv` |
| S2 | MEF (Peru), transfers to municipalities | 2012–2026 | One CSV per year, for example [2025](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Transferencias.csv) | `panel.csv.gz`, `rubro18_muni_mes.csv.gz` |
| S3 | INEI (Peru), district population | 2018–2026 | [XLSX](https://www.gob.pe/institucion/inei/informes-publicaciones/6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026) | `pob.xlsx`, `panel.csv.gz` |
| S4 | MHCLG (England), revenue outturn | 2012-13 to 2025-26 | [CSV from 2017-18](https://assets.publishing.service.gov.uk/media/6b1963d0aa474bcabefc4493/Revenue_Outturn_time_series_data_v4.1.csv); earlier years in [`descargar_eng.sh`](scripts/project/fetch/descargar_eng.sh) | `eng_panel_largo.csv` |
| S5 | MHCLG (England), capital spending | From 2012-13; quarterly from 2022-23 | [Quarterly ODS](https://assets.publishing.service.gov.uk/media/6afc385c45d3e238322843f9/CPR2_2026-27.ods); [yearly series](https://www.gov.uk/government/statistics/local-authority-capital-expenditure-and-receipts-in-england-final-outturn-time-series) | `eng_cap_trim.csv`, `eng_panel_largo.csv` |
| S6 | MHCLG (England), EFS decisions | 2020-21 to 2026-27 | Web scraping of [GOV.UK pages](https://www.gov.uk/government/collections/exceptional-financial-support-for-local-authorities) | `efs_all.csv` |
| S7 | INEI (Peru), census boundaries, for reference only | Updated to 2023 | GeoPackage from [ide.inei.gob.pe](https://ide.inei.gob.pe/), 6 March 2026, read 25 December 2026 | In [`data/geo/`](data/geo/) |

INEI's census boundaries have no demarcation effect ([Law 27795](https://www2.congreso.gob.pe/sicr/cendocbib/con5_uibd.nsf/368F16CBD78F0968052586F20021A864/$FILE/LEY-27795.pdf), fifth transitional and final provision, as amended by Law 30918), but they are the ones used to share the canon among districts ([DS 005-2002-EF](https://www.mef.gob.pe/es/por-instrumento/decreto-supremo/1914-d-s-n-005-2002-ef/file), article 3).

Variables, units and transformations are in the [codebook](docs/codebook.md). Amounts are in current prices; per inhabitant, with the population of 2018 or the first year available.

**Portfolio sources.** CC1: UK GDP (serie UKNGDP) from ONS via FRED API, and unemployment from the [Economics Observatory](https://www.economicsobservatory.com/) API. CC2: inflation from the same API. CC3: World Bank, World Development Indicators. CC4: [Office for National Statistics](https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/gdpmonthlyestimateuk/october2026). CC5: [UNESCO Institute for Statistics API](https://api.uis.unesco.org/api/public/documentation/), read live; and weekly wholesale food prices in Lima from the [MIDAGRI daily bulletins](https://www.gob.pe/institucion/midagri/colecciones/335-reporte-de-ingreso-y-precios-en-el-gran-mercado-mayorista-de-lima) (data from EMMSA), collected by web scraping of the gob.pe pages and PDFs, November 2019 to December 2026 ([`cc5_gmml_scraper.py`](scripts/portfolio/cc5_gmml_scraper.py), [notebook](notebooks/portfolio/cc5_gmml_scraper.ipynb)). CC9 and the heat map of CC10 reuse figures 1 to 3 of the project (S1–S3, S7). The machine learning part of CC10 asks which districts with canon will invest more the year after a change of mayor: a logistic regression and a random forest (scikit-learn), trained on the changes of 2015 and 2019, tested on 2023 and compared with a one-number rule (share of the investment budget unspent by November); it also gives a forecast for 2027, by district ([`cc10_machine_learning.py`](scripts/portfolio/cc10_machine_learning.py), [notebook](notebooks/portfolio/cc10_machine_learning.ipynb)). Data: the MEF and INEI panel of the project. CC6 to CC8 are in progress.

## Method

1. **Investment and canon, Peru (figure 3).** Panel of 1,859 municipalities, 2014–2025: investment on the canon of the year and the two previous ones, with municipality and year effects, holding mining royalties and similar transfers constant. Errors clustered by department (25); wild cluster bootstrap for the change in 2019. Scripts `13`, `14`.
2. **Timing of investment (figures 1, 2, 4, 5).** Descriptive. Scripts `08`, `09`, `build_figures.py`.
3. **First-time EFS, England (figure 6).** Observed rates by quartile of earlier reserves, backed by a discrete-time hazard model tested on the 2025-26 and 2026-27 decisions. Script `10`.
4. **Robustness.** Event studies, exposure designs, break dates, placebos and investment after EFS. Scripts `01`–`07`, `11`.

Tables: [`docs/regressions.md`](docs/regressions.md). Output of every script: [`docs/results/`](docs/results/).

## Reproduce

Python 3.11 or later; no API keys. Create an environment first, so the libraries do not go into the system Python:

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

In VS Code, select `.venv` as the notebook kernel.

- **Any system:** run [`project_replication.ipynb`](notebooks/project_replication.ipynb), also in [Colab](https://colab.research.google.com/github/dvegasdelcastillo/dvegasdelcastillo.github.io/blob/main/notebooks/project_replication.ipynb). Section 5 confirms that the results match the repository.
- **Terminal (macOS, Linux, Git Bash):** `bash scripts/project/run_all.sh`. It takes a few minutes.
- **View the site:** open the folder in VS Code and use **Open with Live Server**. Double-clicking the HTML files does not load the charts.

| Figure | Data | Script |
|---|---|---|
| [1 · Canon calendar](specs/project/p01_canon_calendar.vl.json) | [`peru_mef_canon_department_month_2012-2026.csv`](data/clean/peru_mef_canon_department_month_2012-2026.csv) | `build_figures.py` |
| [2 · Canon map](specs/project/p02_canon_map.vl.json) | [`peru_mef_canon_district_2012-2026.csv`](data/clean/peru_mef_canon_district_2012-2026.csv) | `build_figures.py` |
| [3 · Investment per sol of canon](specs/project/p03_response_curve.vl.json) | [`peru_mef_cumulative_response_2014-2025.csv`](data/clean/peru_mef_cumulative_response_2014-2025.csv) | `13_royalties_control.py`, `build_figures.py` |
| [4 · Timing by dependence on canon](specs/project/p04_timing_by_dependence.vl.json) | [`peru_mef_timing_by_dependence_2012-2025.csv`](data/clean/peru_mef_timing_by_dependence_2012-2025.csv) | `build_figures.py` |
| [5 · Peru and England by quarter](specs/project/p05_peru_england.vl.json) | [`peru_england_investment_by_quarter_2022-2025.csv`](data/clean/peru_england_investment_by_quarter_2022-2025.csv) | `build_figures.py` |
| [6 · First-time EFS](specs/project/p06_england_efs.vl.json) | [`england_mhclg_first_efs_by_reserves_2020-2026.csv`](data/clean/england_mhclg_first_efs_by_reserves_2020-2026.csv) | `10_england_efs_risk.py`, `build_figures.py` |

## Update

Two parts update on their own: the CC1 GDP series, which a [GitHub Action](.github/workflows/update-fred.yml) downloads from the FRED API every Monday until 17 January 2027 (the submission date), and the CC5 API chart, which calls the UNESCO API on every visit. Everything else changes only when the scripts run again and the result is pushed.

| New data | Run |
|---|---|
| EFS decisions, mostly in February | `run_all.sh --scrape` or [`efs_scraper.ipynb`](notebooks/efs_scraper.ipynb); it finds new years by itself |
| Canon, spending and population, Peru | [`fetch/build_raw.sh peru`](scripts/project/fetch/README.md) and [`12_royalties_colab.py`](scripts/project/12_royalties_colab.py), then `run_all.sh` |
| Council finances, England | [`fetch/build_raw.sh england`](scripts/project/fetch/README.md) with the address of the new release, then `run_all.sh` |
| INEI boundaries | [`project_boundaries_inei.ipynb`](notebooks/project_boundaries_inei.ipynb) |
| Wholesale food prices (CC5) | [`cc5_gmml_scraper.ipynb`](notebooks/portfolio/cc5_gmml_scraper.ipynb); it finds new bulletins by itself |
| Machine learning (CC10) | [`cc10_machine_learning.ipynb`](notebooks/portfolio/cc10_machine_learning.ipynb), after updating the project panel |

## Repository

```
index.html, portfolio.html, project.html   pages (CSS/ and js/ hold styles and code)
specs/project/, specs/portfolio/           chart specifications in Vega-Lite
data/raw/t1/                               inputs of the analysis, built from the sources
data/clean/, data/geo/, data/portfolio/    data read by the charts
scripts/project/                           analysis, in numbered order; fetch/ rebuilds data/raw/t1/
scripts/portfolio/                         CC5 scraper and CC10 machine learning
scripts/update_fred_ukngdp.py              CC1 data from the FRED API (run by .github/workflows/)
notebooks/                                 replication, EFS scraper and boundaries; portfolio/ has CC5 and CC10
docs/                                      codebook, regression tables and script outputs
```

Clean files are tidy and named `{country}_{source}_{level}_{period}.csv`. Bootstraps use a fixed seed.

## Limitations

<!-- TENGO PENDIENTE 05 · Limitations -->

## Licence and attribution

- **Code** (HTML, CSS, JavaScript, Python, notebooks and Vega-Lite specs) **and its documentation:** [MIT licence](LICENSE).
- **Website text and images of the figures** (except the original ONS chart in CC4): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit: Vegas Del Castillo, D. (2026), with a link to the site.
- **Profile photo:** © David Vegas Del Castillo, all rights reserved.
- **Data, original and derived** (`data/`): terms of each source. Please credit the source and this repository.
  - **UK:** contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/): MHCLG (S4–S6) and ONS (CC4, including the original chart).
  - **Peru:** MEF (S1, S2) and INEI (S3, S7), under the terms published by each institution.
  - **Other portfolio sources:** see "Portfolio sources" above.

## Use of AI tools

<!-- TENGO PENDIENTE 06 · AI-use declaration, the same as in the footer of project.html -->

## Author

David Vegas Del Castillo ([LinkedIn](https://www.linkedin.com/in/david-vegas)), for PP434 Automated Data Visualisation for Policymaking, LSE.

![Last updated](https://img.shields.io/github/last-commit/dvegasdelcastillo/dvegasdelcastillo.github.io/main?label=last%20updated&color=2a3180)

To cite: Vegas Del Castillo, D. (2026). *PP434: project and portfolio*. https://github.com/dvegasdelcastillo/dvegasdelcastillo.github.io
