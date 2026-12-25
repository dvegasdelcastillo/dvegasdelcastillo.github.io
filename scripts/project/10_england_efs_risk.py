# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
import pandas as pd,numpy as np,re,warnings; warnings.filterwarnings('ignore')
import statsmodels.api as sm, statsmodels.formula.api as smf
from scipy.stats import mannwhitneyu as mw
exec(open('eng_base.py').read().split("print(L.groupby")[0]+"\ndef k(s):"+open('eng_base.py').read().split("def k(s):")[1].split("nmv=")[0])
nmv=L[L.fin>=2024].sort_values('fin').drop_duplicates('id',keep='last')[['id','LA_name','LA_class']]; old=L.sort_values('fin').drop_duplicates('id',keep='last'); old=old[~old.id.isin(nmv.id)][['id','LA_name','LA_class']]
nmv=pd.concat([nmv,old]); nmv['k']=nmv.LA_name.map(k); mp=nmv.drop_duplicates('k').set_index('k').id.to_dict(); mp['medway']='E06000035'
e['w']=e.txt.str.contains('withdrew'); e['k']=e.la.map(k); e['id']=e.k.map(mp); e['fin']=e.fy.str[:4].astype(int)+1
print('sin id',e[e.id.isna()].la.unique()); chk=e.merge(nmv[['id','LA_name']],on='id'); print(chk[['la','LA_name']].drop_duplicates().to_string(index=False)[:3000])
ev=e[~e.w&e.id.notna()].groupby('id').fin.min(); evw=e[e.id.notna()].groupby('id').fin.min()
print('primer EFS por ejercicio',ev.value_counts().sort_index().to_dict(),'total',len(ev))
PAN=L[['id','LA_name','LA_class','fin','net','res','resr','soc','ct','cap']].copy(); PAN=PAN[(PAN.net>0)&PAN.resr.notna()]
PAN.to_pickle('eng.pkl'); ev.to_pickle('ev.pkl'); evw.to_pickle('evw.pkl')
def risk(events,up=True,lag=2):
    r=[]
    X=PAN.set_index(['id','fin'])
    for i,g in PAN.groupby('id'):
        f=events.get(i,9999)
        for t in range(2021,2028):
            if t>f: break
            if (i,t-lag) not in X.index: continue
            x=X.loc[(i,t-lag)]; p=X.loc[(i,t-lag-3)].resr if (i,t-lag-3) in X.index else np.nan
            r.append(dict(id=i,LA_name=x.LA_name,cl=x.LA_class,t=t,y=int(t==f),R=x.resr,dR=x.resr-p,soc=x.soc,ct=x.ct,ln=np.log(x.net),capr=x.cap/x.net))
    H=pd.DataFrame(r); H=H[H.t!=2022]
    if up: H=H[(H.cl!='Shire District')&~H.LA_name.str.contains('City of London|Scilly')]
    return H
def cll(H,rhs):
    return smf.glm('y ~ '+rhs,data=H,family=sm.families.Binomial(sm.families.links.CLogLog())).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(H.id)[0]})
H=risk(ev); H['R10']=H.R*10; H['dR10']=H.dR*10; H['soc10']=H.soc*10; H['ct10']=H.ct*10
print('council-anios',len(H),'councils',H.id.nunique(),'eventos',H.y.sum(),H.groupby('t').y.agg(['size','sum']).T.to_string())
for lab,rhs in (('solo reservas','R10+C(t)'),('+clase, tamanio, gasto social, council tax','R10+soc10+ct10+ln+C(cl)+C(t)'),('+cambio 3 anios','R10+dR10+soc10+ct10+ln+C(cl)+C(t)')):
    m=cll(H.dropna(subset=['dR'] if 'dR' in rhs else ['R']),rhs); p=m.params; ci=m.conf_int()
    print(lab,'N',int(m.nobs),'ev',int(m.model.endog.sum()),' '.join(f"{v}: HR={np.exp(p[v]):.2f} [{np.exp(ci.loc[v,0]):.2f},{np.exp(ci.loc[v,1]):.2f}] p={m.pvalues[v]:.3f}" for v in p.index if v in('R10','dR10','soc10','ct10','ln')),flush=True)
# riesgo previsto
m=cll(H,'R10+C(t)'); 
for r in(.1,.2,.3,.4,.6): print('riesgo anual medio con reservas',r,round(m.predict(H.assign(R10=r*10)).mean()*100,1),'%')
H['q']=H.groupby('t').R.transform(lambda s:pd.qcut(s,4,labels=False)+1); print('tasa anual por cuartil de reservas (t-2)',(H.groupby('q').y.agg(['mean','sum','size'])).round(3).to_string())
# robustez
for lab,E_,up,lag in(('incl. solicitudes retiradas',evw,True,2),('incl. districts',ev,False,2),('rezago 3',ev,True,3),('rezago 4',ev,True,4)):
    G=risk(E_,up,lag); G['R10']=G.R.clip(-.5,3)*10; m=cll(G,'R10+C(cl)+C(t)'); print(lab,'N',int(m.nobs),'ev',int(G.y.sum()),'HR',round(np.exp(m.params.R10),2),np.exp(m.conf_int().loc['R10']).round(2).tolist(),'p',round(m.pvalues.R10,4))
G=H[H.t>=2024]; m=cll(G.assign(),'R10+C(cl)+C(t)'); print('solo 2023-24 en adelante HR',round(np.exp(m.params.R10),2),np.exp(m.conf_int().loc['R10']).round(2).tolist())
# fuera de muestra
def auc(s,y): return mw(s[y==1],s[y==0]).statistic/((y==1).sum()*(y==0).sum())
tr=H[H.t<=2025]; m=smf.glm('y~R10+soc10',data=tr,family=sm.families.Binomial(sm.families.links.CLogLog())).fit()
for t in(2026,2027): te=H[H.t==t]; print('AUC fuera de muestra',t,'solo reservas',round(auc(-te.R,te.y),2),'modelo',round(auc(m.predict(te),te.y),2),'n',len(te),'ev',te.y.sum())
H.to_csv('eng_riesgo.csv',index=False)
