#!/usr/bin/env python3
"""Studio 2.0 · Voz + alineación real.  voz2.py <video>   Lee <video>.sb.json y escribe <video>.wav y <video>.json
La voz del canal sale de voz/narrador.py: genera bloques completos con dirección emocional, elige la mejor toma y revisa palabras omitidas.
Cada plano: {"voz":"[INTRIGA] texto hablado","emo_voz":"intriga","sub":"texto en *pantalla* (| corta bloque, palabra{frio} efecto)","vel":1.0,"tono":0,"pausa":0.12}
La alineación la hace un reconocedor de voz local (sherpa-onnx): sirve para subtítulos, visemas y para revisar la pronunciación."""
import sys,json,os,re,unicodedata,difflib,numpy as np,soundfile as sf
AQ=os.path.dirname(os.path.abspath(__file__))
def norma(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def busca(n,rutas):
    for r in rutas:
        if os.path.exists(os.path.join(r,n)):return os.path.join(r,n)
    raise SystemExit(f'Falta {n}: corre estudio2/preparar.sh')
REC=None
def oye(x,sr):
    """transcribe: [(letra, segundo)], texto"""
    global REC
    import sherpa_onnx
    from scipy.signal import resample_poly
    if REC is None:
        d=os.path.dirname(busca('encoder.onnx',[os.environ.get('ASR_ES',''),AQ+'/asr','/home/claude/sis/asr']))
        REC=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=d+'/tokens.txt',encoder=d+'/encoder.onnx',decoder=d+'/decoder.onnx',joiner=d+'/joiner.onnx',num_threads=2)
    y=resample_poly(x,16000//np.gcd(16000,sr),sr//np.gcd(16000,sr)).astype('float32');y=np.concatenate([np.zeros(3200,'float32'),y,np.zeros(40000,'float32')])
    s=REC.create_stream();s.accept_waveform(16000,y);s.input_finished()
    while REC.is_ready(s):REC.decode_stream(s)
    tk,ts=REC.tokens(s),[t-.2 for t in REC.timestamps(s)];L=[]
    for i,(k,t) in enumerate(zip(tk,ts)):
        q=norma(k);e=min(ts[i+1] if i+1<len(ts) else t+.12,t+.28)
        for j,c in enumerate(q):L.append((c,t+(e-t)*j/len(q)))
    return L,REC.get_result(s)
def alinea(texto,x,sr,t0,t1):
    """tiempo de cada palabra: ancla las letras reconocidas y reparte las demás según su largo"""
    ws=texto.split();L,oido=oye(x,sr);A=''.join(norma(w) for w in ws);B=''.join(c for c,_ in L)
    dur=t1-t0;ank=[(0,.02)];
    for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        if m.size>=2:
            for k in range(m.size):ank.append((m.a+k,L[m.b+k][1]-.03))
    ank=sorted(set(ank));lim=[ank[0]]
    for a in ank[1:]:
        if a[0]>lim[-1][0] and a[1]>=lim[-1][1]:lim.append(a)
    if lim[-1][0]<len(A):lim.append((len(A),max(lim[-1][1]+.06,dur-.02)))
    xs,ys=zip(*lim);f=lambda i:float(np.clip(np.interp(i,xs,ys),0,dur));r=[];i=0
    for w in ws:
        n=len(norma(w));r.append([w,round(t0+f(i),3),round(t0+f(i+max(1,n)),3)]);i+=n
    sim=difflib.SequenceMatcher(None,A,B,autojunk=False).ratio() if A else 1
    return r,oido,round(sim,3)
def subt(sub,pal,fin):
    """bloques en pantalla con el tiempo de las palabras habladas"""
    H=[norma(w) for w,_,_ in pal];bl=[b.split() for b in sub.split('|')]
    if '|' not in sub:
        bl=[[]]
        for w in sub.split():
            if bl[-1] and (len(bl[-1])>=4 or len(' '.join(bl[-1]+[w]).replace('*',''))>24):bl.append([])
            bl[-1].append(w)
            if re.search(r'[.!?…:;,]$',w) and len(bl[-1])>=2:bl.append([])
        bl=[b for b in bl if b]
    pl=[w for b in bl for w in b];lim=lambda w:norma(re.sub(r'\{.*?\}','',w));P=[lim(w) for w in pl];T=[None]*len(pl)
    if len(P)==len(H):T=[(a,b) for _,a,b in pal]
    else:
        for m in difflib.SequenceMatcher(None,P,H,autojunk=False).get_matching_blocks():
            for k in range(m.size):T[m.a+k]=tuple(pal[m.b+k][1:])
        i=0
        while i<len(T):
            if T[i]:i+=1;continue
            j=i
            while j<len(T) and not T[j]:j+=1
            a=T[i-1][1] if i else pal[0][1];b=T[j][0] if j<len(T) else pal[-1][2];n=[max(1,len(P[k])) for k in range(i,j)];s=sum(n);t=a
            for k,q in zip(range(i,j),n):T[k]=(t,t+(b-a)*q/s);t+=(b-a)*q/s
            i=j
    r=[];i=0
    for b in bl:
        ws=[]
        for w in b:
            e=re.search(r'\{(\w+)\}',w);tx=re.sub(r'\{.*?\}','',w);ws.append([tx.replace('*',''),round(T[i][0],3),round(T[i][1],3),int('*' in tx),e.group(1) if e else None]);i+=1
        r.append({'a':ws[0][1]-.04,'w':ws})
    for k,b in enumerate(r):b['b']=round(r[k+1]['a'] if k+1<len(r) else fin,3);b['a']=round(b['a'],3)
    return r
def nivel(v,sr,dur):
    n=int(dur*30)+2;e=[]
    for i in range(n):
        s=v[int(i/30*sr):int((i+1)/30*sr)];e.append(float(np.sqrt((s**2).mean())) if len(s) else 0)
    m=np.percentile([q for q in e if q>.005] or [1],92);return [round(min(1,q/m),3) for q in e]
def main_anterior(V):
    """La voz en uso hasta que el dueño elija otra (perfil "anterior"). No tocar."""
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    sb=json.load(open(V+'.sb.json'));R=[AQ,'/home/claude/tts','/home/claude'];k=Kokoro(busca('kokoro-v1.0.onnx',R),busca('voices-v1.0.bin',R))
    T=[];pal=[];sub=[];rep=[];p=[];t=sb.get('inicio',.12);sr=24000;p.append(np.zeros(int(t*sr),'float32'));pend=[]
    for P in sb['planos']:
        if not P.get('voz'):
            d=P.get('dur',1);T.append([round(t,3),round(t+d,3),'']);p.append(np.zeros(int(d*sr),'float32'));t+=d;continue
        r=2**(P.get('tono',0)/12);a,_=k.create(P['voz'],voice=P.get('voces',sb.get('voces','em_alex')),speed=sb.get('vel',1.08)*P.get('vel',1)/r,lang='es')
        if abs(r-1)>.001:a=resample_poly(a,1000,int(1000*r))
        q=np.where(np.abs(a)>.012)[0];a=a[max(0,q[0]-480):q[-1]+1200].astype('float32');d=len(a)/sr
        w,oido,sim=alinea(P['voz'],a,sr,t,t+d);rep.append({'dice':P['voz'],'oido':oido,'parecido':sim});pal+=w;pend.append((P.get('sub',P['voz']),w,len(T)));T.append([round(t,3),round(t+d,3),P['voz']]);pa=P.get('pausa',.11);p.append(a);p.append(np.zeros(int(pa*sr),'float32'));t+=d+pa
    dur=round(t+sb.get('final',.15),3);p.append(np.zeros(int(sb.get('final',.15)*sr),'float32'));v=np.concatenate(p);v*=.9/np.abs(v).max()
    for s,w,i in pend:sub+=subt(s,w,T[i+1][0]-.02 if i+1<len(T) else dur)
    sf.write(V+'.wav',v,sr);json.dump({'T':T,'dur':dur,'env':nivel(v,sr,dur),'palabras':pal,'sub':sub,'pron':rep},open(V+'.json','w'),ensure_ascii=False)
    print(V,'dur',dur,'palabras',len(pal));[print('  ¿pronunciación?',x['parecido'],'|',x['dice'],'→',x['oido']) for x in rep if x['parecido']<.86]
def main(V):
    """La voz la hace voz/narrador.py (perfil activo en voz/perfiles.json). Un plano con "voces" distinto de la voz del canal es un personaje (Kokoro)."""
    sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(AQ)),'voz'));import json as _j;pf=_j.load(open(os.path.join(sys.path[0],'perfiles.json')))
    sb=json.load(open(V+'.sb.json'))
    if (sb.get('voz_perfil') or os.environ.get('VOZ_PERFIL') or pf['activo'])=='anterior':return main_anterior(V)
    import narrador as N,maestro;canal={None,'em_alex',sb.get('voces')} if sb.get('voces') in(None,'em_alex') else {None};F=[];ini=sb.get('inicio',.12);ant=0;arr=[]
    for i,P in enumerate(sb['planos']):
        if not P.get('voz'):ant+=P.get('dur',1);continue
        vz=P.get('voces',sb.get('voces'));ff=N.dirige(P['voz'],P.get('emo_voz'))
        for j,f in enumerate(ff):
            f['plano']=i;f['vel']=P.get('vel',1);f['historia']=sb.get('historia');f['actua']=P.get('actua');f['perfil']=P.get('perfil_voz')
            if vz not in canal:f['personaje']={'voces':vz,'tono':P.get('tono',0),'vel':sb.get('vel',1.08)}
            if j==0 and (ant or f.get('antes') is not None):f['antes']=(f.get('antes') or 0)+ant if F else f.get('antes');arr.append((i,ant));ant=0
        F+=ff
        if 'pausa' in P and i+1<len(sb['planos']):ant+=P['pausa']
    import actor
    if pf['perfiles'].get(sb.get('voz_perfil') or os.environ.get('VOZ_PERFIL') or pf['activo'],{}).get('motor')=='actor' and not sb.get('sin_critica'):
        m=actor.critica([dict(f,firma=actor.es_firma(f['texto'])) for f in F],sb.get('historia'))
        if m:raise SystemExit('PARTITURA PLANA: '+' · '.join(m)+'. Reescribe emo_voz/actua en el storyboard (ver voz/PERSONAJE.md)')
    mudo0=0
    for P in sb['planos']:
        if P.get('voz'):break
        mudo0+=P.get('dur',1)
    r=N.narra(F,sb.get('voz_perfil'),extra=sb.get('pronunciacion'));sr=r['sr'];x=maestro.voz(r['x'],sr,-16);off=ini+mudo0;T=[None]*len(sb['planos']);pal=[];rep=[]
    for f in r['frases']:
        i=f['plano'];a,b=round(off+f['ini'],3),round(off+f['fin'],3);T[i]=[a,b,''] if T[i] is None else [T[i][0],b,''];pal.append((i,[[w,round(off+u,3),round(off+v,3)] for w,u,v in f['palabras']]))
    for b in r['informe']['bloques']:rep.append({'dice':b['texto'],'oido':b['oido'],'parecido':round(1-b['error'],3)})
    t=ini
    for i,P in enumerate(sb['planos']):   # planos sin voz: ocupan su duración justo antes del siguiente que habla
        if T[i]:T[i][2]=P['voz'];t=T[i][1];continue
        d=P.get('dur',1);n=next((T[j][0] for j in range(i+1,len(T)) if T[j]),None);q=sum(sb['planos'][j].get('dur',1) for j in range(i,next((j for j in range(i,len(T)) if T[j]),len(T))));a=round(n-q,3) if n is not None else round(t+.02,3);T[i]=[a,round(a+d,3),''];t=a+d
    dur=round(max(T[-1][1],off+len(x)/sr)+sb.get('final',.15),3);v=np.concatenate([np.zeros(int(off*sr),'float32'),x]);v=np.pad(v,(0,max(0,int(dur*sr)-len(v))))[:int(dur*sr)];v*=.9/np.abs(v).max();sub=[]
    for i,P in enumerate(sb['planos']):
        w=[q for j,L in pal if j==i for q in L]
        if w:sub+=subt(P.get('sub') or re.sub(r'\[[^\]]*\]','',P['voz']),w,T[i+1][0]-.02 if i+1<len(T) else dur)
    sf.write(V+'.wav',v,sr);inf=r['informe'];json.dump({'T':T,'dur':dur,'env':nivel(v,sr,dur),'palabras':[q for _,L in pal for q in L],'sub':sub,'pron':rep,'maestro':1,'voz':inf},open(V+'.json','w'),ensure_ascii=False)
    print(V,'dur',dur,'palabras',sum(len(L) for _,L in pal),'· perfil',inf['perfil'],'· error',inf['error_total'],'· '+('voz aprobada' if inf['aprobado'] else 'REVISAR VOZ'),'·',inf['segundos_generar'],'s')
    for b in inf['bloques']:
        if b['error']>.05 or b['avisos']:print('  ¿revisar?',b['error'],b['avisos'],'faltan',b['faltan'],'sobran',b['sobran'],'|',b['texto'],'→',b['oido'])
    if inf['error_total']>.22:raise SystemExit('La voz no pasó el control: cambia la frase o agrega la palabra a voz/pronunciacion.json')
if __name__=='__main__':main(sys.argv[1])
