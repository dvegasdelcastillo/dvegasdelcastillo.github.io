# AI-assisted: Claude (Anthropic), 2026-12-22. PARA CORRER EN COLAB: el MEF no es accesible desde el entorno donde se escribio.
# Objetivo: medir los recursos del rubro 18 distintos del canon minero (regalias, canon gasifero, etc.) por municipalidad y mes,
# para corregir el coeficiente de absorcion (hoy atribuye al canon gasto que puede venir de regalias que suben a la vez).
# Entrada: https://fs.datosabiertos.mef.gob.pe/datastorefiles/{anio}-Transferencias.csv (72-115 MB por anio)
import sys, pandas as pd
BASE='https://fs.datosabiertos.mef.gob.pe/datastorefiles/{}-Transferencias.csv'
USE=['ANO_PRC','MES_PRC','TIPO_ENTIDAD','GRUPO_TRANSFERENCIA_NOMBRE','DEPARTAMENTO_EJECUTORA','PROVINCIA_EJECUTORA','DISTRITO_EJECUTORA','RUBRO','RECURSO_NOMBRE','MONTO_ACREDITADO']
def anio(src):
    o=[]
    for d in pd.read_csv(src,dtype=str,usecols=USE,encoding='utf-8-sig',encoding_errors='replace',on_bad_lines='warn',chunksize=400_000):
        d=d[(d.TIPO_ENTIDAD=='M')&(d.RUBRO.str.zfill(2)=='18')&(d.GRUPO_TRANSFERENCIA_NOMBRE=='RECURSOS AUTORIZADOS')].copy()
        d['ub']=d.DEPARTAMENTO_EJECUTORA.str.zfill(2)+d.PROVINCIA_EJECUTORA.str.zfill(2)+d.DISTRITO_EJECUTORA.str.zfill(2)
        d['m']=pd.to_numeric(d.MONTO_ACREDITADO,errors='coerce'); n=d.RECURSO_NOMBRE.str.upper()
        d['tipo']='otros_rubro18'; d.loc[n.str.contains('REGAL')&n.str.contains('MINERA'),'tipo']='regalia_minera'; d.loc[n=='CANON MINERO','tipo']='canon_minero'
        o.append(d.groupby(['ANO_PRC','MES_PRC','ub','tipo']).m.sum().reset_index())
    return pd.concat(o).groupby(['ANO_PRC','MES_PRC','ub','tipo'],as_index=False).m.sum()
if __name__=='__main__':
    ys=[int(x) for x in sys.argv[1:]] or range(2012,2027); R=[]
    for y in ys: g=anio(BASE.format(y)); R.append(g); print(y,g.groupby('tipo').m.sum().div(1e6).round(1).to_dict(),flush=True)
    x=pd.concat(R).pivot_table(index=['ANO_PRC','MES_PRC','ub'],columns='tipo',values='m',fill_value=0).reset_index(); x.columns=['ano','mes','ub']+list(x.columns[3:]); x.to_csv('rubro18_muni_mes.csv.gz',index=False)
    # CONTROL: canon_minero de 2025 debe dar 5.244 y el de 2026 7.193 (S/ millones), igual que panel.csv.gz
    # Despues: agregar regalia_minera_pc y otros_rubro18_pc anuales como controles en 05_absorption_robustness_reform.py
