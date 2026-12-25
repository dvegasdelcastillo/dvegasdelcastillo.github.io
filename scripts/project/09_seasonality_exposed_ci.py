# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from ann import *
from scipy.stats import t as T_
o=pd.read_pickle('ann.pkl'); o=o[o.ano<=2025].copy(); K=lambda d,v,ms:sum((d[f'{v}_m{m}']*d['pob']).sum() for m in ms)
p=o[o.ano<=2018].groupby('ub').apply(lambda g:(g.c*g.pob).sum()/max((g.cap_an*g.pob).sum(),1)); o['E']=o.ub.map(p); o=o[o.E.notna()]
r=[]
for lab,q in(('expuestas >30%',o.E>.30),('expuestas >50%',o.E>.50),('casi sin canon <1%',o.E<.01)):
    for v in('cap18','cap'):
        for y,d in o[q].groupby('ano'):
            tot=K(d,v,range(1,13)); r.append((lab,v,y,K(d,v,range(1,7))/tot*100,K(d,v,(10,11,12))/tot*100,K(d,v,[12])/tot*100))
R=pd.DataFrame(r,columns=['g','v','ano','s1','t4','dic']); 
def ci(a,b):
    d=b.mean()-a.mean(); s=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); df=s**4/((a.var(ddof=1)/len(a))**2/(len(a)-1)+(b.var(ddof=1)/len(b))**2/(len(b)-1)); h=T_.ppf(.975,df)*s; return f"{a.mean():.1f} -> {b.mean():.1f}  cambio {d:+.1f} [{d-h:+.1f}, {d+h:+.1f}]"
for (g,v),d in R.groupby(['g','v']):
    print(g,v,d.pivot_table(index='ano',values='t4').T.round(0).values.tolist())
    for k in('s1','t4','dic'): print('   ',k,ci(d[d.ano<=2018][k],d[(d.ano>=2019)&(d.ano!=2020)][k]))
A=pd.read_csv('estacionalidad_agregada.csv')
for v in('cap18','capno18','cap'):
    for k in('s1','t4','dic'): d=A[A.v==v]; print('AGREGADO',v,k,ci(d[d.ano<=2018][k],d[(d.ano>=2019)&(d.ano!=2020)][k]))
# diferencia expuestas - no expuestas por anio
w=R[R.v=='cap'].pivot(index='ano',columns='g',values='t4'); z=w['expuestas >30%']-w['casi sin canon <1%']; print('dif T4 expuestas - sin canon',z.round(1).to_dict()); print(ci(z[z.index<=2018],z[(z.index>=2019)&(z.index!=2020)]))
# diciembre: cuanto de la estacionalidad es comun: descomposicion de varianza de T4
