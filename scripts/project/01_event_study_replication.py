# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from base import *
W=load(); D=window(W)
# 1. origen de la discrepancia: recorte global vs por submuestra
D['yg']=wz(D.cap18_pc)
for lab,q in(('2012-18',D.ano<=2018),('2019-26',D.ano>=2019),('2023-26',D.ano>=2023)):
    F=D[q].copy(); F['ys']=wz(F.cap18_pc)
    print(lab,'global',np.round(lin(fit(F,'yg'),POST),3),'submuestra',np.round(lin(fit(F,'ys'),POST),3),'sin recorte',np.round(lin(fit(F,'cap18_pc'),POST),3),flush=True)
# 2. inferencia: cluster municipio, provincia, departamento
for y in('cap18_pc','capno18_pc','cap_pc'):
    D['y']=wz(D[y])
    for lab,q in(('2012-18',D.ano<=2018),('2019-26',D.ano>=2019),('2023-26',D.ano>=2023),('2012-26',D.ano>0)):
        F=D[q]; o=[]
        for cl in('ub','prov','dep'):
            m=fit(F,'y',cl=cl); b,s=lin(m,POST); w=joint(m,PRE); G=F[cl].nunique(); o.append(f"{cl}(G={G}) EE={s:.3f} p_pre={fdist.sf(w/4,4,G-1):.3f}")
        print(f"{y:10s} {lab} suma={b:.3f} | "+' | '.join(o),flush=True)
