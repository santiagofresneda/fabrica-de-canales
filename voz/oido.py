"""Oído del estudio: transcribe (sherpa-onnx, español), alinea palabras, mide tono e identidad de la voz. Todo local."""
import os,re,subprocess,tarfile,unicodedata,difflib,numpy as np
from motor import baja,paquetes,CASA,RZ
norma=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
son=lambda w:re.sub(r'(.)\1','\\1',norma(w).replace('h','').replace('z','s').replace('v','b').replace('ll','y').replace('ce','se').replace('ci','si').replace('qu','k').replace('c','k').replace('x','s'))
REC=EXT=None
def _asr():
    paquetes(('sherpa_onnx','sherpa-onnx'),('scipy','scipy'));n='sherpa-onnx-streaming-zipformer-es-kroko-2025-08-06'
    for d in(os.environ.get('ASR_ES',''),RZ+'/mascota3d/estudio2/asr','/home/claude/sis/asr',f'{CASA}/{n}'):
        if d and os.path.exists(d+'/encoder.onnx'):return d
    z=baja(f'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{n}.tar.bz2',f'{CASA}/{n}.tar.bz2',20_000_000);tarfile.open(z).extractall(CASA,filter='data');os.remove(z);return f'{CASA}/{n}'
def _16k(x,sr):
    from scipy.signal import resample_poly
    g=np.gcd(16000,sr);return resample_poly(x,16000//g,sr//g).astype('float32')
def oye(x,sr):
    """[(letra, segundo)], texto oído"""
    global REC
    import sherpa_onnx
    if REC is None:d=_asr();REC=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=d+'/tokens.txt',encoder=d+'/encoder.onnx',decoder=d+'/decoder.onnx',joiner=d+'/joiner.onnx',num_threads=2)
    y=np.concatenate([np.zeros(3200,'float32'),_16k(x,sr),np.zeros(40000,'float32')]);s=REC.create_stream();s.accept_waveform(16000,y);s.input_finished()
    while REC.is_ready(s):REC.decode_stream(s)
    tk,ts=REC.tokens(s),[t-.2 for t in REC.timestamps(s)];L=[]
    for i,(k,t) in enumerate(zip(tk,ts)):
        q=norma(k);e=min(ts[i+1] if i+1<len(ts) else t+.12,t+.28)
        for j,c in enumerate(q):L.append((c,t+(e-t)*j/len(q)))
    return L,REC.get_result(s)
def alinea(ws,x,sr,L=None):
    """[[palabra, ini, fin]] anclando las letras oídas"""
    if L is None:L,_=oye(x,sr)
    A=''.join(norma(w) for w in ws);B=''.join(c for c,_ in L);d=len(x)/sr;ank=[(0,.02)]
    for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        if m.size>=2:ank+=[(m.a+k,L[m.b+k][1]-.03) for k in range(m.size)]
    ank=sorted(set(ank));lim=[ank[0]]
    for a in ank[1:]:
        if a[0]>lim[-1][0] and a[1]>=lim[-1][1]:lim.append(a)
    if lim[-1][0]<len(A):lim.append((len(A),max(lim[-1][1]+.06,d-.02)))
    xs,ys=zip(*lim);f=lambda i:float(np.clip(np.interp(i,xs,ys),0,d));r=[];i=0
    for w in ws:n=len(norma(w));r.append([w,f(i),f(i+max(1,n))]);i+=n
    return r
def compara(dicho,oido):
    """faltan, sobran, parecido (0-1) por cómo suenan las palabras; perdona uniones y monosílabos que el reconocedor suele comerse"""
    A=[son(w) for w in dicho.split() if son(w)];B=[son(w) for w in oido.split() if son(w)];f=[];b=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if op=='equal':continue
        p,q=''.join(A[i:j]),''.join(B[k:l])
        if op=='replace' and difflib.SequenceMatcher(None,p,q).ratio()>=.74:continue
        f+=[w for w in A[i:j]];b+=[w for w in B[k:l]]
    peso=lambda L:sum(.3 if len(w)<=2 else 1 for w in L);rep=[B[i] for i in range(1,len(B)) if B[i]==B[i-1] and len(B[i])>2 and not any(A[j]==A[j-1]==B[i] for j in range(1,len(A)))]
    return dict(faltan=f,sobran=b,repite=rep,error=round((peso(f)+peso(b)*.7+2*len(rep))/max(3,peso(A)),3))
def tono(x,sr,h=.01,lo=65,hi=380):
    """F0 por autocorrelación normalizada: (tiempos, hercios; 0 = sin voz)"""
    y=_16k(x,sr);w=int(.04*16000);p=int(h*16000);n=max(0,(len(y)-w)//p);F=np.zeros(n);r0=np.sqrt((y**2).mean())*.12;a,b=int(16000/hi),int(16000/lo);v=np.hanning(w);kw=np.correlate(v,v,'full')[w-1:]
    for i in range(n):
        s=y[i*p:i*p+w]
        if np.sqrt((s**2).mean())<r0:continue
        s=(s-s.mean())*v;c=np.fft.irfft(np.abs(np.fft.rfft(s,2*w))**2)[:w];c=c/(c[0]+1e-9)/(kw/kw[0]+1e-3);k=a+int(np.argmax(c[a:b]))
        if c[k]>.45:
            for q in(2,3):
                if k//q>=a and c[k//q]>.88*c[k]:k=k//q;break
            F[i]=16000/k
    return np.arange(n)*h,F
def huella(x,sr):
    """vector que identifica la voz (None si no se pudo bajar el modelo: el control de identidad se omite, no detiene)"""
    global EXT
    try:
        import sherpa_onnx
        if EXT is None:
            p='/home/claude/voz/spk.onnx';p=p if os.path.exists(p) else baja('https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx',CASA+'/spk.onnx',20_000_000);EXT=sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=p,num_threads=2))
        s=EXT.create_stream();s.accept_waveform(16000,_16k(x,sr));s.input_finished();e=np.array(EXT.compute(s));return e/np.linalg.norm(e)
    except Exception:return None
