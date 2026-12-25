# AI-assisted: codigo generado con IA (limpieza y analisis de datos), revisado por David Vegas
import pandas as pd,re,numpy as np,glob
d=pd.read_csv('ro.csv',low_memory=False,encoding='utf-8-sig')
d=d[(d.status=='submitted')&d.LA_class.isin(['Shire District','Unitary Authority','Met District','London','Shire County'])].copy()
d['fy']=(d.year_ending//100-1).astype(str)+'-'+(d.year_ending//100%100).astype(str)
def nm(s): 
    s=re.sub(r'\b(UA|MBC|City of|City|Royal Borough of|London Borough of|Council|County|Borough|Upon|upon)\b','',str(s)); return re.sub(r'[^a-z]','',s.lower().replace('&','and'))
d['k']=d.LA_name.map(nm)
R=[]
for f in sorted(glob.glob('efs_*.html'))+['efs2627.html']:
    fy=f[4:11] if '_' in f else '2026-27'
    for t in pd.read_html(f):
        if t.shape[1]>=2 and 'ocal' in str(t.columns[0]):
            for r in t.itertuples(index=False): 
                R.append((fy,r[0],str(r[1])[:200]))
e=pd.DataFrame(R,columns=['fy','la','txt']); e['m']=e.txt.str.extract(r'£([\d.]+)m')[0].astype(float); e['k']=e.la.map(nm)
e.to_csv('efs_all.csv',index=False)
print(e.groupby('fy').agg(n=('la','nunique'),m=('m','sum')))
u=set(d.k); print('sin match',sorted(set(e[~e.k.isin(u)].la)))
d['res']=d[['RS_resunall_end_cy','RS_resoth_end_cy']].sum(axis=1); d['net']=d.RS_netrevexp_net_exp
d['soc']=(d.RS_asc_net_exp+d.RS_csc_net_exp)/d.RS_totsx_net_exp; d['ct']=d.RS_ctrtot_net_exp/d.RS_netrevexp_net_exp; d['resr']=d.res/d.RS_netrevexp_net_exp
d['efs2627']=d.k.isin(e[e.fy=='2026-27'].k); d['efs_ever']=d.k.isin(e.k)
up=d[d.LA_class!='Shire District']
print(d.groupby('fy').LA_name.nunique())
print(up.groupby(['fy','efs2627'])[['resr','soc','ct']].median().unstack().round(3).to_string())
print('agregado reservas/NRE',up.groupby('fy').apply(lambda x: round(x.res.sum()/x.net.sum(),3)).to_dict())
print(up[up.fy=='2025-26'][['RS_resunall_end_cy','RS_resoth_end_cy','RS_resdsg_end_cy','RS_resdsgadj_end_cy','net','soc','ct','resr']].describe().round(2).to_string())
d[['ONS_code','LA_name','LA_class','fy','net','res','resr','soc','ct','efs2627','efs_ever','RS_resdsg_end_cy','RS_resdsgadj_end_cy']].to_csv('eng_panel.csv',index=False)
