#!/usr/bin/env python3
"""Puntaje de una oportunidad (0-100).  puntuar.py '{"tema":"…","bloque":"retos","curiosidad":18,…}'  → total, veredicto y SQL para D1.
puntuar.py --prueba   corre las pruebas.  Máximos: curiosidad 20, identificacion 15, visual 15, participacion 15, sorpresa 10, originalidad 10, compartible 10, viabilidad 5."""
import sys,json
MAX=dict(curiosidad=20,identificacion=15,visual=15,participacion=15,sorpresa=10,originalidad=10,compartible=10,viabilidad=5)
BLOQUES={'retos':35,'cuerpo':30,'objetos':20,'historias':15}
def puntua(o):
    for k,m in MAX.items():
        if k not in o:raise ValueError(f'falta {k}')
        if not 0<=o[k]<=m:raise ValueError(f'{k} debe ir de 0 a {m}')
    if o.get('bloque') not in BLOQUES:raise ValueError('bloque: '+', '.join(BLOQUES))
    t=sum(o[k] for k in MAX);return t,'preferido' if t>80 else 'reserva' if t>=70 else 'descartar'
q=lambda s:"'"+str(s).replace("'","''")+"'"
def sql(o):
    t,v=puntua(o);d=json.dumps({k:o[k] for k in MAX})
    return f"INSERT INTO oportunidades(tema,bloque,fuente,evidencia,puntuacion,desglose,estado,motivo) VALUES({q(o['tema'])},{q(o['bloque'])},{q(o.get('fuente',''))},{q(o.get('evidencia',''))},{t},{q(d)},{q('descartada' if v=='descartar' else 'nueva')},{q(v)});"
def pruebas():
    b=dict(tema="a'b",bloque='retos',**MAX);assert puntua(b)==(100,'preferido');b['curiosidad']=0;assert puntua(b)==(80,'reserva');b['visual']=0;assert puntua(b)[1]=='descartar'
    assert "'a''b'" in sql(b)
    for mal in (dict(b,curiosidad=21),dict(b,bloque='x'),{k:v for k,v in b.items() if k!='visual'}):
        try:puntua(mal);raise SystemExit('debía fallar')
        except ValueError:pass
    print('OK puntuar')
if __name__=='__main__':
    if sys.argv[1:]==['--prueba']:pruebas()
    else:
        x=json.loads(sys.argv[1] if len(sys.argv)>1 else sys.stdin.read())
        for o in (x if isinstance(x,list) else [x]):t,v=puntua(o);print(f'-- {t} {v}: {o["tema"]}');print(sql(o))
