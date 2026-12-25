# AI-assisted: codigo generado con IA (limpieza y analisis de datos), revisado por David Vegas
import pandas as pd,numpy as np,glob
MS=['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
S={c:str for c in['SEC_EJEC','DEPARTAMENTO_EJECUTORA','PROVINCIA_EJECUTORA','DISTRITO_EJECUTORA','RUBRO','CATEGORIA_GASTO']}
O=[];A=[]
for f in sorted(glob.glob('mef_20*.csv.gz')):
    d=pd.read_csv(f,dtype=S); d=d[d.EJECUTORA_NOMBRE.str.startswith('MUNICIPALIDAD')]
    d['ub']=d.DEPARTAMENTO_EJECUTORA+d.PROVINCIA_EJECUTORA+d.DISTRITO_EJECUTORA
    A.append(d.groupby(['ANO','ub','CATEGORIA_GASTO'])[['MONTO_PIA','MONTO_PIM']].sum().reset_index())
    for nm,q in(('tot',d.index==d.index),('cap',d.CATEGORIA_GASTO=='6'),('cap18',(d.CATEGORIA_GASTO=='6')&(d.RUBRO=='18')),('capno18',(d.CATEGORIA_GASTO=='6')&(d.RUBRO!='18')),('pp68',d.PP068==1)):
        g=d[q].groupby(['ANO','ub'])[['MONTO_DEVENGADO_'+m for m in MS]].sum(); g.columns=range(1,13)
        x=g.stack().rename('v').reset_index(); x.columns=['ano','ub','mes','v']; x['k']=nm; O.append(x)
L=pd.concat(O); W=L.pivot_table(index=['ano','ub','mes'],columns='k',values='v',fill_value=0).reset_index()
p=pd.read_excel('pob.xlsx',header=None).iloc[6:]; p[0]=p[0].astype(str).str.zfill(6); p=p.iloc[:,[0]+list(range(2,11))]; p.columns=['ub']+list(range(2018,2027))
p=p.melt('ub',var_name='ano',value_name='pob'); p['pob']=pd.to_numeric(p['pob'],errors='coerce'); p=p.dropna()
p0=p.sort_values('ano').drop_duplicates('ub').set_index('ub')['pob']  # poblacion fija: 2018 (o primer anio disponible)
W=W.merge(p.rename(columns={'pob':'pob_anual'}),on=['ub','ano'],how='left'); W['pob']=W.ub.map(p0)
t=pd.concat([pd.read_csv(f,low_memory=False,dtype={'SEC_EJEC':str,'DEPARTAMENTO_EJECUTORA':str,'PROVINCIA_EJECUTORA':str,'DISTRITO_EJECUTORA':str}) for f in('transf_2012_2018.csv.gz','transf_muni_mes.csv.gz')])
for c in('DEPARTAMENTO','PROVINCIA','DISTRITO'): t[c+'_EJECUTORA']=t[c+'_EJECUTORA'].str.zfill(2)
t['ub']=t.DEPARTAMENTO_EJECUTORA+t.PROVINCIA_EJECUTORA+t.DISTRITO_EJECUTORA; t=t[t.GRUPO_TRANSFERENCIA_NOMBRE=='RECURSOS AUTORIZADOS']
c=t[t.RECURSO_NOMBRE=='CANON MINERO'].groupby(['ANO_PRC','ub','MES_PRC']).MONTO_ACREDITADO.sum().rename('canon').reset_index(); c.columns=['ano','ub','mes','canon']
W=W.merge(c,on=['ano','ub','mes'],how='left').fillna({'canon':0})
e=pd.read_csv('emergencia2.csv',dtype={'ubigeo':str})
for k in(97,124,149,140): W[f'd{k}']=W.ub.isin(set(e[e.ds==k].ubigeo)|{'100109'}).astype(int)
W.to_parquet('panel.parquet'); pd.concat(A).to_csv('ppto.csv',index=False)
print(W.shape,W.groupby('ano').ub.nunique().to_dict(),'pob nula',W['pob'].isna().sum())
