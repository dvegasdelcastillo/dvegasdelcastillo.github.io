# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from ann import *
o=pd.read_pickle('ann.pkl'); T=o[o.ok&o.ano.between(2014,2025)].dropna(subset=['cl1','cl2']).copy()
for v in('c','cl1','cl2'): T[v+'P']=T[v]*T.post
xs=['c','cl1','cl2']; xp=xs+[x+'P' for x in xs]
print('## 1. Cambio 2019 por tramo; pre / cambio')
for y in('cap18','capno18','cap'):
    for lab,fe,q in(('EF muni+anio','ub+ano',T.ano>0),('EF muni+depto-anio','ub+dy',T.ano>0),('sin 2020','ub+ano',T.ano!=2020),('EF muni x periodo + anio','up+ano',T.ano>0)):
        print(f'{y:8s} {lab:26s}',' | '.join(f"{t}: {f(lin(m,['c']))} -> {f(lin(m,['cP']))}" for t in('s1','jn','dic','an') for m in [reg(T[q],f'{y}_{t}',xp,fe)]),flush=True)
print('## 2. Adelanto y pago grande por separado 2019-2025')
D=T[T.ano>=2019]
for lab,q in(('todos',D.ano>0),('sin 2020',D.ano!=2020),('2022-25',D.ano>=2022)):
    for y in('cap18','cap'):
        for v in('adv','big'):
            r=[lin(reg(D[q],f'{y}_m{i}',['adv','big','cl1','cl2']),[v])[0] for i in range(1,13)]
            print(lab,y,v,np.round(r,3),'s1',f(lin(reg(D[q],f'{y}_s1',['adv','big','cl1','cl2']),[v])),'anual',f(lin(reg(D[q],f'{y}_an',['adv','big','cl1','cl2']),[v])),flush=True)
print('corr adv,big (within)',D.assign(a=D.adv-D.groupby('ub').adv.transform('mean'),b=D.big-D.groupby('ub').big.transform('mean'))[['a','b']].corr().iloc[0,1])
print('## 3. Placebo canon futuro')
for lab,q in(('2014-18',T.ano<=2018),('2019-25',T.ano>=2019),('2014-25',T.ano>0)):
    for y in('cap18','cap'):
        for t in('s1','an'):
            m=reg(T[q].dropna(subset=['cf1']),f'{y}_{t}',xs+['cf1']); print(lab,y,t,'futuro',f(lin(m,['cf1'])),'propio',f(lin(m,['c'])),flush=True)
print('## 4. Robustez de la absorcion en el mismo anio')
for y in('cap18_an','cap_an'):
    for lab,D,x,fe,w in(('base',T,xs,'ub+ano',None),('solo distritales',T[T.ub.str[4:]!='01'],xs,'ub+ano',None),('pob>=2000',T[T.pob>=2000],xs,'ub+ano',None),('ponderado pob',T,xs,'ub+ano','pob'),('sin rezagos',T,['c'],'ub+ano',None),('solo receptores todos los anios',T[T.groupby('ub').c.transform('min')>0],xs,'ub+ano',None),('EF prov-anio',T.assign(py=T.prov+T.ano.astype(str)),xs,'ub+py',None),('incl. extremos',o[o.ano.between(2014,2025)].dropna(subset=['cl1','cl2']),xs,'ub+ano',None),('2012-2025 sin rezagos',o[o.ok&(o.ano<=2025)],['c'],'ub+ano',None)):
        print(f'{y:9s} {lab:32s} N={len(D)}',f(lin(reg(D,y,x,fe,w=w),['c'])),flush=True)
    v=[lin(reg(T[T.dep!=d],y,xs),['c'])[0] for d in sorted(T.dep.unique())]; print('  dejar un depto fuera: min',round(min(v),3),'max',round(max(v),3),'sin depto',sorted(T.dep.unique())[int(np.argmin(v))],sorted(T.dep.unique())[int(np.argmax(v))])
    # primeras diferencias
    Z=o[o.ok&(o.ano<=2025)].sort_values(['ub','ano']); g=Z.groupby('ub'); Z['dy_']=g[y].diff(); Z['dc']=g.c.diff(); Z['dc1']=g.cl1.diff(); Z['dc2']=g.cl2.diff(); Z=Z.dropna(subset=['dy_','dc','dc1','dc2']); m=pf.feols('dy_ ~ dc+dc1+dc2 | ano',data=Z,vcov={'CRV1':'dep'}); print('  primeras diferencias',f(lin(m,['dc'])),'t-1',f(lin(m,['dc1'])),'t-2',f(lin(m,['dc2'])))
    # terciles de tamano
    q3=pd.qcut(T.groupby('ub').pob.first(),3,labels=['peq','med','gra']); print('  por tamano',{k:f(lin(reg(T[T.ub.map(q3)==k],y,xs),['c'])) for k in('peq','med','gra')})
