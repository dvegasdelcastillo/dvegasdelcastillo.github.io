# AI-assisted: codigo generado con IA (recoleccion y limpieza de datos), revisado por David Vegas
# Panel ingles por council 2012-13 a 2025-26 (reservas, gasto, council tax, capital) y series trimestrales.
import pandas as pd,numpy as np,re,warnings; warnings.filterwarnings('ignore')
O='ro_old/'; CL={'UA','MD','L','SC','SD','LB'}
n=lambda s:pd.to_numeric(s,errors='coerce')
def nm(s):
    s=re.sub(r'\b(UA|MBC|BC|DC|CC|City of|City|Royal Borough of|London Borough of|Council|County|Borough|Upon|upon)\b','',str(s)); return re.sub(r'[^a-z]','',s.lower().replace('&','and'))
def head(v,j,k=10): return re.sub(r'\s+',' ',' '.join(str(x) for x in v.iloc[:k,j] if str(x)!='nan'))
PAT={'soc_c':r'(^|\s)children social care','soc_a':'adult social care','tsx':r'total service expenditure \(total','net':r'net revenue expenditure \(total|805 net revenue expenditure','ct':'council tax requirement',
 'oth':'other earmarked financial reserves level','una':'unallocated financial reserves level'}
R=[]
for f,fy in (('RS_1213.xls','2012-13'),('RS_1314.xls','2013-14'),('RS_1415.xls','2014-15'),('RS_1516.xlsx','2015-16'),('RS_1617.xlsx','2016-17')):
    X=pd.read_excel(O+f,sheet_name=None,header=None); X={k:v for k,v in X.items() if 'LA Data' in k}
    v=None
    for k,x in X.items():   # hoja con niveles al 31 de marzo
        t=[head(x,j,7) for j in range(x.shape[1])]
        if any('31 March' in a and 'eserves' in a and 'HRA' not in a for a in t): v=x; T=t; break
    c={}
    lo=0
    for j,a in enumerate(T):
        if 'reserves at 31 march' in a.lower() or 'levels at 31 march' in a.lower(): lo=j; break
    for key,p in PAT.items():
        for j,a in enumerate(T):
            if key in('oth','una') and (j<lo or 'ppropriation' in a): continue
            if re.search(p,a,re.I): c[key]=j; break
    e=next(j for j in range(3) if v[j].astype(str).str.match(r'E\d{4}$').sum()>100); ons=next((j for j in range(3) if v[j].astype(str).str.match(r'E\d{8}$').sum()>100),None)
    cl=next(j for j in range(2,6) if v[j].astype(str).str.strip().isin(CL).sum()>100)
    d=pd.DataFrame({'ecode':v[e],'ONS_code':v[ons] if ons is not None else np.nan,'LA_name':v[cl-2 if ons is None and str(v.iloc[20,cl-1])=='nan' else (cl-2 if cl>=3 else 1)],'cl':v[cl].astype(str).str.strip(),**{k:n(v[j]) for k,j in c.items()}})
    if v is not next(iter(X.values())):   # la hoja de niveles deja vacio el gasto: tomarlo de la primera hoja
        w=next(iter(X.values())); ew=w.set_index(e); ap=d.ecode.map(lambda z:z)
        for key in ('soc_c','soc_a','tsx','net','ct'):
            tj=next(j for j in range(w.shape[1]) if re.search(PAT[key],head(w,j,7),re.I)); d[key]=d.ecode.map(n(ew[tj])[lambda z:~z.index.duplicated()])
        ini={kk:round(n(w[next(j for j in range(60,w.shape[1]) if re.search(PAT[kk],head(w,j,7),re.I) and 'ppropriation' not in head(w,j,7))])[w[e].astype(str).str.match(r'E\d{4}$')].sum()/1e3) for kk in('una','oth')}; print('  saldo al 1 abr',ini)
    d=d[d.ecode.astype(str).str.match(r'E\d{4}$')]; d['fy']=fy; print(fy,k,c,len(d),d.LA_name.iloc[0],'todas: una',round(d.una.sum()/1e3),'oth',round(d.oth.sum()/1e3)); R.append(d)
o=pd.concat(R); o=o[o.cl.isin(CL)]
br=o.dropna(subset=['ONS_code']).drop_duplicates('ecode',keep='last').set_index('ecode').ONS_code
o['ONS_code']=o.ONS_code.fillna(o.ecode.map(br)); print('sin ONS',o[o.ONS_code.isna()].LA_name.unique())
o['res']=o.oth+o.una; o['soc']=(o.soc_c+o.soc_a)/o.tsx; o['ct']=o.ct/o.net; o['resr']=o.res/o.net
p=pd.read_csv('eng_panel.csv'); M={'UA':'Unitary Authority','MD':'Met District','L':'London','LB':'London','SC':'Shire County','SD':'Shire District'}; o['LA_class']=o.cl.map(M)
L=pd.concat([o[['ONS_code','LA_name','LA_class','fy','net','res','resr','soc','ct']],p[['ONS_code','LA_name','LA_class','fy','net','res','resr','soc','ct']]])
# codigos ONS que cambian sin fusion material -> codigo vigente
CH={'E06000048':'E06000057','E08000020':'E08000037','E07000097':'E07000242','E07000100':'E07000240','E07000101':'E07000243','E07000104':'E07000241','E08000016':'E08000038','E08000019':'E08000039'}
L['id']=L.ONS_code.replace(CH)
# capital sin directivas s16(2)(b) (son justamente el EFS) ni LSVT
K=[]
for f,fy,sh in (('cor1213.xls','2012-13',0),('cor1314.xls','2013-14',0),('cor1415.xls','2014-15',0),('cor1516.xls','2015-16',0),('cor1617.xlsx','2016-17',0)):
    s=[x for x in pd.ExcelFile(O+f).sheet_names if 'inanc' in x][0]; v=pd.read_excel(O+f,sheet_name=s,header=None); e=next(j for j in range(3) if v[j].astype(str).str.match(r'E\d{4}$').sum()>100)
    T=[head(v,j,7 if fy!='2015-16' else 2) for j in range(12)]; g=lambda p:next(j for j,a in enumerate(T) if re.search(p,a,re.I))
    a,b,t=g('treated as cap'),g('LSVT'),g('TOTAL (CAPITAL )?EXPENDITURE AND OTHER')
    d=pd.DataFrame({'ecode':v[e],'cap':n(v[t])-n(v[a]).fillna(0)-n(v[b]).fillna(0),'dir':n(v[a])}); d=d[d.ecode.astype(str).str.match(r'E\d{4}$')]; d['id']=d.ecode.map(br).replace(CH); d['fy']=fy; K.append(d)
