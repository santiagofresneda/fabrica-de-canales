#!/usr/bin/env python3
"""Studio 2.0 · Control de calidad del MP4 TERMINADO.   calidad.py <video> "<archivo.mp4>" [--sin-asr]
Mira y escucha el archivo final (no la intención): formato, duración, volumen, negros, congelados, primer fotograma, blancos quemados, cabezas cortadas,
subtítulos, pronunciación y parecido con videos anteriores. Escribe calidad_<video>.json y revision_<video>.jpg. Sale con 1 si hay un ERROR."""
import sys,json,os,re,subprocess,glob,numpy as np,cv2
AQ=os.path.dirname(os.path.abspath(__file__))
def corre(*c):r=subprocess.run(c,capture_output=True,text=True);return r.stdout+r.stderr
def huella(im):
    g=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(17,16),interpolation=cv2.INTER_AREA);return ''.join('1' if x else '0' for x in (g[:,1:]>g[:,:-1]).ravel())
def revisa(V,mp4,asr=True):
    E,A,D=[],[],{};J=json.load(open(V+'.json')) if os.path.exists(V+'.json') else {}
    P=json.loads(corre('ffprobe','-v','quiet','-print_format','json','-show_streams','-show_format',mp4));vs=[s for s in P['streams'] if s['codec_type']=='video'];au=[s for s in P['streams'] if s['codec_type']=='audio']
    if not vs or not au:return dict(errores=['falta la pista de '+('video' if not vs else 'audio')],avisos=[],datos={})
    v=vs[0];dur=float(P['format']['duration']);D.update(dur=round(dur,2),w=v['width'],h=v['height'],fps=v['avg_frame_rate'],MB=round(int(P['format']['size'])/1e6,1))
    if (v['width'],v['height'])!=(1080,1920):E.append(f"tamaño {v['width']}x{v['height']}, debe ser 1080x1920")
    if v.get('pix_fmt')!='yuv420p':E.append('formato de color '+str(v.get('pix_fmt')))
    if not 12<=dur<=59.5:E.append(f'duración {dur:.1f} s fuera de 12-59,5')
    elif not 21<=dur<=33.5:A.append(f'duración {dur:.1f} s (meta 22-32; el grupo de comparación puede ser más largo)')
    if J.get('dur') and abs(J['dur']-dur)>.35:E.append(f"dura {dur:.2f} s y el guion {J['dur']:.2f} s")
    if abs(float(au[0].get('duration',dur))-dur)>.35:E.append('audio y video no duran lo mismo')
    s=corre('ffmpeg','-nostdin','-i',mp4,'-af','ebur128=peak=true','-vf','blackdetect=d=0.15:pic_th=0.97,freezedetect=n=0.0006:d=0.9','-f','null','-')
    I=[float(x) for x in re.findall(r'I:\s+(-?[\d.]+) LUFS',s)];pk=[float(x) for x in re.findall(r'Peak:\s+(-?[\d.]+) dBFS',s)];D['lufs']=I[-1] if I else None;D['pico']=pk[-1] if pk else None
    if I and not -17<=I[-1]<=-12:E.append(f'volumen {I[-1]} LUFS (meta -14,5)')
    if pk and pk[-1]>-.3:E.append(f'pico {pk[-1]} dBFS: satura')
    for a,b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',s):E.append(f'pantalla negra de {float(a):.1f} a {float(b):.1f} s')
    for a in re.findall(r'freeze_start: ([\d.]+)',s):A.append(f'imagen quieta desde {float(a):.1f} s')
    c=cv2.VideoCapture(mp4);n=int(c.get(7));T=sorted({0,min(3,n-1)}|{int(i*n/36) for i in range(36)});F=[]
    for i in range(n):
        ok,im=c.read()
        if not ok:break
        if i in T:F.append((i/(n/dur),im))
    if len(F)<len(T)-1:E.append('el archivo no se puede leer completo')
    p=F[0][1];g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY)
    if g.std()<18 or g.mean()<14:E.append('el primer fotograma no muestra nada claro')
    q=[(t,float((im.min(2)>=251).mean())) for t,im in F];m=max(q,key=lambda x:x[1]);D['quemado']=round(m[1],3)
    if m[1]>.3:E.append(f'zona quemada en blanco: {m[1]:.0%} en {m[0]:.1f} s')
    elif m[1]>.14:A.append(f'mucho blanco ({m[1]:.0%}) en {m[0]:.1f} s')
    dif=[float(cv2.absdiff(cv2.resize(a[1],(108,192)),cv2.resize(b[1],(108,192))).mean()) for a,b in zip(F,F[1:])];D['movimiento']=round(float(np.median(dif)),1)
    if D['movimiento']<2:A.append('muy poco movimiento entre planos')
    # cabezas: posición proyectada que deja el motor por fotograma
    cort={}
    for f in sorted(glob.glob(V+'_0?.info.json')):
        for t,k,act in json.load(open(f))['info']:
            for a in act:
                x,y0,y1=a[1][0],a[1][1],a[2][1];r=(y1-y0)/2*16/9
                if y1-y0<.42 and (x+r*.55<0 or x-r*.55>1 or x-r<-.3*r-.02 or x+r>1.02+.3*r or y0<-.04):cort.setdefault(k,[0,t])[0]+=1
    for k,(z,t) in cort.items():
        if z>8:A.append(f'plano {k+1}: una cabeza queda fuera de cuadro ({z} fotogramas desde {t:.1f} s)')
    if J.get('sub'):
        for b in J['sub']:
            if b['b']-b['a']<.16:A.append('subtítulo demasiado corto: '+' '.join(w[0] for w in b['w']))
    if asr and J.get('T'):
        sys.path[:0]=[AQ];import voz2,soundfile as sf;corre('ffmpeg','-nostdin','-y','-v','error','-i',mp4,'-vn','-ac','1','-ar','16000',V+'.qa.wav');x,sr=sf.read(V+'.qa.wav',dtype='float32');os.remove(V+'.qa.wav');R=[]
        for a,b,f in J['T']:
            if f and b-a>.45:
                _,o,k=voz2.alinea(f,x[max(0,int(a*sr)):int((b+.12)*sr)],sr,a,b);R.append(k)
                if k<.6:A.append(f'con música se entiende poco ({k}): «{f}» → «{o}»')
        D['claridad_voz']=round(float(np.mean(R)),3) if R else None
        if R and np.mean(R)<.72:E.append(f'la voz no se entiende sobre la música (claridad {np.mean(R):.2f})')
    # parecido con videos anteriores
    B=os.path.join(AQ,'huellas.json');H=json.load(open(B)) if os.path.exists(B) else {};mi=[huella(im) for _,im in F[::3]]
    for k,l in H.items():
        if k==V:continue
        r=np.mean([min(sum(a!=b for a,b in zip(x,y)) for y in l)<28 for x in mi])
        if r>.5:E.append(f'se parece demasiado a {k} ({r:.0%} de los planos)')
        elif r>.3:A.append(f'comparte aire con {k} ({r:.0%})')
    if not E:H[V]=mi;json.dump(H,open(B,'w'))
    t=[cv2.resize(im,(180,320),interpolation=cv2.INTER_AREA) for _,im in F][:36];t+=[np.zeros_like(t[0])]*(-len(t)%12);cv2.imwrite(f'revision_{V}.jpg',np.vstack([np.hstack(t[i:i+12]) for i in range(0,len(t),12)]),[1,86])
    return dict(errores=E,avisos=A,datos=D,nota=max(0,100-25*len(E)-4*len(A)))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--sin-asr'];r=revisa(a[0],a[1],'--sin-asr' not in sys.argv);json.dump(r,open(f'calidad_{a[0]}.json','w'),ensure_ascii=False,indent=1);print(json.dumps(r,ensure_ascii=False,indent=1));sys.exit(bool(r['errores']))
