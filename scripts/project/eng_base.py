# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
import pandas as pd,numpy as np,re,warnings; warnings.filterwarnings('ignore')
L=pd.read_csv('../../data/raw/t1/eng_panel_largo.csv'); e=pd.read_csv('../../data/raw/t1/efs_all.csv')
L['fin']=L.fy.str[:4].astype(int)+1   # anio en que cierra el ejercicio (31 marzo)
print(L.groupby(['fy','LA_class']).id.nunique().unstack().to_string()); print('dup',L.duplicated(['id','fy']).sum()); print(L[['net','res','resr','soc','ct','cap']].describe().round(2).to_string())
print('res==0',(L.res==0).sum(),'net<=0',(L.net<=0).sum(),'nan res',L.res.isna().sum())
def k(s): 
    s=str(s).lower().replace('&','and'); s=re.sub(r'\b(ua|mbc|bc|dc|cc|city of|city|royal borough of|london borough of|council|county|borough|upon)\b','',s); return re.sub('[^a-z]','',s)
nmv=L.sort_values('fin').drop_duplicates('id',keep='last')[['id','LA_name','LA_class']]; nmv['k']=nmv.LA_name.map(k)
e['w']=e.txt.str.contains('withdrew'); e['k']=e.la.map(k); mp=nmv.drop_duplicates('k').set_index('k').id
miss=sorted(set(e.la[~e.k.isin(mp.index)])); print('sin match',miss); 
for m in miss: print(m,'->',nmv[nmv.LA_name.str.contains(m.split()[0].strip(','),case=False)][['id','LA_name']].values.tolist()[:6])
print(nmv[nmv.k.duplicated(keep=False)])
