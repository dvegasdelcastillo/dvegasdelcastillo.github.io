# AI-assisted: codigo generado con IA (descarga de datos), revisado por David Vegas
B=https://fs.datosabiertos.mef.gob.pe/datastorefiles
get(){ curl -sS --fail --retry 3 "$B/$1-Gasto-Devengado.csv" | python3 agg_mef.py $1; echo "$1 pipestatus ${PIPESTATUS[@]}"; }
( for y in 2018 2016 2014 2012; do get $y; done ) &
( for y in 2017 2015 2013; do get $y; done ) &
wait; echo FIN
