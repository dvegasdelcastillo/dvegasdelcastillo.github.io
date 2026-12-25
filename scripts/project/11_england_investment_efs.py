# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
P=pd.read_pickle('eng.pkl'); ev=pd.read_pickle('ev.pkl')
U=P[(P.LA_class!='Shire District')&~P.LA_name.str.contains('City of London|Scilly')&P.cap.notna()&(P.cap>0)].copy(); U['g']=U.id.map(ev).fillna(9999)
for n in ('Croydon','Slough','Thurrock','Birmingham','Nottingham City'):
    print(n,U[U.LA_name.str.contains(n)].set_index('fin').cap.div(1000).round(0).astype(int).to_dict())
b0=U[U.fin.between(2013,2020)].groupby('id').net.mean(); U['base']=U.id.map(b0); U=U[U.base.notna()]
U['lcap']=np.log(U.cap); U['capn']=U.cap/U.base*100; U['lnet']=np.log(U.net)
n=U.groupby('id').fin.nunique(); U=U[U.id.isin(n[n==14].index)]
cat=U.drop_duplicates('id').g; print('councils',U.id.nunique(),'tratados con post',((cat<=2026)).sum(),'nunca',(cat>=9999).sum(),'por cohorte',cat[cat<=2027].value_counts().sort_index().to_dict())
K=list(range(-6,5))
def impute(D,y):
    D=D.reset_index(drop=True); un=D.fin<D.g; i=pd.factorize(D.id)[0]; t=pd.factorize(D.fin)[0]; Y=D[y].values; a=np.zeros(i.max()+1); l=np.zeros(t.max()+1); ui,ut,uy=i[un],t[un],Y[un]
    ni=np.bincount(ui,minlength=len(a)); nt=np.bincount(ut,minlength=len(l))
    for _ in range(300):
        a=np.bincount(ui,uy-l[ut],len(a))/np.maximum(ni,1); l1=np.bincount(ut,uy-a[ui],len(l))/np.maximum(nt,1)
        if np.abs(l1-l).max()<1e-9: l=l1; break
        l=l1
    D['tau']=Y-a[i]-l[t]; D['h']=D.fin-D.g; ok=ni[i]>0; T=D[ok&(D.g<9000)]
    return {**{h:T[T.h==h].tau.mean() for h in K},'post0_2':T[T.h.between(0,2)].tau.mean(),'pre':T[T.h.between(-3,-1)].tau.mean(),'pre6_4':T[T.h.between(-6,-4)].tau.mean()}
def boot(D,y,B=400,seed=1):
    pt=impute(D,y); ids=D.id.unique(); G={k:v for k,v in D.groupby('id')}; rng=np.random.default_rng(seed); R=[]
    tr=[i for i in ids if G[i].g.iloc[0]<9000]; nt=[i for i in ids if G[i].g.iloc[0]>=9000]
    for _ in range(B):
        s=list(rng.choice(tr,len(tr)))+list(rng.choice(nt,len(nt))); Z=pd.concat([G[i].assign(id=f'{i}_{j}') for j,i in enumerate(s)]); R.append(impute(Z,y))
    R=pd.DataFrame(R); return pt,R.std()
out=[]
for y,lab in(('lcap','log inversion'),('capn','inversion, % del gasto neto 2012-19'),('lnet','log gasto neto'),('resr','reservas/gasto neto')):
    pt,se=boot(U,y); print(lab,'| pre(-6..-4)',f"{pt['pre6_4']:.3f}({se['pre6_4']:.3f})",'pre(-3..-1)',f"{pt['pre']:.3f}({se['pre']:.3f})",'post(0..2)',f"{pt['post0_2']:.3f}({se['post0_2']:.3f})",'EMD 80%',round(2.8*se['post0_2'],3),'|',' '.join(f"{h}:{pt[h]:.2f}({se[h]:.2f})" for h in K),flush=True)
    out+= [(y,h,pt[h],se[h]) for h in K]
pd.DataFrame(out,columns=['y','h','b','se']).to_csv('eng_did.csv',index=False); print(U[U.g<9000].assign(h=lambda d:d.fin-d.g).groupby('h').id.nunique().loc[-6:5].to_dict())
