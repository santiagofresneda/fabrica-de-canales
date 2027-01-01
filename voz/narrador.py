#!/usr/bin/env python3
"""Narrador del canal.  narra(frases, perfil) → audio + tiempos + informe de calidad.
frases: [{'texto','emo','antes','vel'?,'grupo'?}] (direccion.dirige las crea). Junta frases en bloques narrativos, genera varias tomas de cada bloque, se queda con la mejor,
pone las pausas donde hay silencio real y revisa el resultado. Si un bloque falla, lo repite solo a él; si sigue fallando, lo parte; si el motor falla, usa el perfil de respaldo."""
import json,os,re,sys,time,difflib,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
import motor,oido,maestro
from normaliza import normaliza
from direccion import EMO,dirige
PF=json.load(open(AQ+'/perfiles.json',encoding='utf-8'));MOT={}
def perfil(n=None):n=n or os.environ.get('VOZ_PERFIL') or PF['activo'];return n,PF['perfiles'][n]
def _motor(p):
    k=(p['motor'],p.get('idioma'));MOT[k]=MOT.get(k) or (motor.Supertonic() if p['motor']=='supertonic' else motor.Kokoro(p.get('idioma','es-419')));return MOT[k]
def _estilo(p,e):
    q=EMO[e];m=dict(p['mezcla'])
    if p['motor']=='supertonic':
        for v,d in zip(('M1','M5','M4'),q['m']):m[v]=max(0,m.get(v,0)+d*.8)
        return m,1+(q['k']-1)*p.get('actuacion',.3),1+(q['v']-1)*.6
    return m,1,q['v']
def _pers(f):
    q=f.get('personaje');return json.dumps(q,sort_keys=True) if q else ''
def mezcla(spec):
    """'em_alex*0.65+am_onyx*0.35' → {'em_alex':.65,…}"""
    return {a.partition('*')[0].strip():float(a.partition('*')[2] or 1) for a in spec.split('+')}
def bloques(F,mx=210):
    """une frases seguidas hasta ~14 s; corta donde hay pausa larga o antes de una revelación"""
    r=[]
    for i,f in enumerate(F):
        c=r and sum(len(F[j]['dicho'])+1 for j in r[-1])+len(f['dicho'])<=mx and (f.get('antes') or 0)<.45 and _pers(f)==_pers(F[r[-1][-1]]) and not (f['emo']=='revelacion' and len(r[-1])>1)
        if c:r[-1].append(i)
        else:r.append([i])
    if len(r)>1 and len(r[-1])==1 and len(F[r[-1][0]]['dicho'])<14 and (F[r[-1][0]].get('antes') or 0)<.45 and _pers(F[r[-1][0]])==_pers(F[r[-2][-1]]):r[-2]+=r.pop()
    return r
def recorta(x,sr):
    e=np.convolve(np.abs(x),np.ones(int(.01*sr))/int(.01*sr),'same');q=np.where(e>e.max()*.004)[0]   # umbral muy bajo: las eses y los finales suaves no se muerden
    if not len(q):return x
    a,b=max(0,q[0]-int(.06*sr)),min(len(x),q[-1]+int(.15*sr));y=x[a:b].copy();n=int(.02*sr);y[:n]*=np.linspace(0,1,n);n=int(.02*sr);y[-n:]*=np.linspace(1,0,n);return y
