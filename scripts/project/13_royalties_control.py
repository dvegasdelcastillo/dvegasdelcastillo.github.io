# AI-assisted: Claude (Anthropic), 2026-12-24. Absorcion del canon controlando por regalias mineras y otros recursos del rubro 18
from ann import *
MIN=['REGALÍA MINERA','REGALIA CONTRACTUAL']                                   # regalias mineras (ley y contratos)
FOR=['CANON GASÍFERO - REGALÍAS','CANON GASÍFERO - RENTA','CANON Y SOBRECANON PETROLERO','FOCAM - FONDO DE DESARROLLO DE CAMISEA','CANON HIDROENERGÉTICO','RENTA DE ADUANAS']  # otras transferencias por formula
def add(o):
    d=pd.read_csv('../../data/raw/t1/rubro18_muni_mes.csv.gz',dtype={'ub':str}); d['k']=np.where(d.recurso=='CANON MINERO','cm',np.where(d.recurso.isin(MIN),'rm',np.where(d.recurso.isin(FOR),'fo','ot')))
    a=d.pivot_table(index=['ub','ano'],columns='k',values='monto',aggfunc='sum',fill_value=0); o=o.merge(a.reset_index(),on=['ub','ano'],how='left')
    for k in('cm','rm','fo','ot'): o[k]=o[k].fillna(0)/o.pob
    B=o.set_index(['ub','ano'])
    for k in('rm','fo','ot'):
        for l in(1,2): o[f'{k}l{l}']=B[k].reindex(pd.MultiIndex.from_arrays([o.ub,o.ano-l])).values
        o[f'{k}f1']=B[k].reindex(pd.MultiIndex.from_arrays([o.ub,o.ano+1])).values
    return o
C=['c','cl1','cl2']; R=['rm','rml1','rml2']; F=['fo','fol1','fol2']; O=['ot','otl1','otl2']
if __name__=='__main__':
    o=add(pd.read_pickle('ann.pkl')); print('control: canon del archivo vs panel, dif max pc',round((o.cm-o.c).abs().max(),2))
    T=o[o.ok&o.ano.between(2014,2025)].dropna(subset=['cl1','cl2','rml1','rml2','fol1','fol2']).copy(); print('N',len(T),'muni',T.ub.nunique())
    w=T.copy()
    for k in('c','rm','fo','ot'): w[k]=w[k]-w.groupby('ub')[k].transform('mean')-w.groupby('ano')[k].transform('mean')+w[k].mean()
    print('correlacion dentro de municipio y anio\n',w[['c','rm','fo','ot']].corr().round(2).to_string())
    for lab,xs in(('regalia minera ~ canon',['c']),):
        m=reg(T,'rm',xs); print(lab,f(lin(m,['c'])))
    print('## 1. Absorcion en el mismo anio')
    for y in('cap18_an','cap_an'):
        for lab,xs in(('sin control',C),('+ regalias mineras',C+R),('+ otras por formula',C+R+F),('+ todo el rubro 18',C+R+F+O)):
            for fe in('ub+ano','ub+dy'):
                m=reg(T,y,xs,fe); print(f"{y:9s} {lab:22s} {fe:7s} canon={f(lin(m,['c']))}"+(f" regalia={f(lin(m,['rm']))}" if 'rm' in xs else '')+(f" otras={f(lin(m,['fo']))}" if 'fo' in xs else ''),flush=True)
    print('## 2. Por tramo del anio y periodo')
    for y in('cap18','cap'):
        for lab,q in(('2014-18',T.ano<=2018),('2019-25',T.ano>=2019)):
            for l2,xs in(('sin control',C),('+ regalias',C+R),('+ regalias y formula',C+R+F)):
                print(f'{y:6s} {lab} {l2:22s}',' '.join(f"{t}={f(lin(reg(T[q],f'{y}_{t}',xs),['c']))}" for t in('s1','jn','dic','an')),flush=True)
    print('## 3. Cambio en 2019 (modelo conjunto)')
    for v in C+R+F: T[v+'P']=T[v]*T.post
    for y in('cap18','cap'):
        for l2,xs in(('sin control',C),('+ regalias',C+R),('+ regalias y formula',C+R+F)):
            for fe in('ub+ano','ub+dy'):
                print(f'{y:6s} {l2:22s} {fe}',' '.join(f"{t}={f(lin(reg(T,f'{y}_{t}',xs+[x+'P' for x in xs],fe),['cP']))}" for t in('s1','jn','dic','an')),flush=True)
    print('## 4. Ingreso minero total (canon + regalias mineras) como tratamiento')
    for a,b,c_ in(('m','c','rm'),('ml1','cl1','rml1'),('ml2','cl2','rml2')): T[a]=T[b]+T[c_]; T[a+'P']=T[a]*T.post
    M=['m','ml1','ml2']
    for y in('cap18','cap'):
        for lab,q in(('2014-25',T.ano>0),('2014-18',T.ano<=2018),('2019-25',T.ano>=2019)):
            print(f'{y:6s} {lab}',' '.join(f"{t}={f(lin(reg(T[q],f'{y}_{t}',M+F),['m']))}" for t in('s1','jn','dic','an')),flush=True)
        print(f'{y:6s} cambio 2019',' '.join(f"{t}={f(lin(reg(T,f'{y}_{t}',M+[x+'P' for x in M]+F+[x+'P' for x in F]),['mP']))}" for t in('s1','jn','dic','an')),flush=True)
    print('## 5. Placebo: canon del anio siguiente')
    Z=T.dropna(subset=['cf1','rmf1'])
    for y in('cap18_an','cap_an'):
        m=reg(Z,y,C+R+F+['cf1','rmf1']); print(y,'propio',f(lin(m,['c'])),'futuro canon',f(lin(m,['cf1'])),'futuro regalia',f(lin(m,['rmf1'])),flush=True)
