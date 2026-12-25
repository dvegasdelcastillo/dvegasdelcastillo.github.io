# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
import pyfixest as pf
from scipy.stats import chi2,t as tdist,f as fdist
EV={2012:7,2013:7,2014:6,2015:7,2016:7,2017:7,2018:7,2019:7,2020:9,2021:7,2022:7,2023:7,2024:7,2025:6,2026:7}
RS=[-5,-4,-3,-2,0,1,2,3,4]
def nm(r): return f"d_{'m' if r<0 else 'p'}{abs(r)}"
XS=[nm(r) for r in RS]
def wz(s,q=.99): return s.clip(s.quantile(1-q),s.quantile(q))
def load():
    W=pd.read_csv('../../data/raw/t1/panel.csv.gz',dtype={'ub':str}); W=W[W.pob>0].copy()
    for v in('tot','cap','cap18','capno18','canon'): W[v+'_pc']=W[v]/W.pob
    W['dep']=W.ub.str[:2]; W['prov']=W.ub.str[:4]; return W
def window(W,lo=-5,hi=4,trim=.99):
    D=W.copy(); D['rel']=D.mes-D.ano.map(EV)
    pay=D[D.rel==0][['ano','ub','canon_pc']].rename(columns={'canon_pc':'dose'}); D=D.merge(pay,on=['ano','ub'])
    if trim: D=D[D.dose<=D.dose.quantile(trim)]
    D=D[(D.rel>=lo)&(D.rel<=hi)&~((D.ano==2026)&(D.mes==12))].reset_index(drop=True)
    D['uy']=D.ub+D.ano.astype(str); D['um']=D.ub+'_'+D.mes.astype(str); D['ym']=D.ano*100+D.mes
    for r in range(lo,hi+1):
        if r!=-1: D[nm(r)]=D.dose*(D.rel==r)
    return D
def fit(D,y,xs=XS,fe='uy+ym+um',cl='ub'):
    return pf.feols(f"{y} ~ {'+'.join(xs)} | {fe}",data=D,vcov={'CRV1':cl})
def lin(m,names,w=None,G=None):
    k=list(m._coefnames); c=np.zeros(len(k))
    for i,n in enumerate(names): c[k.index(n)]=1 if w is None else w[i]
    b=m._beta_hat@c; s=np.sqrt(c@m._vcov@c); return b,s
def joint(m,names):
    k=list(m._coefnames); ix=[k.index(n) for n in names]; b=m._beta_hat[ix]; V=m._vcov[np.ix_(ix,ix)]
    return float(b@np.linalg.solve(V,b))
PRE=[nm(r) for r in(-5,-4,-3,-2)]; POST=[nm(r) for r in range(0,5)]
