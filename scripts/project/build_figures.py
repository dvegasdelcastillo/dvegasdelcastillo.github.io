# AI-assisted: Claude (Anthropic), 2026-12-24
"""Builds the tidy CSVs that the six project figures read (data/clean/).
Run after ann.py, 03, 04 and 10_england_efs_risk.py (see run_all.sh).
Sources: MEF open data (monthly accrued spending, transfers), INEI (population), MHCLG (revenue outturn, capital, EFS)."""
import importlib, json, os
from ann import *
OUT='../../data/clean/'; os.makedirs(OUT,exist_ok=True)
def save(name,df): df.to_csv(OUT+name,index=False); print(name,len(df),round(os.path.getsize(OUT+name)/1024),'KB')
W=load(); o=pd.read_pickle('ann.pkl')
g=json.load(open('../../data/geo/peru_districts_departments.topojson',encoding='utf-8'))   # INEI boundaries, updated to 2023
dep={d['properties']['code'][:2]:d['properties']['department'] for d in g['objects']['districts']['geometries']}

# Figure 1. Canon by department, year and month
c=W.groupby(['ano','mes','dep']).canon.sum().reset_index(); c['department']=c.dep.map(dep)
c=pd.concat([c.groupby(['ano','mes']).canon.sum().reset_index().assign(department='All Peru'),c[['ano','mes','department','canon']]])
c['share_year']=(c.canon/c.groupby(['department','ano']).canon.transform('sum')*100).round(1); c['million_soles']=(c.canon/1e6).round(2)
c=c[c.canon>0].rename(columns={'ano':'year','mes':'month'})[['department','year','month','million_soles','share_year']]; save('peru_mef_canon_department_month_2012-2026.csv',c)

# Figure 2. Canon per inhabitant by district and year (population fixed at 2018 or first year available)
d=W.groupby(['ub','ano']).canon_pc.sum().round(1).reset_index(); d.columns=['geo_code','year','canon_pc']; save('peru_mef_canon_district_2012-2026.csv',d)

# Figure 3. Cumulative investment per sol of canon, holding mining royalties and other formula transfers constant (model of 13)
r13=importlib.import_module('13_royalties_control'); X=r13.C+r13.R+r13.F
T=r13.add(o); T=T[T.ok&T.ano.between(2014,2025)].dropna(subset=X).copy(); q=[]
for v,lab in (('cap','All investment'),('cap18','Investment paid with canon and royalties')):
    acc=0
    for m in range(1,13):
        acc=acc+T[f'{v}_m{m}']; T['acc']=acc
        for per,sel in (('2014–2018',T.ano<=2018),('2019–2025',T.ano>=2019)):
            b,se=lin(reg(T[sel],'acc',X),['c']); q.append((per,lab,m,round(b,3),round(b-1.96*se,3),round(b+1.96*se,3)))
print('Figure 3 sample:',T.ub.nunique(),'municipalities')
save('peru_mef_cumulative_response_2014-2025.csv',pd.DataFrame(q,columns=['period','measure','month','soles','low','high']).sort_values(['measure','period','month']))

# Figure 4. Timing of investment by dependence on canon (weight of canon in 2012-2018 investment)
x=o[o.ano<=2025].copy(); p=x[x.ano<=2018].groupby('ub').apply(lambda t:(t.c*t.pob).sum()/max((t.cap_an*t.pob).sum(),1)); x['E']=x.ub.map(p); x=x[x.E.notna()]
x['group']=pd.cut(x.E,[-1,.01,.10,.30,99],labels=['Under 1%','1–10%','10–30%','Over 30%']).astype(str)
M={'Last quarter':(10,11,12),'December':(12,),'January to June':range(1,7)}; r=[]
def share(t,ms): return sum((t[f'cap_m{m}']*t['pob']).sum() for m in ms)/(t.cap_an*t['pob']).sum()*100
for (gr,y),t in x.groupby(['group','ano']):
    for k,ms in M.items(): r.append((gr,y,k,round(share(t,ms),2),t.ub.nunique()))
