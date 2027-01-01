"""Del audio crudo del narrador al audio final: respiraciones, pausas, masterización y juez de candidatos.
  python3 voz/personaje.py guion.txt salida.mp3 candidato1.wav candidato2.wav ...
No cambia velocidad ni tono. Devuelve código 3 si ningún candidato pasa los controles graves."""
import sys,os,re,json,subprocess,tempfile,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import oido
H=.01
def zonas(x,sr):
    """Tramos sin voz entre frases: [(ini,fin,pico_dB,es_respiro)]. Los 40 ms pegados a la voz nunca se tocan (colas de s, f, t)."""
    n=int(H*sr);N=len(x)//n;e=np.sqrt((x[:N*n].reshape(N,n)**2).mean(1));ref=np.sqrt((x[np.abs(x)>.02]**2).mean());db=20*np.log10(e/ref+1e-7)
    t,f0=oido.tono(x,sr);v=np.zeros(N,bool)
    for a,f in zip(t,f0):
        if f>0:v[max(0,int(a/H)-2):int(a/H)+3]=True
    q=(~v&(db<-17))|(db<-38);R=[];i=0
    while i<N:
        j=i
        while j<N and q[j]==q[i]:j+=1
        if q[i] and j-i>=14:
            a=i if i==0 else i+4;b=j if j==N else j-4;m=float(np.percentile(db[a+2:b-2] if b-a>8 else db[a:b],70));R.append((a*n,b*n,m,m>-40))
        i=j
    return R
def medidas(x,sr):
    R=zonas(x,sr);R=[r for r in R if r[0]>0 and r[1]<len(x)-int(.02*sr)];res=[r for r in R if r[3]]
    return dict(respiros=len(res),seg_respiro=round(sum(b-a for a,b,_,_ in res)/sr,1),pausas=len(R),pausa_max=round(max([(b-a)/sr for a,b,_,_ in R] or [0]),2))
def limpia(x,sr,baja=18,largo=(.12,.36),larga=(),t_larga=.6,borde=.05):
    """Atenúa los respiros (no los borra) y acorta la pausa por su centro en proporción (así no quedan todas iguales). larga: segundos (tiempo original) donde la pausa es dramática."""
    o=[];p=0;n6=int(.012*sr)
    for a,b,m,r in zonas(x,sr):
        s=x[a:b].copy();orilla=a==0 or b>=len(x)-int(.02*sr)
        if r:
            g=10**(-max(0,min(baja,m+46))/20);k=min(len(s)//3,int(.03*sr));w=np.full(len(s),g);
            if k>1:
                if a>0:w[:k]=np.linspace(1,g,k)
                if b<len(x):w[-k:]=np.linspace(g,1,k)
            s=s*w
        T=borde if orilla else (t_larga if any(a/sr-.15<=c<=b/sr+.15 for c in larga) else min(len(s)/sr,largo[0]+largo[1]*len(s)/sr));L=int(T*sr)
        if len(s)>L+n6:
            if a==0:s=s[-L:]
            elif b>=len(x)-int(.02*sr):s=s[:max(L,int(.12*sr))]
            else:
                h=L//2;c=s[:h+n6].copy();d=s[-(L-h):].copy();r1=np.linspace(0,1,n6);c[-n6:]=c[-n6:]*(1-r1)+d[:n6]*r1;s=np.concatenate([c,d[n6:]])
        o+=[x[p:a],s];p=b
    o.append(x[p:]);y=np.concatenate(o).astype('float32');k=int(.008*sr);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);return y
def _lufs(f):
    return json.loads(re.search(r'\{[^{}]+\}\s*$',subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',f,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr).group())
def maestro(x,sr,sal,lufs=-14.,pico=-1.3):
    """EQ suave, de-esser dinámico, compresión 2:1 lenta y limitador. Nada de radio comercial."""
    w=tempfile.mktemp('.wav');sf.write(w,x,sr,'PCM_24');g=lufs-float(_lufs(w)['input_i'])
    for i in range(5):
        f=f"highpass=f=70,equalizer=f=260:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=.9:g=1.5,deesser=i=.25:m=.4:f=.5,acompressor=threshold=-20dB:ratio=2:attack=15:release=160:knee=6,volume={g:.2f}dB,aresample=192000,alimiter=limit={10**(pico/20):.3f}:level=false:attack=3:release=50,aresample=48000"
        subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',w,'-af',f,'-b:a','256k' if sal.endswith('mp3') else '0',sal],check=True);m=_lufs(sal);d=lufs-float(m['input_i'])
        if abs(d)<.15:break
        g+=d
    os.remove(w);return dict(lufs=float(m['input_i']),pico=float(m['input_tp']))
def juez(x,sr,guion,ref=None,ppm=(150,190)):
    """Controles y nota (menor es mejor). graves → ese candidato no se publica."""
    _,o=oido.oye(x,sr);c=oido.compara(guion,o);t,f0=oido.tono(x,sr);v=f0>0;M=medidas(x,sr);D=len(x)/sr;pal=len(re.findall(r'\w+',guion));p=pal/D*60
    st=12*np.log2(f0[v]/np.median(f0[v]));r=float(np.percentile(st,95)-np.percentile(st,5))
    # caída de energía: entonación del último tercio frente al resto
    u=t[v]>D*2/3;z=lambda s:float(np.percentile(s,92)-np.percentile(s,8)) if len(s)>20 else 0;cae=z(st[~u])-z(st[u])
    h=oido.huella(x,sr);k=int(4*sr);tr=[oido.huella(x[i:i+k],sr) for i in range(0,len(x)-k+1,k)];cons=min(float(a@h) for a in tr) if tr else 1
    i=float(h@ref) if ref is not None else None;cl=int((np.abs(x)>.995).sum())
    graves=[]
    if c['error']>.06:graves.append('texto')
    if c['repite']:graves.append('repite')
    if i is not None and i<.6:graves.append('timbre')
    if cl>20:graves.append('saturado')
    if M['pausa_max']>1.3:graves.append('silencio')
    n=c['error']*60+max(0,ppm[0]-p)*.05+max(0,p-ppm[1])*.05+M['seg_respiro']*.35+max(0,10-r)*.35+max(0,cae)*.3+max(0,.55-cons)*6+(max(0,.85-i)*6 if i is not None else 0)+5*len(graves)
    return dict(nota=round(n,2),graves=graves,error=c['error'],faltan=c['faltan'],sobran=c['sobran'],ppm=round(p),dur=round(D,1),rango=round(r,1),caida=round(cae,1),timbre_interno=round(cons,2),identidad=None if i is None else round(i,2),**M,oido=o)
if __name__=='__main__':
    g=open(sys.argv[1]).read();C=[]
    for f in sys.argv[3:]:
        x,sr=sf.read(f,dtype='float32');y=limpia(x,sr);j=juez(y,sr,g);C.append((j['nota'],f,y,sr,j));print(f,json.dumps(j,ensure_ascii=False))
    C.sort(key=lambda c:c[0])
    if C[0][4]['graves']:print('NINGUNO PASA');sys.exit(3)
    print('ELEGIDO',C[0][1],maestro(C[0][2],C[0][3],sys.argv[2]))
