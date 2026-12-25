# From the original sources to `data/raw/t1/`

These scripts download the sources and build the inputs of the analysis. You only need them to add new data: `data/raw/t1/` already has the result, and `run_all.sh` starts from there.

## One command

```
pip install -r requirements.txt
bash scripts/project/fetch/build_raw.sh england    # MHCLG files
bash scripts/project/fetch/build_raw.sh peru       # MEF files, long download
bash scripts/project/run_all.sh                    # then update results and figures
```

On Windows, use Git Bash. The Peruvian spending files weigh 1.8–2.9 GB per year. They are read while they download and are not saved, but all 15 must be read. Files in `data/raw/t1/` are replaced only at the end of each part; `git diff --stat` shows what changed.

## Steps

| Step | Script | Reads | Writes |
|---|---|---|---|
| P1 | `run.sh`, `run2.sh` with `agg_mef.py` | [MEF, accrued spending by year](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Gasto-Devengado-Mensual.csv) | `mef_{year}.csv.gz`: municipality, funding source, spending category and month |
| P2 | `agg_tr.py`, `agg_tr2.py` | [MEF, transfers by year](https://fs.datosabiertos.mef.gob.pe/datastorefiles/2025-Transferencias.csv) | `transf_muni_mes.csv.gz`, `transf_2012_2018.csv.gz` |
| P3 | `panel.py` | P1, P2 and `pob.xlsx`, the [INEI district population 2018–2026](https://www.gob.pe/institucion/inei/informes-publicaciones/6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026) | **`panel.csv.gz`**, **`ppto.csv`** |
| E1 | `descargar_eng.sh` | MHCLG workbooks; every address is in the script | `ro_old/` |
| E2 | `eng.py` | [MHCLG revenue outturn, 2017-18 to 2025-26](https://assets.publishing.service.gov.uk/media/6b1963d0aa474bcabefc4493/Revenue_Outturn_time_series_data_v4.1.csv) and `efs_all.csv` | `eng_panel.csv` |
| E3 | `eng_long.py` | E1, E2 | **`eng_panel_largo.csv`**, **`eng_cap_trim.csv`** |
| B1 | `ritmo.py` | `panel.csv.gz`, `eng_cap_trim.csv` | **`ritmo_trimestral.csv`** |

Files in bold are the ones kept in `data/raw/t1/`. Two more inputs have their own script: `efs_all.csv` (`../00_scrape_efs.py`) and `rubro18_muni_mes.csv.gz` (`../12_royalties_colab.py`).

## To add a new year

- **Peru:** add the year to `run.sh`, `agg_tr.py`, `build_raw.sh` and the payment calendar `EV` in `../base.py`. The MEF changes the file name for the current year (`-Diario`) and the last closed one (`-Mensual`).
- **England:** MHCLG gives each new release a new address. Replace it in `descargar_eng.sh` and `build_raw.sh`.
