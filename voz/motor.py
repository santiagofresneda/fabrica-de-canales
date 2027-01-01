"""Motores de voz locales, gratis y sin GPU. Descarga los modelos la primera vez (GitHub Releases oficiales), con reintentos y verificación."""
import os,sys,re,struct,subprocess,tarfile,unicodedata,time,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__));RZ=os.path.dirname(AQ);CASA=os.environ.get('VOZ_MODELOS',os.path.expanduser('~/modelos_voz'))
from normaliza import fonetica
def baja(url,dst,minimo):
    for i in range(4):
        if os.path.exists(dst) and os.path.getsize(dst)>=minimo:return dst
        os.makedirs(os.path.dirname(dst),exist_ok=True);subprocess.run(['curl','-fsSL','--retry','3','-m','900','-o',dst+'.p',url]);
        if os.path.exists(dst+'.p') and os.path.getsize(dst+'.p')>=minimo:os.replace(dst+'.p',dst);return dst
        time.sleep(2**i)
    raise RuntimeError('No pude descargar '+url)
def paquetes(*p):
    import importlib
    f=[b for a,b in p if not _hay(a)]
    if f:subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages',*f],check=True)
def _hay(m):
    import importlib.util;return importlib.util.find_spec(m) is not None
class Supertonic:
    """Supertonic 3 (Supertone; código MIT, pesos OpenRAIL-M). Genera el bloque entero de una vez; la emoción se mezcla por zonas de tiempo."""
    sr=44100;C=3072;N='sherpa-onnx-supertonic-3-tts-int8-2026-05-11'
    def __init__(s):
        paquetes(('onnxruntime','onnxruntime'));import onnxruntime as ort;d=next((x for x in(os.path.join(CASA,s.N),'/home/claude/voz/'+s.N) if os.path.exists(x+'/vocoder.int8.onnx')),None)
        if not d:
            z=baja(f'https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{s.N}.tar.bz2',os.path.join(CASA,s.N+'.tar.bz2'),120_000_000);tarfile.open(z).extractall(CASA,filter='data');os.remove(z);d=os.path.join(CASA,s.N)
        o=ort.SessionOptions();o.intra_op_num_threads=max(1,os.cpu_count() or 2);o.log_severity_level=3
        s.m={k:ort.InferenceSession(f'{d}/{k}.int8.onnx',o,providers=['CPUExecutionProvider']) for k in('duration_predictor','text_encoder','vector_estimator','vocoder')}
        b=open(d+'/voice.bin','rb').read();n,a,c,_,e,f=struct.unpack('<6q',b[:48]);x=np.frombuffer(b[48:],'<f4');s.ttl=x[:n*a*c].reshape(n,a,c).copy();s.dp=x[n*a*c:].reshape(n,e,f).copy();s.idx=np.fromfile(d+'/unicode_indexer.bin','<i4');s.V={f'{g}{i+1}':i+5*(g=='M') for g in 'FM' for i in range(5)}
    def estilo(s,m,k=1.0):
        m={v:max(0,w) for v,w in m.items()};t=sum(m.values());a=sum(s.ttl[s.V[v]]*w/t for v,w in m.items());d=sum(s.dp[s.V[v]]*w/t for v,w in m.items());med=s.ttl[5:].mean(0);return (med+(a-med)*k)[None].astype('f'),d[None].astype('f')
    def _ids(s,t):
        t=unicodedata.normalize('NFKD',re.sub(r'\s+',' ',fonetica(t)).strip().replace('—',', '));r=[s.idx[ord(c)] for c in f'<es>{t}</es>' if ord(c)<65536];return np.array([[i for i in r if i>=0]],np.int64)
    def _dur(s,t,dp):
        I=s._ids(t);return float(s.m['duration_predictor'].run(None,dict(text_ids=I,style_dp=dp,text_mask=np.ones((1,1,I.shape[1]),'f')))[0][0])
    def di(s,fr,pasos=20,sem=0):
        """fr: [(texto, mezcla, k, vel)] → audio del bloque completo, con entonación continua"""
        E=[s.estilo(m,k) for _,m,k,_ in fr];tx=' '.join(f[0] for f in fr);base=E[max(range(len(fr)),key=lambda i:len(fr[i][0]))]
        pr=[len(f[0])+3 for f in fr];tot=s._dur(tx,base[1]);d=[tot*p/sum(pr)/f[3] for p,f in zip(pr,fr)];D=sum(d);I=s._ids(tx);M=np.ones((1,1,I.shape[1]),'f');L=int(np.ceil(D*s.sr/s.C));LM=np.ones((1,1,L),'f')
        em={};
        for i,e in enumerate(E):em.setdefault(e[0].tobytes(),[e[0],[]])[1].append(i)
        c=(np.arange(L)+.5)*s.C/s.sr;b=np.concatenate([[0],np.cumsum(d)]);z=[]
        for i in range(len(fr)):
            l=np.ones(L) if i==0 else np.clip((c-b[i]+.18)/.36,0,1);r=np.ones(L) if i==len(fr)-1 else 1-np.clip((c-b[i+1]+.18)/.36,0,1);z.append(l*r)
        W=[sum(z[i] for i in g) for _,g in em.values()];S=sum(W);W=[(w/S).astype('f')[None,None] for w in W]
        T=[s.m['text_encoder'].run(None,dict(text_ids=I,style_ttl=e,text_mask=M))[0] for e,_ in em.values()];x=np.random.RandomState(sem).randn(1,144,L).astype('f')
        for i in range(pasos):
            x=sum(w*s.m['vector_estimator'].run(None,dict(noisy_latent=x,text_emb=t,style_ttl=e,latent_mask=LM,text_mask=M,current_step=np.array([i],'f'),total_step=np.array([pasos],'f')))[0] for w,t,(e,_) in zip(W,T,em.values()))
        return s.m['vocoder'].run(None,dict(latent=x))[0][0][:int(D*s.sr)].astype('float32')
class Kokoro:
    """Kokoro-82M (Apache 2.0): respaldo."""
    sr=24000
    def __init__(s,idioma='es-419'):
        paquetes(('kokoro_onnx','kokoro-onnx'));from kokoro_onnx import Kokoro as K;u='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/';r=[os.path.expanduser('~/kokoro'),RZ+'/mascota3d/estudio2','/home/claude/tts','/home/claude',CASA]
        p=[next((f'{d}/{n}' for d in r if os.path.exists(f'{d}/{n}') and os.path.getsize(f'{d}/{n}')>=q),None) or baja(u+n,f'{CASA}/{n}',q) for n,q in(('kokoro-v1.0.onnx',300_000_000),('voices-v1.0.bin',20_000_000))];s.k=K(*p);s.idioma=idioma
    def di(s,fr,pasos=0,sem=0):
        tx=' '.join(f[0] for f in fr);m=fr[0][1];t=sum(m.values());v=sum(s.k.get_voice_style(n)*w/t for n,w in m.items());n=sum(len(f[0]) for f in fr);vel=sum(f[3]*len(f[0]) for f in fr)/n;return s.k.create(tx,voice=v,speed=float(np.clip(vel,.6,1.8)),lang=s.idioma)[0].astype('float32')
