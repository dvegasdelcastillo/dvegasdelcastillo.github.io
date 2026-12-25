# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from ann import *
o=pd.read_pickle('ann.pkl'); Y=list(range(2012,2026)); o=o[o.ano<=2025].copy()
# exposicion fijada ANTES de la reforma: canon minero acumulado 2012-2018 / inversion total 2012-2018
p=o[o.ano<=2018].groupby('ub').agg(c=('c','sum'),i=('cap_an','sum'),n=('ano','size')); p['E']=(p.c/p.i).where(p.i>0); p['E']=p.E.clip(upper=1)
o['E']=o.ub.map(p.E); o['bal']=o.ub.map(p.n)==7
print('exposicion',p.E.describe().round(3).to_dict(),'>0.2:',(p.E>.2).sum(),'>0.3',(p.E>.3).sum())
for v in('cap','cap18','capno18'):
    for t in('s1','jn','dic'): o[f'sh_{v}_{t}']=np.where(o[f'{v}_an']>0,o[f'{v}_{t}']/o[f'{v}_an']*100,np.nan)
o['trim4']=np.where(o.cap_an>0,(o.cap_m10+o.cap_m11+o.cap_m12)/o.cap_an*100,np.nan)
D=o[o.bal&o.E.notna()&(o.cap_an>0)].copy(); D=D[D[[f'cap_m{m}' for m in range(1,13)]].min(axis=1)>=0]
print('muni',D.ub.nunique(),'N',len(D))
D['hi']=(D.E>=D.drop_duplicates('ub').E.quantile(.75))*1.; print('cuartil alto desde E=',round(D.drop_duplicates('ub').E.quantile(.75),3))
print(D.groupby(['ano','hi'])[['sh_cap_s1','sh_cap_dic','trim4']].mean().unstack().round(1).to_string())
ys=[y for y in Y if y!=2018]
for v in ys: D[f'y{v}']=D.E*(D.ano==v); D[f'h{v}']=D.hi*(D.ano==v)
def es(D,y,pre,fe,lab,w=None):
    xs=[f'{pre}{v}' for v in ys]; m=pf.feols(f"{y} ~ {'+'.join(xs)} | {fe}",data=D.dropna(subset=[y]),vcov={'CRV1':'dep'},weights=w)
    P=[f'{pre}{v}' for v in range(2012,2018)]; w_=joint(m,P); pv=fdist.sf(w_/6,6,24)
    a=[f'{pre}{v}' for v in range(2019,2026)]; k=list(m._coefnames); c=np.zeros(len(k)); 
    for n in a: c[k.index(n)]=1/7
    for n in P: c[k.index(n)]=-1/7   # media post menos media pre (2012-2018, con 2018=0)
    print(f"{lab:44s} pre p={pv:.3f} | post-pre={c@m._beta_hat:.2f} ({np.sqrt(c@m._vcov@c):.2f}) | "+' '.join(f"{v}:{lin(m,[f'{pre}{v}'])[0]:.1f}({lin(m,[f'{pre}{v}'])[1]:.1f})" for v in ys),flush=True); return m
print('## DiD con intensidad: efecto de exposicion 0->1 sobre % de la inversion anual (pp)')
for y in('sh_cap_s1','sh_cap_dic','trim4','sh_cap18_s1','sh_cap18_dic','sh_capno18_s1','sh_capno18_dic'):
    es(D,y,'y','ub+ano',y+' continuo')
for y in('sh_cap_s1','sh_cap_dic','sh_capno18_s1'): es(D,y,'h','ub+ano',y+' cuartil alto vs resto')
for y in('sh_cap_s1','sh_cap_dic'): es(D,y,'y','ub+dy',y+' continuo, depto-anio'); es(D,y,'y','ub+ano',y+' ponderado inversion',w='pob')
D.to_pickle('did.pkl')
