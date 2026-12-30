#!/usr/bin/env python3
"""Motor de aprendizaje semanal.  aprender.py datos.json   (o --prueba)
datos.json = {"videos":[{"clave","grupo","bloque","duracion_s","puntuacion_previa","nota_gancho","vistas_72h","vistas_7d","visto_pct","subs","likes",...}],
              "hipotesis":[{"id":1,"campo":"grupo","a":"retos","b":"historias","metrica":"vistas_72h","minimo":8}]}
Usa medianas y tamaños de muestra. Nunca concluye con menos del mínimo por grupo. Un dato que falta (null) no se convierte en cero."""
import sys,json,statistics as st,random
def med(x):return st.median(x) if x else None
def compara(V,h):
    f=lambda g:[v[h['metrica']] for v in V if v.get(h['campo'])==g and v.get(h['metrica']) is not None]
    a,b=f(h['a']),f(h['b']);n=h.get('minimo',8);r=dict(id=h.get('id'),a=h['a'],b=h['b'],metrica=h['metrica'],n_a=len(a),n_b=len(b),mediana_a=med(a),mediana_b=med(b))
    if min(len(a),len(b))<n:return dict(r,estado='en prueba',decision=f'faltan {max(0,n-len(a))} de {h["a"]} y {max(0,n-len(b))} de {h["b"]}')
    # prueba de permutación sobre la diferencia de medianas: robusta con pocas vistas y con un video viral
    d=abs(med(a)-med(b));z=a+b;rg=random.Random(7);N=4000;c=0
    for _ in range(N):
        rg.shuffle(z);c+=abs(med(z[:len(a)])-med(z[len(a):]))>=d
    p=(c+1)/(N+1);g=h['a'] if med(a)>med(b) else h['b'];r['p']=round(p,3)
    if p<.05:return dict(r,estado='respaldada',confianza='alta',decision=f'subir la proporción de {g}')
    if p<.2:return dict(r,estado='correlacion',confianza='baja',decision=f'inclinación hacia {g}: seguir midiendo, sin cambiar la mezcla más de 10 puntos')
    return dict(r,estado='descartada',confianza='media',decision='sin diferencia clara: decidir por facilidad de producción')
def rangos(x):
    o=sorted(range(len(x)),key=lambda i:x[i]);r=[0]*len(x);i=0
    while i<len(o):
        j=i
        while j+1<len(o) and x[o[j+1]]==x[o[i]]:j+=1
        for k in range(i,j+1):r[o[k]]=(i+j)/2
        i=j+1
    return r
def predice(V,campo,met='vistas_72h',n=10):
    P=[(v[campo],v[met]) for v in V if v.get(campo) is not None and v.get(met) is not None]
    if len(P)<n:return dict(campo=campo,n=len(P),estado=f'faltan {n-len(P)} videos')
    a,b=map(rangos,zip(*P));ma,mb=st.mean(a),st.mean(b);s=sum((x-ma)*(y-mb) for x,y in zip(a,b));q=(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5
    r=s/q if q else 0;return dict(campo=campo,n=len(P),spearman=round(r,2),estado='sirve para elegir' if r>=.35 else 'no predice: bajar su peso' if r<.1 else 'señal débil')
def informe(D):
    V=D['videos'];g={}
    for v in V:g.setdefault(v.get('bloque') or v.get('grupo'),[]).append(v)
    T={k:dict(n=len(x),**{m:med([y[m] for y in x if y.get(m) is not None]) for m in('vistas_72h','vistas_7d','visto_pct','subs')}) for k,x in g.items()}
    W=[v for v in V if v.get('vistas_72h') is not None];W.sort(key=lambda v:-v['vistas_72h'])
    return dict(videos=len(V),mediana_7d=med([v['vistas_7d'] for v in V if v.get('vistas_7d') is not None]),bloques=T,mejor=W[0]['clave'] if W else None,peor=W[-1]['clave'] if W else None,hipotesis=[compara(V,h) for h in D.get('hipotesis',[])],puntajes=[predice(V,c) for c in('puntuacion_previa','nota_gancho')])
def pruebas():
    h=dict(id=1,campo='grupo',a='retos',b='historias',metrica='vistas_72h',minimo=8);mk=lambda g,xs:[dict(clave=f'{g}{i}',grupo=g,vistas_72h=x,puntuacion_previa=x) for i,x in enumerate(xs)]
    assert compara(mk('retos',[9]*3)+mk('historias',[1]*9),h)['estado']=='en prueba'
    assert compara(mk('retos',range(900,908))+mk('historias',range(100,108)),h)['estado']=='respaldada'
    assert compara(mk('retos',[1,2,3,4,5,6,7,8])+mk('historias',[1,2,3,4,5,6,7,9]),h)['estado']=='descartada'
    # un solo viral no basta para declarar ganador
    assert compara(mk('retos',[10,11,12,13,14,15,16,90000])+mk('historias',[10,11,12,13,14,15,16,17]),h)['estado']!='respaldada'
    assert compara(mk('retos',[None]*20)+mk('historias',[1]*9),h)['n_a']==0
    V=mk('retos',range(12));assert predice(V,'puntuacion_previa')['spearman']==1 and 'faltan' in predice(V[:4],'puntuacion_previa')['estado']
    informe(dict(videos=V,hipotesis=[h]));print('OK aprender')
if __name__=='__main__':
    if sys.argv[1:]==['--prueba']:pruebas()
    else:print(json.dumps(informe(json.load(open(sys.argv[1]))),ensure_ascii=False,indent=1))
