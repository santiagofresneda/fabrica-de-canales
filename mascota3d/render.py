import sys,base64,io,time,json,numpy as np,soundfile as sf
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0,'../scripts')
import motor3d as M
modo=sys.argv[1]; DUR=12.7; FPS=30; T1=9.95
W,H=(540,960) if modo=='hoja' else (1080,1920); M.formato(True)
f,sr=sf.read('final.wav'); h=sr//30; env=[0]*int(DUR*30+5)
v=[float(np.sqrt(np.mean(f[i:i+h]**2))) for i in range(0,len(f),h)]; mx=np.percentile(v,95)
for i,x in enumerate(v): env[int(T1*30)+i]=min(1,x/mx)
CAP=[(.25,1.2,'Una noche'),(1.2,2.75,'de *1868*'),(2.8,4.02,'un policía de *Londres*'),(4.05,4.75,'encendió *algo*'),(4.95,6.5,'que nadie había visto *jamás*'),(6.75,7.55,'Y semanas después…'),(7.95,9.4,'¡le *explotó* en la cara!'),(9.95,10.5,'Ah…'),(10.5,12.0,'¡por eso ya no son de *gas*!')]
def cap(im,t):
    import cv2
    for a,b,s in CAP:
        if a<=t<b:
            q=min(1,(t-a)/.16); sc=(.72+.28*M.back(q))*W/1080; ls=[]; cur=[]; fo=M.fnt(92)
            for w in s.split(' '):
                if cur and fo.getlength(' '.join(cur+[w]).replace('*',''))>880: ls.append(cur); cur=[w]
                else: cur.append(w)
            ls.append(cur)
            for j,l in enumerate(ls):
                sp=[M.texto(w.replace('*',''),92,M.AM if '*' in w else M.BL) for w in l]; ws=[fo.getlength(w.replace('*','')) for w in l]; tot=sum(ws)+26*(len(ws)-1); x=-tot/2
                for k,(g,wd) in enumerate(zip(sp,ws)): M.blit(im,g,W/2+(x+wd/2)*sc,H*.785+(j-(len(ls)-1)/2)*112*sc,sc); x+=wd+26
    return im
def main(ts,out):
    import cv2
    M.W,M.H=W,H
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking'])
        g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.text[:200]) if m.type=='error' else None)
        g.set_content('<body></body>'); g.add_script_tag(path='semaforo.b.js')
        g.evaluate('([w,h,f,e])=>iniciar(w,h,f,e)',[W,H,'data:image/jpeg;base64,'+base64.b64encode(open('fondo.jpg','rb').read()).decode(),env])
        for t in ts:
            a=cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('t=>fotograma(t)',t).split(',')[1]),np.uint8),1); out(cap(a,t))
if modo=='hoja':
    ims=[]; ts=[float(x) for x in sys.argv[2:]]; t0=time.time(); main(ts,lambda a:ims.append(a[...,::-1])); print((time.time()-t0)/len(ts))
    n=6; s=Image.new('RGB',(330*n,587*((len(ims)+n-1)//n)))
    for i,a in enumerate(ims): s.paste(Image.fromarray(a).resize((330,587)),(i%n*330,i//n*587))
    s.save('hoja.jpg',quality=88)
else:
    import subprocess
    k,n=int(sys.argv[2]),int(sys.argv[3]); N=int(DUR*FPS); a,b=N*k//n,N*(k+1)//n
    p=subprocess.Popen(f'ffmpeg -nostdin -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p parte{k}.mp4'.replace('-nostdin ',''),shell=True,stdin=subprocess.PIPE)
    main([i/FPS for i in range(a,b)],lambda im:p.stdin.write(im.tobytes())); p.stdin.close(); p.wait()
