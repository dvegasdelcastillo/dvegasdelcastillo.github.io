# AI-assisted: Claude (Anthropic), 2026-12-24. Inferencia con pocos clusters y pruebas de robustez del modelo con regalias (13)
import importlib; from ann import *
r13=importlib.import_module('13_royalties_control'); C,R,F=r13.C,r13.R,r13.F
src=open('07_breakpoints_bootstrap.py').read(); exec('def dmn'+src.split('def dmn')[1].split("T['p']=(T.ano>=2019)")[0])
o=r13.add(pd.read_pickle('ann.pkl')); T=o[o.ok&o.ano.between(2014,2025)].dropna(subset=['cl1','cl2','rml1','rml2','fol1','fol2']).copy(); X=C+R+F
for v in X: T[v+'P']=T[v]*T.post
P=[x+'P' for x in X]
print('## Bootstrap silvestre por departamento (WCR, B=999)')
for y in('cap18_an','cap_an'):
    b,s,p0=wcr(T,y,X,'c',B=999); _,_,p1=wcr(T,y,X,'c',B=999,h0=1.); print(f'{y} absorcion mismo anio {b:.3f} ({s:.3f}) p(H0=0)={p0:.3f} p(H0=1)={p1:.3f}',flush=True)
for y in('cap18_s1','cap18_dic','cap18_an','cap_s1','cap_dic','cap_an'):
    b,s,p=wcr(T,y,X+P,'cP',B=999); print(f'{y} cambio 2019 {b:+.3f} ({s:.3f}) p_WCR={p:.3f}',flush=True)
print('## Fecha de quiebre alternativa (EF muni y depto-anio)')
for y in('cap18_s1','cap18_dic','cap_s1'):
    q=[]
    for k in range(2016,2025):
        T['p']=(T.ano>=k)*1.
        for v in X: T[v+'Q']=T[v]*T.p
        b,s=lin(reg(T,y,X+[x+'Q' for x in X],'ub+dy'),['cQ']); q.append(f'{k}:{b:+.2f}(t={b/s:.1f})')
    print(y,' '.join(q),flush=True)
print('## Robustez del cambio 2019')
for lab,q in(('sin 2020',T.ano!=2020),('sin 2022',T.ano!=2022),('solo distritales',T.ub.str[4:]!='01'),('2016-2022',T.ano.between(2016,2022))):
    print(lab,' '.join(f"{y}={f(lin(reg(T[q],y,X+P),['cP']))}" for y in('cap18_s1','cap18_dic','cap18_an','cap_s1','cap_an')),flush=True)
v=[(lin(reg(T[T.dep!=d],'cap18_s1',X+P),['cP'])[0],lin(reg(T[T.dep!=d],'cap_an',X),['c'])[0],lin(reg(T[T.dep!=d],'cap18_an',X),['c'])[0],d) for d in sorted(T.dep.unique())]
for j,n in enumerate(('cambio ene-jun rubro 18','absorcion total','absorcion rubro 18')): a=[x[j] for x in v]; print('dejar un depto fuera',n,round(min(a),2),'a',round(max(a),2),'min sin',v[int(np.argmin(a))][3])
print('## Otras especificaciones de la absorcion con regalias')
for lab,D,fe,w in(('ponderado por poblacion',T,'ub+ano','pob'),('provincia-anio',T.assign(py=T.prov+T.ano.astype(str)),'ub+py',None),('incluye extremos',o[o.ano.between(2014,2025)].dropna(subset=['cl1','cl2','rml1','rml2','fol1','fol2']),'ub+ano',None)):
    print(lab,' '.join(f"{y}={f(lin(reg(D,y,X,fe,w=w),['c']))}" for y in('cap18_an','cap_an')),flush=True)
Z=o[o.ok&(o.ano<=2025)].sort_values(['ub','ano']); g=Z.groupby('ub')
for y in('cap18_an','cap_an'):
    D=Z[['ub','ano','dep']].copy(); D['Y']=g[y].diff()
    for k in X: D['d'+k]=g[k].diff()
    D=D.dropna(); m=pf.feols('Y ~ '+'+'.join('d'+k for k in X)+' | ano',data=D,vcov={'CRV1':'dep'}); print('primeras diferencias',y,f(lin(m,['dc'])))
