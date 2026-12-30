#!/usr/bin/env python3
"""Studio 2.0 · Render.  corto2.py <video> hoja [t…] [--perfil preview|produccion|cine]   |   corto2.py <video> v <k> <n>   |   corto2.py <video> foto <t>
Compila el JS, renderiza en Chrome y aplica el acabado (bloom, color, viñeta, frío, subtítulos por palabra)."""
import sys,base64,json,time,subprocess,re,os,glob,numpy as np,cv2
from playwright.sync_api import sync_playwright
AQ=os.path.dirname(os.path.abspath(__file__));RZ=os.path.dirname(AQ)
sys.path[:0]=[AQ];from subt2 import Subt
PER={'preview':dict(W=540,H=960,sombra=1024,sombraRadio=3,dof=.4,jpg=.88,esc=1),'produccion':dict(W=1080,H=1920,sombra=2048,sombraRadio=5,dof=.5,jpg=.95,esc=1),'cine':dict(W=1620,H=2880,sombra=3072,sombraRadio=6,dof=.45,jpg=.95,esc=1.5)}
a=sys.argv[1:];perf='produccion'
if '--perfil' in a:i=a.index('--perfil');perf=a[i+1];del a[i:i+2]
V,modo=a[:2];a=a[2:]
if modo=='hoja' and perf=='produccion':perf='preview'
P=PER[perf];W,H=P['W'],P['H'];J=json.load(open(f'{V}.json'));DUR=J['dur'];FPS=int(os.environ.get('FPS',30))
OW,OH=(1080,1920) if perf!='preview' else (540,960)
def lut(f):return np.array([np.clip(f(i/255),0,1)*255 for i in range(256)],np.uint8)
S=lambda x,k:x+k*(x-.5)*(1-abs(2*x-1))*1.0
GR={'calido':(lambda x:S(x,.16)*.965,lambda x:S(x,.18),lambda x:S(x,.18)*1.02+.004),'vivo':(lambda x:S(x,.2)*1.005,lambda x:S(x,.2)*1.005,lambda x:S(x,.2)*1.01),'frio':(lambda x:S(x,.16)*1.04+.012,lambda x:S(x,.16),lambda x:S(x,.18)*.97),'hielo':(lambda x:S(x,.14)*1.05+.02,lambda x:S(x,.14)*1.01+.006,lambda x:S(x,.16)*.955),'limpio':(lambda x:S(x,.15),lambda x:S(x,.15),lambda x:S(x,.15)),'contraste':(lambda x:S(x,.3)*.98,lambda x:S(x,.3)*.985,lambda x:S(x,.28)*1.02)}
GR={k:np.stack([lut(f) for f in v],1).reshape(1,256,3) for k,v in GR.items()}
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32);R2=((xx/OW-.5)/.72)**2+((yy/OH-.47)/.78)**2;VI=np.clip(R2-.22,0,1)**1.3
nz=np.random.RandomState(4);BR=[nz.randint(0,2**31) for _ in range(9)]
# escarcha de borde para los momentos de frío (se dibuja una vez)
def borde():
    m=np.zeros((OH//2,OW//2),np.float32);r=np.random.RandomState(8)
    for _ in range(210):
        s=r.randint(4);h,w=m.shape;x,y=[(r.randint(w),0),(r.randint(w),h-1),(0,r.randint(h)),(w-1,r.randint(h))][s];an=[1.57,-1.57,0,3.14][s]+r.uniform(-.9,.9)
        for _ in range(3):
            l=r.uniform(14,80)*w/540*2;x2,y2=int(x+np.cos(an)*l),int(y+np.sin(an)*l);cv2.line(m,(int(x),int(y)),(x2,y2),float(r.uniform(.25,1)),1,cv2.LINE_AA)
            for q in(.35,.6,.8):
                px,py=x+(x2-x)*q,y+(y2-y)*q
                for sg in(-1,1):cv2.line(m,(int(px),int(py)),(int(px+np.cos(an+sg*1.05)*l*.22),int(py+np.sin(an+sg*1.05)*l*.22)),float(r.uniform(.2,.8)),1,cv2.LINE_AA)
            an+=r.uniform(-.5,.5);x,y=x2,y2
    m=cv2.resize(m,(OW,OH),interpolation=cv2.INTER_CUBIC);return np.clip(.62*m+1.5*cv2.GaussianBlur(m,(0,0),OW/120),0,1)[...,None]
ESC=None
def acabado(im,po):
    global ESC
    if im.shape[1]!=OW:im=cv2.resize(im,(OW,OH),interpolation=cv2.INTER_AREA)
    b=po.get('bloom',.35)
    if b>0:
        p=cv2.resize(im,(OW//6,OH//6),interpolation=cv2.INTER_AREA).astype(np.float32);l=p.max(2,keepdims=True);p*=np.clip((l-205)/50,0,1)
        g=cv2.GaussianBlur(p,(0,0),OW/300)+.6*cv2.GaussianBlur(p,(0,0),OW/90);im=cv2.add(im,np.clip(cv2.resize(g,(OW,OH))*b,0,255).astype(np.uint8))
    im=cv2.LUT(im,GR.get(po.get('g','limpio')))
    hv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);hv[...,1]=cv2.multiply(hv[...,1],1.09);im=cv2.cvtColor(hv,cv2.COLOR_HSV2BGR)
    f=im.astype(np.float32);v=po.get('vineta',.28);f*=(1-v*VI)[...,None]
    c=po.get('frio',0)
    if c>0:
        if ESC is None:ESC=borde()
        f=f*(1-.16*c*np.array([-.5,.15,1],np.float32));e=ESC*np.clip((VI[...,None]*3.4)*c,0,1);f=f*(1-e*.85)+np.array([255,250,238],np.float32)*e*.85
    k=po.get('calor',0)
    if k>0:f+=np.array([0,16,52],np.float32)*k*(.35+VI[...,None])
    d=po.get('destello',0)
    if d>.01:f=f*(1-d)+255*d
    w=po.get('velo',0)
    if w>0:f*=1-w
    return np.clip(f,0,255).astype(np.uint8)
def compila():
    s=f'{V}.js';o=f'{V}.b.js';dep=glob.glob(AQ+'/*.js')+[s,f'{V}.json']+glob.glob(f'{V}.sb.json')
    if os.path.exists(o) and all(os.path.getmtime(o)>os.path.getmtime(d) for d in dep if not d.endswith('.b.js')):return
    subprocess.run([RZ+'/node_modules/.bin/esbuild',s,'--bundle','--minify',f'--outfile={o}.tmp','--log-level=warning'],check=True);os.replace(o+'.tmp',o)
def hdris(js):
    n=set(re.findall(r"[\"']?hdri[\"']?\s*:\s*\[([^\]]*)\]",open(V+'.js').read()));L=sorted({x.strip(" '\"") for q in n for x in q.split(',')} - {''});r={}
    for k in L:r[k]=re.search(r"'(data:[^']+)'",open(f'{RZ}/node_modules/@pmndrs/assets/hdri/{k}.exr.js').read()).group(1)
    return r
def main(ts,out):
    compila();js=open(V+'.js').read();SB=Subt(J,OW,OH)
    fs={os.path.basename(p)[:-4]:'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode() for p in glob.glob(RZ+'/estudio/fondos/*.jpg') if f"X.fondo('{os.path.basename(p)[:-4]}'" in js}
    Q=dict(P,hdri=hdris(js));info=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking'])
        g=b.new_page();err=[];g.on('pageerror',lambda e:(err.append(str(e)),print('ERR',str(e)[:900])));g.on('console',lambda m:(err.append(m.text),print('CONSOLA',m.text[:600])) if m.type=='error' else None)
        g.set_content('<body></body>');g.add_script_tag(path=V+'.b.js');g.evaluate('([w,h,f,e,q])=>iniciar(w,h,f,e,q)',[W,H,fs,J['env'],Q])
        for t in ts:
            r=g.evaluate('t=>fotograma(t)',t);im=cv2.imdecode(np.frombuffer(base64.b64decode(r['img'].split(',')[1]),np.uint8),1);im=acabado(im,r['post']);info.append([round(t,3),r['plano'],r['act']]);out(im if modo=='foto' else SB.pinta(im,t))
        if err:open(f'{V}.err','a').write('\n'.join(err[:5])+'\n')
    return info
if __name__=='__main__':
    if modo=='hoja':
        ims=[];ts=[float(x) for x in a] or [q for x,y,*_ in J['T'] for q in(x+.12*(y-x),x+.5*(y-x),x+.88*(y-x))];t0=time.time();main(ts,lambda i:ims.append(cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA)));print('s/fotograma',round((time.time()-t0)/len(ts),2))
        n=9 if len(ims)>10 else len(ims);ims+=[np.zeros_like(ims[0])]*(-len(ims)%n);cv2.imwrite(f'hoja_{V}.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]),[1,88])
    elif modo=='foto':
        for i,t in enumerate(a):main([float(t)],lambda im:cv2.imwrite(f'foto_{V}_{t}.jpg',im,[1,95]))
    else:
        k,n=int(a[0]),int(a[1]);N=int(DUR*FPS);x,y=N*k//n,N*(k+1)//n;o=f'{V}_{k:02d}.mp4'
        if os.path.exists(o):sys.exit(0)   # trozo ya hecho: permite retomar un render interrumpido
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {OW}x{OH} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 tmp_{o}',shell=True,stdin=subprocess.PIPE)
        t0=time.time();inf=main([i/FPS for i in range(x,y)],lambda im:p.stdin.write(im.tobytes()));p.stdin.close()
        if p.wait()==0:json.dump({'seg':round(time.time()-t0,1),'n':y-x,'info':inf},open(f'{V}_{k:02d}.info.json','w'));os.replace('tmp_'+o,o)