save('peru_mef_timing_by_dependence_2012-2025.csv',pd.DataFrame(r,columns=['canon_weight','year','part','share','municipalities']))

# Figure 5. Investment by fiscal quarter, Peru and England, four latest full years
r=[]; Q=lambda k:range(3*k-2,3*k+1)
for lab,sel in (('All municipalities',x.ano>0),('Almost no canon',x.group=='Under 1%'),('Canon-dependent',x.group=='Over 30%')):
    base=o[o.ano.between(2022,2025)] if lab=='All municipalities' else x[sel&x.ano.between(2022,2025)]
    for y,t in base.groupby('ano'):
        for k in (1,2,3,4): r.append(('Peru',lab,str(y),f'Q{k}',share(t,Q(k)),t.ub.nunique()))
e=pd.read_csv('../../data/raw/t1/eng_cap_trim.csv'); ev=pd.read_pickle('ev.pkl'); z=e.pivot_table(index=['fy','id'],columns='q',values='cap_q').dropna().reset_index()
# EFS status in the year observed: ev holds the financial year (ending year) of the first EFS, so support that came later does not count as already received
z['first']=z.id.map(ev).fillna(9999); z['end']=z.fy.str[:4].astype(int)+1
for lab,sel in (('All councils',z.end>0),('EFS that year or earlier',z['first']<=z.end),('EFS only in later years',(z['first']>z.end)&(z['first']<9999)),('Never received EFS',z['first']==9999)):
    for y,t in z[sel].groupby('fy'):
        for k in (1,2,3,4): r.append(('England',lab,y,f'Q{k}',t[k].sum()/t[[1,2,3,4]].sum().sum()*100,len(t)))
f5=pd.DataFrame(r,columns=['country','group','fiscal_year','quarter','share','governments']); f5['share']=f5.share.round(2); save('peru_england_investment_by_quarter_2022-2025.csv',f5)

# Figure 6. First EFS by reserves quartile, reserves measured 2, 3 or 4 years before
P=pd.read_pickle('eng.pkl'); X={(i,t):(r,c,n) for i,t,r,c,n in zip(P.id,P.fin,P.resr,P.LA_class,P.LA_name)}; r=[]
for lag in (2,3,4):
    for i in P.id.unique():
        first=ev.get(i,9999)
        for t in range(2021,2028):
            if t>first: break
            v=X.get((i,t-lag))
            if v is None or v[1]=='Shire District' or 'City of London' in v[2] or 'Scilly' in v[2]: continue
            r.append((lag,i,t,int(t==first),v[0]))
h=pd.DataFrame(r,columns=['lag','id','t','y','R']); h['q']=h.groupby(['lag','t']).R.transform(lambda s:pd.qcut(s,4,labels=False)+1)
a=h.groupby(['lag','q']).agg(first_efs=('y','sum'),council_years=('y','size'),median_reserves=('R','median')).reset_index()
z_=1.96; ph,n=a.first_efs/a.council_years,a.council_years; ce=(ph+z_**2/2/n)/(1+z_**2/n); ha=z_*np.sqrt(ph*(1-ph)/n+z_**2/4/n**2)/(1+z_**2/n)
a['rate']=(ph*100).round(2); a['low']=((ce-ha)*100).round(2); a['high']=((ce+ha)*100).round(2); a['median_reserves']=(a.median_reserves*100).round(1)
a['quartile']=a.q.map({1:'Lowest',2:'Second',3:'Third',4:'Highest'}); print(a.to_string())
print('sin 2021-22 (rezago 2):',h[(h.lag==2)&(h.t!=2022)].groupby('q').y.agg(['sum','size','mean']).round(4).to_string())
save('england_mhclg_first_efs_by_reserves_2020-2026.csv',a[['lag','quartile','rate','low','high','first_efs','council_years','median_reserves']])
