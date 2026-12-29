# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from base import *
W=load()
print('## A. Perfil del anio calendario completo, incl. diciembre (referencia: junio; anios con pago en julio)')
for lab,ys in(('2012-18 (sin 2014)',[2012,2013,2015,2016,2017,2018]),('2019-25 (sin 2020 y 2025)',[2019,2021,2022,2023,2024])):
    D=W[W.ano.isin(ys)].copy(); pay=D[D.mes==7][['ano','ub','canon_pc']].rename(columns={'canon_pc':'dose'}); D=D.merge(pay,on=['ano','ub'])
    D['uy']=D.ub+D.ano.astype(str); D['um']=D.ub+'_'+D.mes.astype(str); D['ym']=D.ano*100+D.mes
    D=D[D.dose<=D.dose.quantile(.99)]; mx=D.groupby('uy').cap_pc.max(); D=D[D.uy.isin(mx[mx<=mx.quantile(.99)].index)].reset_index(drop=True)
    xs=[]
    for m in range(1,13):
        if m!=6: D[f'k{m}']=D.dose*(D.mes==m); xs.append(f'k{m}')
    for y in('cap18_pc','cap_pc'):
        m=fit(D,y,xs,cl='dep'); b,s=lin(m,[f'k{i}' for i in range(7,12)]); b2,s2=lin(m,[f'k{i}' for i in range(7,13)])
        print(lab,y,'jul-nov',round(b,3),round(s,3),'jul-dic',round(b2,3),round(s2,3),'| '+' '.join(f"{i}:{lin(m,[f'k{i}'])[0]:.3f}({lin(m,[f'k{i}'])[1]:.3f})" for i in range(1,13) if i!=6),flush=True)
print('## B. Absorcion anual: rezagos distribuidos')
A=W.groupby(['ub','ano']).agg(cap=('cap_pc','sum'),cap18=('cap18_pc','sum'),capno=('capno18_pc','sum'),tot=('tot_pc','sum'),c=('canon_pc','sum'),pob=('pob','first'),dep=('dep','first'),prov=('prov','first')).reset_index()
A['cor']=A.tot-A.cap
A.to_pickle('anual.pkl')
A=A.sort_values(['ub','ano'])

B=A.set_index(['ub','ano']).c
for k in(1,2,3,-1): A['c_'+('l' if k>0 else 'f')+str(abs(k))]=[B.get((u,y-k),np.nan) for u,y in zip(A.ub,A.ano)]
A['dy']=A.dep+A.ano.astype(str); mxc=A[A.ano<=2025].groupby('ub')[['cap','c']].max(); good=mxc[(mxc.cap<=mxc.cap.quantile(.99))&(mxc.c<=mxc.c.quantile(.99))].index
def go(F,y,xs,fe,lab,w=None,cl='dep'):
    m=pf.feols(f"{y} ~ {'+'.join(xs)} | {fe}",data=F,vcov={'CRV1':cl},weights=w); L=[x for x in xs if not x.startswith('c_f')]; b,s=lin(m,L)
    print(f"{lab:52s} N={len(F)} "+' '.join(f"{x}={lin(m,[x])[0]:.3f}({lin(m,[x])[1]:.3f})" for x in xs)+f" | acumulado={b:.3f} ({s:.3f})",flush=True)
F=A[A.ub.isin(good)&(A.ano<=2025)]
for y in('cap18','capno','cap','cor'):
    go(F.dropna(subset=['c_l1','c_l2']),y,['c','c_l1','c_l2'],'ub+ano',f'{y} EF muni+anio 2014-25')
    go(F.dropna(subset=['c_l1','c_l2']),y,['c','c_l1','c_l2'],'ub+dy',f'{y} EF muni+depto-anio 2014-25')
for a,b_ in((2014,2018),(2019,2025)):
    go(F[F.ano.between(a,b_)].dropna(subset=['c_l1','c_l2']),'cap',['c','c_l1','c_l2'],'ub+ano',f'cap {a}-{b_} muni+anio')
A2=A[A.ub.isin(good)&A.ano.between(2014,2025)].dropna(subset=['c_l1','c_l2','c_f1'])
go(A2,'cap',['c_f1','c','c_l1','c_l2'],'ub+ano','cap con adelanto t+1 (placebo)'); go(A2,'cap18',['c_f1','c','c_l1','c_l2'],'ub+ano','cap18 con adelanto t+1 (placebo)')
go(A2,'cap',['c_f1','c','c_l1','c_l2'],'ub+dy','cap con adelanto t+1, depto-anio')
go(F.dropna(subset=['c_l1','c_l2']),'cap',['c','c_l1','c_l2'],'ub+ano','cap ponderado por poblacion','pob')
go(A[(A.ano.between(2014,2025))].dropna(subset=['c_l1','c_l2']),'cap',['c','c_l1','c_l2'],'ub+ano','cap sin excluir extremos')
