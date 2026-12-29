# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from base import *
W=load(); A=pd.read_pickle('anual.pkl')
mxc=A[A.ano<=2025].groupby('ub')[['cap','c']].max(); good=mxc[(mxc.cap<=mxc.cap.quantile(.99))&(mxc.c<=mxc.c.quantile(.99))].index
print('municipios',len(mxc),'incluidos',len(good))
B=A.set_index(['ub','ano']).c
W['ca']=[B.get(k,np.nan) for k in zip(W.ub,W.ano)]
for k in(1,2,-1): W[f'cl{k}' if k>0 else 'cf1']=[B.get((u,y-k),np.nan) for u,y in zip(W.ub,W.ano)]
print('## A. En que mes se gasta el canon del anio (EF muni x mes calendario + anio-mes; SIN EF muni-anio)')
res={}
for lab,(a,b) in {'2014-2018':(2014,2018),'2019-2025':(2019,2025),'2014-2025':(2014,2025)}.items():
    for y in('cap18_pc','cap_pc'):
        D=W[W.ub.isin(good)&W.ano.between(a,b)].dropna(subset=['cl1','cl2']).copy(); D['um']=D.ub+'_'+D.mes.astype(str); D['ym']=D.ano*100+D.mes
        xs=[]
        for m in range(1,13):
            for v in('ca','cl1','cl2'): D[f'{v}_{m}']=D[v]*(D.mes==m); xs.append(f'{v}_{m}')
        mm=fit(D,y,xs,fe='um+ym',cl='dep'); cur=[lin(mm,[f'ca_{i}'])[0] for i in range(1,13)]; cum=[lin(mm,[f'ca_{i}' for i in range(1,j+1)]) for j in range(1,13)]
        res[(lab,y)]=(cur,cum)
        print(lab,y,'mensual',np.round(cur,3)); print('   acumulado',' '.join(f"{b:.2f}({s:.2f})" for b,s in cum),flush=True)
pd.to_pickle(res,'perfil.pkl')
print('## B. Presupuesto (PIM) y ejecucion')
P=pd.read_csv('../../data/raw/t1/ppto.csv',dtype={'ub':str}); P=P[P.CATEGORIA_GASTO==6].rename(columns={'ANO':'ano'}); P['ano']=P.ano.astype(int)
A=A.merge(P[['ano','ub','MONTO_PIA','MONTO_PIM']],on=['ano','ub'],how='left'); A['pim']=A.MONTO_PIM.fillna(0)/A.pob; A['pia']=A.MONTO_PIA.fillna(0)/A.pob; A['noej']=A.pim-A.cap
A['ej']=np.where(A.pim>0,A.cap/A.pim*100,np.nan)
for k in(1,2): A[f'c_l{k}']=[B.get((u,y-k),np.nan) for u,y in zip(A.ub,A.ano)]
A['dy']=A.dep+A.ano.astype(str); F=A[A.ub.isin(good)&A.ano.between(2014,2025)].dropna(subset=['c_l1','c_l2']); F['c1000']=F.c/1000
for y in('pia','pim','cap','noej'):
    for fe in('ub+ano','ub+dy'):
        m=pf.feols(f'{y} ~ c+c_l1+c_l2 | {fe}',data=F,vcov={'CRV1':'dep'}); print(y,fe,{x:(round(m._beta_hat[i],3),round(np.sqrt(m._vcov[i,i]),3)) for i,x in enumerate(m._coefnames)},flush=True)
m=pf.feols('ej ~ c1000 | ub+ano',data=F,vcov={'CRV1':'dep'}); print('ejecucion pp por S/1000 pc de canon',m._beta_hat,np.sqrt(np.diag(m._vcov)))
print('mediana ejecucion',F.groupby('ano').ej.median().round(1).to_dict())
print('media canon pc entre receptores por anio',A[A.c>0].groupby('ano').c.describe()[['50%','mean','max']].round(0).to_string())
A.to_pickle('anual2.pkl')