def revisa(x,sr,F,ref=None):
    """nota de una toma: menos es mejor"""
    tx=' '.join(f['dicho'] for f in F);L,o=oido.oye(x,sr);c=oido.compara(tx,o);n=len(tx.split());d=len(x)/sr;t,f0=oido.tono(x,sr);v=f0>0;m=np.median(f0[v]) if v.sum()>10 else 0;st=12*np.log2(f0[v]/m) if m else np.zeros(1);rango=float(np.percentile(st,92)-np.percentile(st,8))
    ws=oido.alinea(tx.split(),x,sr,L);av=[];nota=c['error']*10;i=0
    for f in F:
        k=len(f['dicho'].split());fin=ws[min(i+k,len(ws))-1][2]
        if f['texto'].rstrip().endswith('?') and m:
            q=(t>fin-.55)&(t<fin+.12)&v
            if q.sum()>8:
                y=12*np.log2(f0[q]/m);s=float(np.mean(y[-6:])-np.mean(y[:6]));f['_sube']=round(s,1)
                if not re.search(r'\b(qué|quién|quiénes|cómo|cuál|cuándo|dónde|cuánto|cuántos|cuántas)\b',f['texto'].lower()) and s<1.2:nota+=.35;av.append('pregunta sin subida')
        i+=k
    pps=n/d;e=np.array([np.sqrt((x[j:j+int(.02*sr)]**2).mean()) for j in range(0,len(x)-int(.02*sr),int(.02*sr))]);h=0;mx=0
    for z in e<e.max()*.02:h=h+1 if z else 0;mx=max(mx,h)
    if rango<5:nota+=.5;av.append('monótona')
    if mx*.02>.95:nota+=.4;av.append(f'silencio de {mx*.02:.1f} s')
    if not 1.6<pps<4.6 and n>4:nota+=.6;av.append(f'ritmo raro {pps:.1f} pal/s')
    if (np.abs(x)>.995).mean()>1e-4:nota+=.6;av.append('satura')
    ide=None
    if ref is not None and d>1.6:
        u=oido.huella(x,sr)
        if u is not None:ide=round(float(u@ref),2);nota+=max(0,.55-ide)*3
    nota-=min(rango,12)*.02
    return dict(nota=round(nota,3),error=c['error'],faltan=c['faltan'],sobran=c['sobran'],repite=c['repite'],oido=o,rango=round(rango,1),f0=round(float(m)),pps=round(pps,2),identidad=ide,avisos=av),ws
def _toma(M,p,F,sem):
    fr=[];pe={}
    for f in F:pe[f['emo']]=pe.get(f['emo'],0)+len(f['dicho'])
    do=max(pe,key=pe.get)
    for f in F:m,k,v=_estilo(p,do);fr.append((f['dicho'],m,k,p['vel']*(v if p.get('fraseado')!='frase' else 1)*f.get('vel',1)))
    return recorta(M.di(fr,p.get('pasos',20),sem),M.sr)
def _bloque(M,p,F,ref,b,inf,nivel=0):
    mejor=None
    for s in range(p['tomas']*(3 if p['motor']=='supertonic' else 1)):
        x=_toma(M,p,F,1000*b+37*s+7);r,ws=revisa(x,M.sr,F,ref);r['toma']=s
        if mejor is None or r['nota']<mejor[1]['nota']:mejor=(x,r,ws)
        if s+1>=p['tomas'] and mejor[1]['error']<=.05 and not mejor[1]['repite'] and (not mejor[1]['avisos'] or s+1>=2*p['tomas']):break
    x,r,ws=mejor;r['tomas']=s+1
    if (r['error']>.09 or r['repite']) and len(F)>1 and nivel<3 and p['motor']=='supertonic':   # solo se rehace lo dañado, en partes más cortas
        h=len(F)//2;return _bloque(M,p,F[:h],ref,b+50,inf,nivel+1)+_bloque(M,p,F[h:],ref,b+70,inf,nivel+1)
    inf.append(dict(texto=' '.join(f['dicho'] for f in F),emociones=[f['emo'] for f in F],**r));return [(x,F,ws)]
