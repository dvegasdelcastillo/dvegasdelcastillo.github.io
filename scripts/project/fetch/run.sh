# AI-assisted: Perplexity Computer, 2026-12-21, descarga de datos MEF
B=https://fs.datosabiertos.mef.gob.pe/datastorefiles
get(){ curl -sS --fail --retry 3 "$B/$1" | python3 agg_mef.py $2; echo "$2 pipestatus ${PIPESTATUS[@]}"; }
( for y in 2026 2024 2022 2020; do [ $y = 2026 ] && f=2026-Gasto-Devengado-Diario.csv || f=$y-Gasto-Devengado.csv; get $f $y; done ) &
( for y in 2025 2023 2021 2019; do [ $y = 2025 ] && f=2025-Gasto-Devengado-Mensual.csv || f=$y-Gasto-Devengado.csv; get $f $y; done ) &
wait; echo FIN
