#!/bin/bash
# AI-assisted: Claude (Anthropic), 2026-12-25
# Rebuilds the files of data/raw/t1/ from the original sources. See README.md in this folder.
# Usage: bash build_raw.sh peru | england | all        Work folder: data/raw/_work/ (not committed)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; T1="$(cd "$HERE/../../../data/raw/t1" && pwd)"; WORK="${WORK:-$T1/../_work}"
[[ "$1" =~ ^(peru|england|all)$ ]] || { echo "Usage: bash build_raw.sh peru | england | all"; exit 1; }
mkdir -p "$WORK"; cd "$WORK"; cp "$HERE"/*.py .; cp "$T1"/pob.xlsx "$T1"/efs_all.csv .

if [ "$1" != england ]; then
  bash "$HERE/run2.sh"; bash "$HERE/run.sh"            # monthly spending, 2012-2018 and 2019-2026 (15 files of 1.8-2.9 GB, read without saving them)
  python3 agg_tr2.py; python3 agg_tr.py                # transfers, 2012-2018 and 2019-2026
  for y in $(seq 2012 2026); do [ -s "mef_$y.csv.gz" ] || { echo "STOPPED: mef_$y.csv.gz is missing. data/raw/t1 was not changed."; exit 1; }; done
  python3 -c "
import pandas as pd, sys
y = set(pd.concat(pd.read_csv(f, usecols=['ANO_PRC'], dtype=str) for f in ('transf_2012_2018.csv.gz', 'transf_muni_mes.csv.gz')).ANO_PRC.astype(int))
m = sorted(set(range(2012, 2027)) - y)
sys.exit(f'STOPPED: transfers missing for {m}. data/raw/t1 was not changed.') if m else print('Transfers: 15 years')"
  python3 panel.py; cp panel.csv.gz ppto.csv "$T1/"
fi
if [ "$1" != peru ]; then
  bash "$HERE/descargar_eng.sh"                        # MHCLG workbooks
  curl -sS --fail --retry 3 -o ro.csv https://assets.publishing.service.gov.uk/media/6b1963d0aa474bcabefc4493/Revenue_Outturn_time_series_data_v4.1.csv
  python3 eng.py; python3 eng_long.py; cp eng_panel_largo.csv eng_cap_trim.csv "$T1/"
fi
[ -f panel.csv.gz ] || cp "$T1/panel.csv.gz" .; [ -f eng_cap_trim.csv ] || cp "$T1/eng_cap_trim.csv" .
python3 ritmo.py; cp ritmo_trimestral.csv "$T1/"
echo "DONE. Next: bash scripts/project/run_all.sh"
