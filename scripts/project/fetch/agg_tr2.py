# AI-assisted: codigo generado con IA (limpieza y analisis de datos), revisado por David Vegas
import pandas as pd,sys
o=[]
for y in range(2012,2019):
    u=f'https://fs.datosabiertos.mef.gob.pe/datastorefiles/{y}-Transferencias.csv'
    try: d=pd.read_csv(u,dtype=str,encoding='utf-8-sig',encoding_errors='replace',on_bad_lines='warn')
    except Exception as e: print(y,e); continue
    d=d[d.TIPO_ENTIDAD=='M']
    for c in('MONTO_AUTORIZADO','MONTO_ACREDITADO'): d[c]=pd.to_numeric(d[c],errors='coerce')
    g=d.groupby(['ANO_PRC','MES_PRC','GRUPO_TRANSFERENCIA_NOMBRE','SEC_EJEC','EJECUTORA_NOMBRE','DEPARTAMENTO_EJECUTORA','PROVINCIA_EJECUTORA','DISTRITO_EJECUTORA','RUBRO','RUBRO_NOMBRE','RECURSO','RECURSO_NOMBRE'],dropna=False)[['MONTO_AUTORIZADO','MONTO_ACREDITADO']].sum().reset_index(); o.append(g); print(y,len(d),len(g),flush=True)
pd.concat(o).to_csv('transf_2012_2018.csv.gz',index=False)