def _pausas(x,sr,F,ws):
    """reparte el bloque en frases por el punto más silencioso entre ellas"""
    c=[0];i=0
    for f in F[:-1]:
        i+=len(f['dicho'].split());a,b=ws[i-1][2]-.10,ws[i][1]+.10;a,b=max(c[-1]/sr+.05,min(a,b-.04)),max(b,a+.04);w=int(.012*sr);z=range(int(a*sr),max(int(a*sr)+1,min(int(b*sr),len(x)-w)),max(1,w//3))
        k=min(z,key=lambda j:float((x[j:j+w]**2).mean())+1e-9*abs(j-int((a+b)/2*sr)));c.append(k+w//2)
    niv=np.sqrt((x[np.abs(x)>.02]**2).mean()) if (np.abs(x)>.02).any() else .1;w2=int(.03*sr);ok=[True]+[float(np.sqrt((x[max(0,k-w2):k+w2]**2).mean()))<niv*.008 for k in c[1:]]
    return [x[a:b] for a,b in zip(c,c[1:]+[len(x)])],ok
def hueco(f,ant,rit):
    if f.get('antes') is not None:return f['antes']
    if ant is None:return 0
    b={'…':.30,'?':.20,'!':.14,'.':.11,':':.14}.get(ant['texto'].rstrip()[-1:],.05);return min(.62,(b+EMO[f['emo']]['p']*(1 if ant['emo']!=f['emo'] else .3))*rit)
def _firma(F):
    """«Ah, por eso» va aparte: es la firma grabada del canal"""
    import actor;r=[]
    Q=[]
    for f in F:   # «…dile: Ah, por eso.» también separa la firma
        m=re.match(r'^(.+?[:,…])\s*(a+h+\W+por\s+eso+[.…!]*)$',f['texto'],re.I|re.S);Q+=[dict(f,texto=m[1]),dict(f,texto=m[2],antes=.3)] if m else [f]
    for f in Q:
        m=re.match(r'^(\W*a+h+\W+por\s+eso+)\s*[:.…!]+\s*(.+)$',f['texto'],re.I|re.S)
        if m:r+=[dict(f,texto=m[1]+'.',emo='revelacion'),dict(f,texto=m[2][0].upper()+m[2][1:],emo='humor',antes=None)]
        else:r.append(f)
    for f in r:
        f['firma']=actor.es_firma(f['texto'])
        if f['firma'] and f.get('antes') is None:f['antes']=.42
    return r
def _actua(F,p,inf):
    """el personaje: voz/actor.py genera los bloques; aquí se bajan respiros y se alinean"""
    import actor,personaje;par=[]
    if any(f.get('personaje') for f in F):raise ValueError('el perfil actor no mezcla otros personajes todavía')
    for x,ix,papel,q in actor.bloques(F,p.get('tomas',3),p.get('semilla',7),F[0].get('historia')):
        fr=[F[i] for i in ix];tx=' '.join(f['dicho'] for f in fr);q.setdefault('avisos',[]);q['emociones']=[papel];inf.append(q)
        if papel=='firma':par.append((x,fr,[['Ah,',0,.42],['por',.5,.72],['eso.',.72,1.33]]));continue
        x=recorta(personaje.limpia(x,48000,baja=12,largo=(.03,.8)),48000);par.append((x,fr,oido.alinea(tx.split(),x,48000)))
    mal=[q['texto'] for q in inf if q['error']>.14 or q['repite']]
    if mal:raise RuntimeError('bloques que no pasaron el control: '+' | '.join(mal))
    return par
def narra(F,nombre=None,rit=1.0,extra=None):
    """→ dict(x, sr, frases=[{texto,dicho,emo,ini,fin,palabras}], informe)"""
    cola=[nombre or perfil()[0]]+[q for q in PF['respaldo'] if q!=(nombre or perfil()[0])];err=[]
    for n in cola:
        try:return _narra([dict(f) for f in F],n,rit,extra,err)
        except Exception as e:err.append(f'{n}: {type(e).__name__}: {e}'[:300]);print('AVISO voz:',err[-1],'→ uso el respaldo',file=sys.stderr)
    raise RuntimeError('Ningún motor de voz funcionó: '+' | '.join(err))
def _narra(F,n,rit,extra,err):
    t0=time.time();_,p=perfil(n);act=p['motor']=='actor';M=None if act else _motor(p);sr=48000 if act else M.sr;inf=[]
    if act:F=_firma(F)
    for f in F:
        f['dicho']=normaliza(f['texto'],extra)
        if not re.search(r'\w',f['dicho']):raise ValueError('frase vacía: '+f['texto'])
    ref=None;rp=f'{AQ}/identidad_{n}.json'
    if os.path.exists(rp):ref=np.array(json.load(open(rp)))
    B=[[i] for i in range(len(F))] if p.get('fraseado')=='frase' else bloques(F);par=[]
    if act:par=_actua(F,p,inf);B=[]
    for b,ix in enumerate(B):
        q=F[ix[0]].get('personaje')
        if not q:par+=_bloque(M,p,[F[i] for i in ix],ref,b,inf);continue
        pp=dict(motor='kokoro',mezcla=mezcla(q['voces']),idioma='es-419',vel=q.get('vel',1.08),tomas=1);tn=2**(q.get('tono',0)/12);pp['vel']/=tn;K=_motor(pp)
        from scipy.signal import resample_poly
        for x,fr,ws in _bloque(K,pp,[F[i] for i in ix],None,b,inf):
            e=K.sr*tn/sr;x=resample_poly(x,1000,int(round(1000*e))).astype('float32');par.append((x,fr,[[w,u/tn,v/tn] for w,u,v in ws]))
    # nivel parejo entre bloques, sin aplastar la expresión
    nv=[np.sqrt((x[np.abs(x)>.02]**2).mean()) if (np.abs(x)>.02).any() else .1 for x,_,_ in par];me=np.median(nv);S=[];t=0;out=[];ant=None
    for (x,fr,ws),l in zip(par,nv):
        x=x*float(np.clip(me/l,.7,1.4));tr,ok=_pausas(x,sr,fr,ws)
        for f,y,hay in zip(fr,tr,ok):
            h=hueco(f,ant,rit) if p.get('fraseado')!='frase' else (0 if ant is None else f.get('antes') if f.get('antes') is not None else .11);
            if f is not fr[0]:h=max(0,h-.12) if hay and f.get('antes') is not None else 0   # dentro del bloque respeta la pausa que hizo la voz
            S.append((np.random.RandomState(3).randn(int(h*sr))*1.5e-4).astype('float32'));t+=len(S[-1])/sr   # aire de sala, no silencio digital
            y=y.copy();S.append(y.astype('float32'));out.append(dict(f,ini=t,fin=t+len(y)/sr));t+=len(y)/sr;ant=f
    x=np.concatenate(S);L,o=oido.oye(x,sr);W=[w for f in out for w in f['dicho'].split()];al=oido.alinea(W,x,sr,L);i=0
    for f in out:k=len(f['dicho'].split());f['palabras']=[[w,round(max(f['ini'],a),3),round(min(f['fin'],max(b,a+.03)),3)] for w,a,b in al[i:i+k]];i+=k;f.pop('_sube',None)
    tot=oido.compara(' '.join(W),o);g=dict(perfil=n,motor=p['motor'],dur=round(len(x)/sr,2),segundos_generar=round(time.time()-t0,1),error_total=tot['error'],faltan=tot['faltan'],sobran=tot['sobran'],fallos_previos=err,bloques=inf);g['aprobado']=tot['error']<=.10 and all(b['error']<=.14 and not b['repite'] for b in inf)
    return dict(x=x,sr=sr,frases=out,informe=g)
if __name__=='__main__':
    import soundfile as sf,argparse
    a=argparse.ArgumentParser();a.add_argument('texto',help='archivo .txt o texto');a.add_argument('salida');a.add_argument('--perfil');a.add_argument('--crudo',action='store_true');z=a.parse_args()
    t=open(z.texto,encoding='utf-8').read() if os.path.exists(z.texto) else z.texto;r=narra(dirige(t),z.perfil);x=r['x'] if z.crudo else maestro.voz(r['x'],r['sr'],-14);sf.write(z.salida,x,r['sr']);json.dump({'frases':r['frases'],'informe':r['informe']},open(os.path.splitext(z.salida)[0]+'.json','w'),ensure_ascii=False,indent=1);i=r['informe'];print(i['perfil'],i['dur'],'s · error',i['error_total'],'· aprobado' if i['aprobado'] else '· NO APROBADO',i['segundos_generar'],'s de cómputo')
