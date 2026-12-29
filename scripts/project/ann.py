# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
# panel municipio-anio con gasto acumulado por tramo (equivale exactamente al modelo mensual interactuado por mes)
from base import *
def build():
    W=load(); K=['ub','ano']
    o=W.groupby(K).agg(pob=('pob','first'),dep=('dep','first'),prov=('prov','first'),c=('canon_pc','sum'))
    o['adv']=W[W.mes<=3].groupby(K).canon_pc.sum(); o['adv']=o.adv.fillna(0); o['big']=o.c-o.adv
    for v in('cap18','capno18','cap'):
        P=W.pivot_table(index=K,columns='mes',values=v+'_pc',fill_value=0)
        for m in range(1,13): o[f'{v}_m{m}']=P[m]
        o[f'{v}_s1']=P[[1,2,3,4,5,6]].sum(axis=1); o[f'{v}_jn']=P[[7,8,9,10,11]].sum(axis=1); o[f'{v}_dic']=P[12]; o[f'{v}_an']=P.sum(axis=1)
    o=o.reset_index(); B=o.set_index(K).c
    for k,n in((1,'cl1'),(2,'cl2'),(-1,'cf1')): o[n]=[B.get((u,y-k),np.nan) for u,y in zip(o.ub,o.ano)]
    o['dy']=o.dep+o.ano.astype(str); o['post']=(o.ano>=2019)*1.; o['up']=o.ub+o.post.astype(str)
    # top 1% of investment or canon per inhabitant, measured on complete years only (2026 is still open)
    mx=o[o.ano<=2025].groupby('ub')[['cap_an','c']].max(); o['ok']=o.ub.isin(mx.index[(mx.cap_an<=mx.cap_an.quantile(.99))&(mx.c<=mx.c.quantile(.99))])
    return o
def reg(D,y,xs,fe='ub+ano',cl='dep',w=None): return pf.feols(f"{y} ~ {'+'.join(xs)} | {fe}",data=D,vcov={'CRV1':cl},weights=w)
f=lambda t:f"{t[0]:.3f} ({t[1]:.3f})"
if __name__=='__main__': build().to_pickle('ann.pkl')
