# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from ann import *
o=pd.read_pickle('ann.pkl'); T=o[o.ok&o.ano.between(2013,2025)].dropna(subset=['cl1']).copy(); T['cl2']=T.cl2.fillna(0)
ys=range(2013,2026); xs=[]
for v in ys: T[f'c{v}']=T.c*(T.ano==v); T[f'l{v}']=T.cl1*(T.ano==v); xs+= [f'c{v}',f'l{v}']
print('## Pendiente del canon del anio, anio por anio (EF muni+anio, rezago con pendiente anual)')
R=[]
for y in('cap18_s1','cap18_dic','cap18_an','cap_s1','cap_dic','cap_an'):
    m=reg(T,y,xs); print(y,' '.join(f"{v}:{lin(m,[f'c{v}'])[0]:.2f}({lin(m,[f'c{v}'])[1]:.2f})" for v in ys),flush=True)
    for v in ys: b,s=lin(m,[f'c{v}']); R.append((y,v,b,s))
R=pd.DataFrame(R,columns=['y','ano','b','se']); R.to_csv('pend_anual.csv',index=False)
w=R.pivot(index='ano',columns='y',values='b'); w['frac_s1_18']=w.cap18_s1/w.cap18_an*100; w['frac_dic_18']=w.cap18_dic/w.cap18_an*100; print(w[['frac_s1_18','frac_dic_18']].round(0).T.to_string())
print('## Fecha de quiebre: cambio en respuesta de ene-jun y dic al suponer reforma en cada anio')
T=T[T.ano>=2014].dropna(subset=['cl2'])
for y in('cap18_s1','cap18_dic','cap_s1','cap_dic'):
    r=[]
    for k in range(2015,2026):
        T['p']=(T.ano>=k)*1.
        for v in('c','cl1','cl2'): T[v+'P']=T[v]*T.p
        m=reg(T,y,['c','cl1','cl2','cP','cl1P','cl2P'],'ub+dy'); b,s=lin(m,['cP']); r.append(f"{k}:{b:.2f}(t={b/s:.1f})")
    print(y,' '.join(r),flush=True)
# bootstrap silvestre por departamento (WCR, Rademacher) para coeficientes clave
def dmn(F,cols,fes,it=200):
    X=F[cols].astype(float).values.copy(); ix=[pd.factorize(F[k])[0] for k in fes]
    for _ in range(it):
        X0=X.copy()
        for g in ix:
            n=np.bincount(g); X-= (np.stack([np.bincount(g,X[:,j]) for j in range(X.shape[1])],1)/n[:,None])[g]
        if np.abs(X-X0).max()<1e-8: break
    return X
def wcr(F,y,x,test,fes=('ub','ano'),B=4999,seed=1,h0=0.):
    Z=dmn(F,[y]+x,fes); Y=Z[:,0]; X=Z[:,1:]; j=x.index(test); g=pd.factorize(F.dep)[0]; G=g.max()+1; XX=np.linalg.inv(X.T@X)
    def tt(Yb,b0):
        b=XX@(X.T@Yb); u=Yb-X@b; S=np.stack([np.bincount(g,X[:,k]*u,G) for k in range(X.shape[1])],1); V=XX@(S.T@S)@XX*G/(G-1); return (b[j]-b0)/np.sqrt(V[j,j]),b[j],np.sqrt(V[j,j])
    t0,b0,s0=tt(Y,h0); o_=[k for k in range(X.shape[1]) if k!=j]; Yr=Y-h0*X[:,j]; Xo=X[:,o_]; br=np.linalg.lstsq(Xo,Yr,rcond=None)[0]; fit_=Xo@br+h0*X[:,j]; ur=Y-fit_
    rng=np.random.default_rng(seed); ts=[abs(tt(fit_+ur*rng.choice([-1,1],G)[g],h0)[0]) for _ in range(B)]
    return b0,s0,np.mean(np.array(ts)>=abs(t0))
T['p']=(T.ano>=2019)*1.
for v in('c','cl1','cl2'): T[v+'P']=T[v]*T.p
print('## Bootstrap silvestre por departamento, B=999')
for y in('cap18_s1','cap18_dic','cap_s1','cap_dic','cap_an'):
    b,s,p=wcr(T,y,['c','cl1','cl2','cP','cl1P','cl2P'],'cP',B=999); print(y,'cambio 2019',round(b,3),round(s,3),'p_WCR',p,flush=True)
for y in('cap_an','cap18_an'):
    b,s,p=wcr(T,y,['c','cl1','cl2'],'c',B=999); b1,_,p1=wcr(T,y,['c','cl1','cl2'],'c',B=999,h0=1.); print(y,'mismo anio',round(b,3),round(s,3),'p(H0=0)',p,'p(H0=1)',p1,flush=True)
