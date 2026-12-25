# AI-assisted: codigo generado con IA (analisis de datos), revisado por David Vegas
"""Comparacion directa: % de la inversion anual ejecutado en cada trimestre FISCAL. Peru ene-dic; Inglaterra abr-mar."""
import pandas as pd
W=pd.read_parquet('panel.parquet'); m=W[W.ano<=2025].groupby(['ano','mes']).cap.sum().unstack()
p=pd.DataFrame({i+1:m[[3*i+1,3*i+2,3*i+3]].sum(axis=1) for i in range(4)}); p=p.div(p.sum(axis=1),axis=0)*100; p.index=p.index.astype(str)
e=pd.read_csv('eng_cap_trim.csv'); g=e[e.cap_q.notna()].groupby(['id','fy']).q.count(); k=g[g==4].reset_index()[['id','fy']]; e=e.merge(k,on=['id','fy'])
x=e.groupby(['fy','q']).cap_q.sum().unstack(); x=x.div(x.sum(axis=1),axis=0)*100
o=pd.concat({'Peru':p,'Inglaterra':x}); o.index.names=['pais','anio_fiscal']; o.columns=['T1','T2','T3','T4']; o.round(2).to_csv('ritmo_trimestral.csv'); print(o.round(1).to_string())
print('council-anio',k.groupby('fy').size().to_dict()); print('solo 2022-2025, media T4: PE',round(p.loc['2022':'2025',4].mean(),1),'EN',round(x[4].mean(),1),'| PE 2012-2025 sin 2020',round(p.drop('2020')[4].mean(),1))
# distribucion entre gobiernos: % en T4 (con inversion anual > 0 y trimestres no negativos)
W['q']=(W.mes-1)//3+1; a=W[W.ano.between(2022,2025)].groupby(['ano','ub','q']).cap.sum().unstack(); a=a[(a>=0).all(axis=1)&(a.sum(axis=1)>0)]; b=e.pivot_table(index=['fy','id'],columns='q',values='cap_q'); b=b[(b>=0).all(axis=1)&(b.sum(axis=1)>0)]
for l,z in(('PE',a),('EN',b)): print(l,'n',len(z),'T4 p25/p50/p75',(z[4]/z.sum(axis=1)*100).quantile([.25,.5,.75]).round(1).tolist())
