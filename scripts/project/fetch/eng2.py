# AI-assisted: codigo generado con IA (limpieza y analisis de datos), revisado por David Vegas
import pandas as pd,numpy as np,statsmodels.formula.api as smf
d=pd.read_csv('eng_panel.csv'); r=pd.read_csv('ro.csv',low_memory=False,encoding='utf-8-sig')
e=pd.read_csv('efs_all.csv')
# correcciones de nombre
print(d[d.LA_name.str.contains('Sussex|Medway|Worcestershire|Woking')].LA_name.unique()); 
fix={'East Sussex':'East Sussex','Medway':'Medway','Worcestershire':'Worcestershire','Woking':'Woking BC'}
cur=e[e.fy=='2026-27'].la.tolist()
x=d[d.fy=='2025-26'].copy()
for k in fix:
    if k in cur: x.loc[x.LA_name.str.startswith(fix[k]),'efs2627']=True; d.loc[d.LA_name.str.startswith(fix[k]),'efs2627']=True
print('EFS26-27 emparejados',int(x.efs2627.sum()),'de',len(cur)); print('por clase',x[x.efs2627].LA_class.value_counts().to_dict())
u=x[x.LA_class!='Shire District'].copy(); u['dsg']=-(u.RS_resdsgadj_end_cy.fillna(0))/u.net; u['y']=u.efs2627.astype(int); u=u[~u.LA_name.str.contains('City of London|Scilly')]
print(len(u),u.groupby('y')[['resr','soc','ct','dsg']].median().round(3))
from scipy.stats import mannwhitneyu as mw
for c in('resr','soc','ct','dsg'): print(c,round(mw(u[u.y==1][c],u[u.y==0][c]).pvalue,4))
u['q']=pd.qcut(u.resr,4,labels=False)+1; print(u.groupby('q').y.agg(['mean','sum','size']).round(2))
b=d[(d.LA_class!='Shire District')&~d.LA_name.str.contains('City of London|Scilly')]; full=b.groupby('ONS_code').fy.nunique(); b=b[b.ONS_code.isin(full[full==9].index)]
print('panel balanceado',b.ONS_code.nunique()); print(b.groupby(['fy','efs2627']).resr.median().unstack().round(3))
d.to_csv('eng_panel.csv',index=False)
