#!/bin/bash
# Rebuilds every result and every project figure dataset from data/raw/t1.
# Needs: pandas numpy scipy statsmodels pyfixest==0.70.1  (npx mapshaper only for the map boundaries)
# Script 12 downloads the royalties data and is not run here (see notebooks/).
# Script 10 runs first because 08 reads the list of councils with EFS that it writes.
set -e
cd "$(dirname "$0")"
if [ "$1" = "--scrape" ]; then python3 00_scrape_efs.py; fi   # refresh the EFS list from GOV.UK first (needs internet)
OUT=../../docs/results; mkdir -p $OUT
python3 ann.py
for f in 10_*.py 01_*.py 02_*.py 03_*.py 04_*.py 05_*.py 06_*.py 07_*.py 08_*.py 09_*.py 11_*.py 13_*.py 14_*.py; do echo "== $f"; python3 $f > $OUT/${f%.py}.txt; done
python3 build_figures.py
python3 15_regression_tables.py
