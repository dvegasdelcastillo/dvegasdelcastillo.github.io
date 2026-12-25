# AI-assisted: Claude (Anthropic), 2026-12-22, updated 2026-12-24
"""Downloads transfers to municipalities from the MEF (Peru) and adds them up by municipality, month and resource.
Purpose: separate mining royalties and other rubro 18 resources from the mining canon.
Source: https://fs.datosabiertos.mef.gob.pe/datastorefiles/{year}-Transferencias.csv (72-115 MB per year)
Output: rubro18_muni_mes.csv.gz. Run it in Google Colab. If it stops, run it again: finished years are kept."""
import os, time, requests, pandas as pd
BASE = os.environ.get('MEF_BASE', 'https://fs.datosabiertos.mef.gob.pe/datastorefiles')
YEARS = range(2012, 2027)
OUT = 'rubro18_muni_mes.csv.gz'
# Mining canon per year (S/ million) in data/raw/t1/panel.csv.gz, used as a check
CHECK = {2012: 3843.2, 2013: 2862.7, 2014: 2234.1, 2015: 1695.0, 2016: 1122.6, 2017: 1397.0, 2018: 2368.2, 2019: 2175.2, 2020: 1964.7, 2021: 2211.5, 2022: 5883.2, 2023: 3922.4, 2024: 4185.3, 2025: 5244.5, 2026: 7192.6}
USE = ['ANO_PRC', 'MES_PRC', 'TIPO_ENTIDAD', 'GRUPO_TRANSFERENCIA_NOMBRE', 'DEPARTAMENTO_EJECUTORA', 'PROVINCIA_EJECUTORA',
       'DISTRITO_EJECUTORA', 'RUBRO', 'RECURSO_NOMBRE', 'MONTO_ACREDITADO']

def download(year, path):
    with requests.get(f'{BASE}/{year}-Transferencias.csv', stream=True, timeout=(30, 120)) as r:
        r.raise_for_status()
        size = int(r.headers.get('Content-Length') or 0); done = 0
        with open(path, 'wb') as f:
            for b in r.iter_content(1 << 20):
                f.write(b); done += len(b)
    if size and done < size:
        raise IOError(f'incomplete download: {done} of {size} bytes')

def summarise(path):
    parts = []
    for d in pd.read_csv(path, dtype=str, usecols=USE, encoding='utf-8-sig', encoding_errors='replace', on_bad_lines='warn', chunksize=400_000):
        d = d[(d.TIPO_ENTIDAD == 'M') & (d.GRUPO_TRANSFERENCIA_NOMBRE == 'RECURSOS AUTORIZADOS') & (d.RUBRO.str.zfill(2) == '18')].copy()
        d['ub'] = d.DEPARTAMENTO_EJECUTORA.str.zfill(2) + d.PROVINCIA_EJECUTORA.str.zfill(2) + d.DISTRITO_EJECUTORA.str.zfill(2)
        d['monto'] = pd.to_numeric(d.MONTO_ACREDITADO, errors='coerce'); d['recurso'] = d.RECURSO_NOMBRE.str.strip().str.upper()
        parts.append(d.groupby(['ANO_PRC', 'MES_PRC', 'ub', 'recurso'], as_index=False).monto.sum())
    g = pd.concat(parts).groupby(['ANO_PRC', 'MES_PRC', 'ub', 'recurso'], as_index=False).monto.sum()
    g.columns = ['ano', 'mes', 'ub', 'recurso', 'monto']
    return g[g.monto != 0]

def main():
    os.makedirs('years', exist_ok=True); failed = []
    for y in YEARS:
        keep = f'years/{y}.csv.gz'
        if not os.path.exists(keep):
            for attempt in (1, 2, 3):
                try:
                    download(y, 'tmp.csv'); g = summarise('tmp.csv'); g.to_csv(keep + '.part', index=False, compression='gzip'); os.replace(keep + '.part', keep); break
                except Exception as e:
                    print(f'{y}: attempt {attempt} failed: {type(e).__name__}: {str(e)[:150]}', flush=True); time.sleep(10 if BASE.startswith('https') else 0)
            else:
                failed.append(y); continue
        g = pd.read_csv(keep); s = g.groupby('recurso').monto.sum() / 1e6
        canon = s.get('CANON MINERO', 0); roy = s[s.index.str.contains('REGAL')].sum(); ok = abs(canon - CHECK[y]) <= max(1, .002 * CHECK[y])
        print(f'{y}: canon {canon:,.1f} (expected {CHECK[y]:,.1f}) {"OK" if ok else "DIFFERENT"} | royalties {roy:,.1f} | all rubro 18 {s.sum():,.1f}', flush=True)
    if os.path.exists('tmp.csv'): os.remove('tmp.csv')
    done = [f'years/{y}.csv.gz' for y in YEARS if os.path.exists(f'years/{y}.csv.gz')]
    if done: pd.concat(pd.read_csv(f, dtype={'ub': str}) for f in done).to_csv(OUT, index=False)
    print(f'\nFINISHED: {len(done)} of {len(YEARS)} years in {OUT}' if not failed else f'\nMISSING YEARS: {failed}. Run this cell again.')
    return not failed

if __name__ == '__main__':
    main()
