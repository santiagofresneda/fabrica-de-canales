#!/usr/bin/env python3
"""identidad.py [perfil…] → guarda la huella de cada voz del canal (promedio de varias frases) para vigilar que no cambie entre videos."""
import sys,json,numpy as np,narrador as N,oido
T=['Resulta que casi nadie se fija en esto, pero está en todas las casas.','¿Y sabes qué es lo más raro de todo? Que siempre estuvo ahí.','La respuesta es mucho más sencilla de lo que parece, y te vas a reír.','A ver, ponte cómodo, porque esta historia empieza con un error enorme.']
for n in sys.argv[1:] or [k for k,p in N.PF['perfiles'].items() if p['motor']=='supertonic']:
    _,p=N.perfil(n);M=N._motor(p);v=[oido.huella(M.di([(t,p['mezcla'],1.2,p['vel'])],20,90+i),M.sr) for i,t in enumerate(T)];m=np.mean(v,0);m/=np.linalg.norm(m);json.dump([round(float(q),5) for q in m],open(f'{N.AQ}/identidad_{n}.json','w'));print(n,'parecido entre frases',[round(float(q@m),2) for q in v])
