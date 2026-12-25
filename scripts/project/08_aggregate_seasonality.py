# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from ann import *
o=pd.read_pickle('ann.pkl'); o=o[o.ano<=2025].copy()
print('## Agregado en soles: % de la inversion anual por tramo, rubro 18 vs otros')
r=[]
for v in('cap18','capno18','cap'):
    for y,g in o.groupby('ano'):
        w=g['pob']; tot=(g[f'{v}_an']*w).sum(); s=lambda ms:sum((g[f'{v}_m{m}']*w).sum() for m in ms)/tot*100
        r.append((v,y,s(range(1,7)),s([10,11,12]),s([12])))
R=pd.DataFrame(r,columns=['v','ano','s1','t4','dic']); R.to_csv('estacionalidad_agregada.csv',index=False)
print(R.pivot(index='ano',columns='v',values=['s1','t4','dic']).round(1).to_string())
per=lambda y:'pre' if y<=2018 else ('post' if y!=2020 else 'x'); R['p']=R.ano.map(per)
m=R[R.p!='x'].groupby(['v','p'])[['s1','t4','dic']].agg(['mean','std']).round(1); print(m.to_string())
from scipy.stats import ttest_ind
for v in('cap18','capno18','cap'):
    for k in('s1','t4','dic'): a=R[(R.v==v)&(R.p=='pre')][k]; b=R[(R.v==v)&(R.p=='post')][k]; print(v,k,'cambio',round(b.mean()-a.mean(),1),'p Welch',round(ttest_ind(a,b,equal_var=False).pvalue,3))
print('## Mismo dato por grupo de exposicion al canon (agregado en soles dentro del grupo)')
p=o[o.ano<=2018].groupby('ub').apply(lambda g:pd.Series(dict(E=(g.c*g.pob).sum()/max((g.cap_an*g.pob).sum(),1)))); o['E']=o.ub.map(p.E); o=o[o.E.notna()]
o['gr']=pd.cut(o.E,[-1,.01,.10,.30,99],labels=['<1%','1-10%','10-30%','>30%'])
q=[]
for (g,y),d in o.groupby(['gr','ano'],observed=True):
    tot=(d.cap_an*d.pob).sum(); q.append((g,y,d.ub.nunique(),sum((d[f'cap_m{m}']*d.pob).sum() for m in range(1,7))/tot*100,sum((d[f'cap_m{m}']*d.pob).sum() for m in (10,11,12))/tot*100))
Q=pd.DataFrame(q,columns=['gr','ano','n','s1','t4']); Q['p']=Q.ano.map(per); Q.to_csv('estacionalidad_exposicion.csv',index=False)
print(Q[Q.p!='x'].groupby(['gr','p'],observed=True)[['n','s1','t4']].mean().round(1).unstack().to_string())
print('## Regresion: T4 de cada muni-anio sobre exposicion')
o['t4']=np.where(o.cap_an>0,(o.cap_m10+o.cap_m11+o.cap_m12)/o.cap_an*100,np.nan)
for lab,d in(('2012-18',o[o.ano<=2018]),('2019-25 s/2020',o[(o.ano>=2019)&(o.ano!=2020)])):
    d=d[d.t4.between(0,100)].copy(); d['E1']=d.E.clip(upper=1); mm=pf.feols('t4~E1|ano',data=d,vcov={'CRV1':'dep'}); print(lab,'pp por exposicion 0->1:',round(mm._beta_hat[0],1),round(np.sqrt(mm._vcov[0,0]),1),'N',len(d))
print('## Inglaterra'); t=pd.read_csv('../../data/raw/t1/ritmo_trimestral.csv'); print(t[t.pais=='Inglaterra'].to_string(index=False)); 
x=pd.read_csv('../../data/raw/t1/eng_cap_trim.csv'); ev=pd.read_pickle('ev.pkl'); x['efs']=x.id.isin(ev.index)
z=x.pivot_table(index=['fy','id','efs'],columns='q',values='cap_q').dropna(); s=z.groupby(['fy','efs']).sum(); print((s[4]/s.sum(axis=1)*100).round(1).unstack().to_string())
print('## Concentracion del canon'); 
for y in(2018,2025): 
    d=o[o.ano==y].assign(k=lambda d:d.c*d.pob).sort_values('k',ascending=False); cs=d.k.cumsum()/d.k.sum(); print(y,'top 10 munis',round(cs.iloc[9]*100,1),'top 10%',round(cs.iloc[len(d)//10]*100,1),'% poblacion top10%',round(d.pob.iloc[:len(d)//10].sum()/d.pob.sum()*100,1),'sin canon',(d.k==0).sum())
