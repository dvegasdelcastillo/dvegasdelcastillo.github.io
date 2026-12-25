# AI-assisted: Claude (Anthropic), 2026-12-22. Codigo de analisis; datos: MEF, INEI, MHCLG (panel armado con los scripts previos del proyecto)
from base import *
W=load(); D=window(W)
P={'2012-18':D.ano<=2018,'2019-26':D.ano>=2019,'2023-26':D.ano>=2023}
def show(m,lab,G,extra=''):
    b,s=lin(m,POST); w=joint(m,PRE); print(f"{lab:46s} suma={b:.3f} ({s:.3f}) p_pre={fdist.sf(w/4,4,G-1):.3f} {extra}",flush=True)
print('## A. Descomposicion aditiva (sin winsorizar y excluyendo municipios extremos)')
# regla: excluir muni-anios con cap_pc maximo mensual > p99.5 en vez de recortar valores
mx=D.groupby('uy').cap_pc.max(); ok=set(mx[mx<=mx.quantile(.99)].index); D['keep']=D.uy.isin(ok)
for lab,q in P.items():
    for y in('cap18_pc','capno18_pc','cap_pc'):
        show(fit(D[q],y,cl='dep'),f'{lab} {y} sin recorte',25); show(fit(D[q&D.keep],y,cl='dep'),f'{lab} {y} excluye 1% muni-anio extremo',25)
print('## B. Ponderado por poblacion (total)')
for lab,q in P.items():
    for y in('cap18_pc','cap_pc'):
        m=pf.feols(f"{y} ~ {'+'.join(XS)} | uy+ym+um",data=D[q&D.keep],vcov={'CRV1':'dep'},weights='pob'); show(m,f'{lab} {y} pond. pob',25)
print('## C. Dosis del anio anterior y del siguiente como controles/placebo')
pay=D[D.rel==0][['ano','ub','dose']]
for s_,k in((1,'lag'),(-1,'lead')):
    z=pay.copy(); z['ano']+=s_; D=D.merge(z.rename(columns={'dose':k}),on=['ano','ub'],how='left')
for r in RS:
    D['L'+nm(r)]=D.lag*(D.rel==r); D['F'+nm(r)]=D.lead*(D.rel==r)
LX=['L'+x for x in XS]; FX=['F'+x for x in XS]
P={'2012-18':D.ano<=2018,'2019-26':D.ano>=2019,'2023-26':D.ano>=2023}
for lab,q in P.items():
    for y in('cap18_pc','cap_pc'):
        F=D[q&D.keep&D.lag.notna()]; m=fit(F,y,cl='dep'); show(m,f'{lab} {y} muestra con rezago, base',25)
        m=fit(F,y,XS+LX,cl='dep'); bl=lin(m,['L'+x for x in POST]); show(m,f'{lab} {y} + dosis t-1',25,f"coef rezago post={bl[0]:.3f} ({bl[1]:.3f})")
        F=D[q&D.keep&D.lag.notna()&D.lead.notna()]; m=fit(F,y,XS+LX+FX,cl='dep'); bf=lin(m,['F'+x for x in POST]); bl=lin(m,['L'+x for x in POST]); show(m,f'{lab} {y} + dosis t-1 y t+1',25,f"rezago={bl[0]:.3f} ({bl[1]:.3f}) FUTURA(placebo)={bf[0]:.3f} ({bf[1]:.3f})")
