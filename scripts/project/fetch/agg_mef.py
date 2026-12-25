# AI-assisted: Perplexity Computer, 2026-12-21, descarga, limpieza y analisis de datos
"""Lee en streaming (stdin) el CSV anual de devengado mensual del MEF, conserva gobiernos locales
y agrega a municipalidad x rubro x categoria de gasto x (PP 0068 si/no). Uso: curl ... | python agg_mef.py 2025"""
import csv,sys,io,collections,gzip
y=sys.argv[1]
r=csv.reader(io.TextIOWrapper(sys.stdin.buffer,encoding='utf-8-sig',errors='replace',newline=''))
h=[c.strip().upper() for c in next(r)]; ix={c:i for i,c in enumerate(h)}
K=['SEC_EJEC','DEPARTAMENTO_EJECUTORA','PROVINCIA_EJECUTORA','DISTRITO_EJECUTORA','RUBRO','CATEGORIA_GASTO','TIPO_ACT_PROY']
N=['EJECUTORA_NOMBRE','DEPARTAMENTO_EJECUTORA_NOMBRE','PROVINCIA_EJECUTORA_NOMBRE','DISTRITO_EJECUTORA_NOMBRE']
V=['MONTO_PIA','MONTO_PIM']+[c for c in h if c.startswith('MONTO_DEVENGADO_')]
ki=[ix[c] for c in K]; vi=[ix[c] for c in V]; ng=ix['NIVEL_GOBIERNO']; pp=ix['PROGRAMA_PPTO']; ni=[ix[c] for c in N]
A={}; names={}; n=m=bad=0
f=lambda s: float(s) if s else 0.0
for row in r:
    n+=1
    if len(row)!=len(h): bad+=1; continue
    if row[ng]!='M': continue
    m+=1
    k=tuple(row[i] for i in ki)+('1' if row[pp].zfill(4)=='0068' else '0',)
    v=[f(row[i]) for i in vi]
    a=A.get(k)
    if a is None: A[k]=v; names[k[0]]=[row[i] for i in ni]
    else:
        for j,x in enumerate(v): a[j]+=x
with gzip.open(f'mef_{y}.csv.gz','wt',newline='') as o:
    w=csv.writer(o); w.writerow(['ANO']+K+['PP068']+N+V)
    for k,v in A.items(): w.writerow([y,*k,*names[k[0]],*[round(x,2) for x in v]])
print(y,'filas',n,'municipales',m,'malas',bad,'grupos',len(A),'muni',len(names),flush=True)
