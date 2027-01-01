import sys,glob,numpy as np,soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0,'/home/claude/vn/voz');import personaje as P,oido
L=lambda f:resample_poly(sf.read(f,dtype='float32')[0],2,1).astype('f')
G=open('q/guion.txt').read();c=oido.huella(L('q/d/a_11.wav'),48000)
for f in sorted(glob.glob('q/v/*.wav')):
    x=L(f);j=P.juez(x,48000,G,c,(155,190));t,f0=oido.tono(x,48000);D=len(x)/48000
    # firma: último 1,1 s → subida de «Ah» y caída final; nivel relativo
    q=f0[(t>D-1.5)&(f0>0)&(f0<300)];fi=(int(q.max()),int(np.median(q[-4:]))) if len(q)>4 else None
    # variedad de velocidad: desviación de pausas; energía dinámica
    e=np.array([np.sqrt((x[i:i+4800]**2).mean()) for i in range(0,len(x)-4800,4800)]);e=e[e>e.max()*.1];v=f0[(f0>0)]
    print(f[4:-4],'f0',int(np.median(v)),'id',j['identidad'],'nota',j['nota'],'err',j['error'],j['faltan'],j['sobran'],'ppm',j['ppm'],'dur',j['dur'],'rango',j['rango'],'caida',j['caida'],'t_int',j['timbre_interno'],'resp',j['respiros'],'pmax',j['pausa_max'],'din',round(float(20*np.log10(np.percentile(e,95)/np.percentile(e,20))),1),'firma',fi,j['graves'],flush=True)