x=pd.read_excel(O+'cor1718a1.xlsx',sheet_name=None,header=None)
for k,v in x.items():
    if v.shape[0]<350: continue
    T=[head(v,j,6) for j in range(v.shape[1])]; J=[j for j,a in enumerate(T) if re.search(r'alltot.*expgrandtot|alltot_expgrandtot',a,re.I)]
    if J:
        o1=next(j for j in range(4) if v[j].astype(str).str.match(r'E\d{8}$').sum()>100); d=pd.DataFrame({'id':v[o1].replace(CH),'cap':n(v[J[0]]),'fy':'2017-18'}); K.append(d[d.id.astype(str).str.match(r'E\d{8}$')]); print('2017-18',k,T[J[0]][:120]); break
else: print('2017-18 columnas',[(k,v.shape) for k,v in x.items()],[a[:90] for a in T if 'tot' in a.lower()][-12:])
c=pd.read_csv(O+'Capital_time_series_data_wide_24_03_26.csv',low_memory=False); c['fy']=(c.PeriodCode//100-1).astype(str)+'-'+(c.PeriodCode//100%100).astype(str)
K.append(pd.DataFrame({'id':c.ONS_Code.replace(CH),'cap':n(c.EandR1_alltot_expgrandtot),'fy':c.fy}))
Q=[]; S=pd.read_excel(O+'cpr2.ods',sheet_name=None,header=None,engine='calamine')
for k,v in S.items():
    m=re.match(r'(20\d\d-\d\d)_Q1(?:-Q(\d))?_',k)
    if not m: continue
    h=v.iloc[5].astype(str).map(lambda s:re.sub(r'\s+',' ',s)); t=[j for j in h.index if h[j].startswith('Total capital expenditure')][0]
    d=pd.DataFrame({'id':v[2].replace(CH),'LA_name':v[3],'fy':m[1],'q':int(m[2] or 1),'ytd':n(v[t])}); Q.append(d[d.id.astype(str).str.match(r'E0[6-9]\d{6}$|E10\d{6}$')])
Q=pd.concat(Q).drop_duplicates(['id','fy','q']).sort_values(['id','fy','q']); Q['cap_q']=Q.ytd-Q.groupby(['id','fy']).ytd.shift().fillna(0)
Q.to_csv('eng_cap_trim.csv',index=False); print('trimestral capital',Q.groupby(['fy','q']).agg(n=('ytd','count'),bn=('cap_q',lambda s:round(s.sum()/1e6,2))).unstack().to_string())
f=Q[(Q.fy=='2025-26')&(Q.q==4)]; K.append(pd.DataFrame({'id':f.id,'cap':f.ytd,'fy':f.fy}))
K=pd.concat(K).dropna(subset=['id']).drop_duplicates(['id','fy']); L=L.merge(K[['id','fy','cap','dir']],on=['id','fy'],how='left')
fl=p.sort_values('fy').drop_duplicates('ONS_code',keep='last'); fl['id']=fl.ONS_code.replace(CH); L=L.merge(fl[['id','efs2627']].drop_duplicates('id'),on='id',how='left')
L.to_csv('eng_panel_largo.csv',index=False)
print(L.groupby('fy').agg(n=('id','nunique'),net=('net',lambda s:round(s.sum()/1e6,1)),res=('res',lambda s:round(s.sum()/1e6,1)),cap=('cap',lambda s:round(s.sum()/1e6,1)),ncap=('cap','count'),soc=('soc','median'),ct=('ct','median')).round(3).to_string())
u=L[(L.LA_class!='Shire District')&~L.LA_name.astype(str).str.contains('City of London|Scilly')]; g=u[u.resr.notna()].groupby('id').fy.nunique(); b=u[u.id.isin(g[g==14].index)]
print('balanceado 14 anios',b.id.nunique(),'EFS',b[b.efs2627==True].id.nunique()); print(b.groupby(['fy','efs2627']).resr.median().unstack().round(3).to_string())
b['capr']=b.cap/b.net; print(b.groupby(['fy','efs2627'])[['soc','capr']].median().unstack().round(3).to_string())
q=pd.read_excel(O+'qru2.ods',sheet_name='Timeseries',header=None,engine='calamine'); q.columns=q.iloc[6]; q=q.iloc[8:]; q=q[q.LACode.astype(str).str.match(r'E0[6-9]\d{6}$|E10\d{6}$')]
q=q[['yyyy_yy','Qq','LACode','LA_Name','LA_Class','socprot1a','socprot1b','servicetotxedu','netcurrtot']]; q.to_csv('eng_corriente_trim.csv',index=False); print(q.groupby(['yyyy_yy','Qq']).size().unstack().to_string())
