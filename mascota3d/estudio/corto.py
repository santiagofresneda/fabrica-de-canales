# Uso: corto.py <video> hoja t1 t2… | corto.py <video> v <k> <n>
import sys,base64,json,time,subprocess,re,os,glob,numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path[:0]=[os.environ.get('REPO','/home/claude/fabrica-de-canales')+'/scripts','.']
import cv2,motor3d as M
from textos import C
V,modo=sys.argv[1:3];J=json.load(open(f'{V}.json'));DUR=J['dur'];FPS=30
HZ=V.startswith('largo');W,H=((960,540) if modo=='hoja' else (1920,1080)) if HZ else ((540,960) if modo=='hoja' else (1080,1920));M.formato(not HZ);ESC=(W/1920*1.0 if HZ else W/1080);YS=.885 if HZ else .775;TW=(480,270) if HZ else (270,480);M.W,M.H=W,H
CAP=[]
for k,((a,b,f),c) in enumerate(zip(J['T'],C[V])):
    q=c.split('|');n=[len(re.sub(r'[*]','',x))+3+(4*sum(ch.isdigit() for ch in x)) for x in q];s=sum(n);t=a
    fin=J['T'][k+1][0]-.04 if k+1<len(J['T']) else DUR
    for i,(x,m) in enumerate(zip(q,n)): e=t+(b-a)*m/s;CAP.append((t,fin if i==len(q)-1 else e,x));t=e
def cap(im,t):
    if modo=='foto':return im  # fotograma limpio para miniaturas
    for a,b,s in CAP:
        if a<=t<b:
            q=min(1,(t-a)/.14);sc=(.74+.26*M.back(q))*ESC;fo=M.fnt(76 if HZ else 92);ls=[];cur=[]
            for w in s.split(' '):
                if cur and fo.getlength(' '.join(cur+[w]).replace('*',''))>(1500 if HZ else 900):ls.append(cur);cur=[w]
                else:cur.append(w)
            ls.append(cur)
            for j,l in enumerate(ls):
                ws=[fo.getlength(w.replace('*','')) for w in l];tot=sum(ws)+26*(len(ws)-1);x=-tot/2
                for w,wd in zip(l,ws):M.blit(im,M.texto(w.replace('*',''),76 if HZ else 92,M.AM if '*' in w else M.BL),W/2+(x+wd/2)*sc,H*YS+(j-(len(ls)-1)/2)*(88 if HZ else 112)*sc,sc);x+=wd+26
    return im
FON=('alcoba pueblo papal palacio campamento roma trigal costa londres medico iglesia estudio templo romanoche estocolmo').split()
JS=open(V+'.js').read();BIB="'./escenas.js'" in JS
usa=lambda n:(BIB and n in FON) or f"X.fondo('{n}'" in JS
def main(ts,out):
    fs={os.path.basename(p)[:-4]:'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode() for p in glob.glob(('fondosh' if HZ else 'fondos')+'/*.jpg') if usa(os.path.basename(p)[:-4])}
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking'])
        g=b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.on('console',lambda m:print(m.text[:300]) if m.type=='error' else None)
        g.set_content('<body></body>');g.add_script_tag(path=V+'.b.js');g.evaluate('([w,h,f,e])=>iniciar(w,h,f,e)',[W,H,fs,J['env']])
        for t in ts:out(cap(cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('t=>fotograma(t)',t).split(',')[1]),np.uint8),1),t))
if modo=='hoja':
    ims=[];ts=[float(x) for x in sys.argv[3:]] or [q for a,b,_ in J['T'] for q in (a+.35*(b-a),a+.85*(b-a))]
    t0=time.time();main(ts,lambda a:ims.append(cv2.resize(a,TW,interpolation=cv2.INTER_AREA)));print('s/fotograma',(time.time()-t0)/len(ts))
    n=(5 if HZ else 9) if len(ims)>8 else len(ims);ims+=[np.zeros_like(ims[0])]*(-len(ims)%n)
    cv2.imwrite(f'hoja_{V}.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]),[1,88])
elif modo=='foto':main([float(sys.argv[3])],lambda a:cv2.imwrite(f'foto_{V}.jpg',a,[1,95]))
else:
    k,n=int(sys.argv[3]),int(sys.argv[4]);N=int(DUR*FPS);a,b=N*k//n,N*(k+1)//n;o=f'{V}_{k:02d}.mp4'
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p tmp_{o}',shell=True,stdin=subprocess.PIPE)
    main([i/FPS for i in range(a,b)],lambda im:p.stdin.write(im.tobytes()));p.stdin.close()
    if p.wait()==0:os.replace('tmp_'+o,o)
