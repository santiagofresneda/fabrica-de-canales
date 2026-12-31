#!/usr/bin/env python3
"""portada_render.py [n…] → capas/<n>.png (personaje con transparencia real). Renderiza cada escena sobre negro y sobre blanco y despeja el alfa."""
import sys,base64,os
N=[int(x) for x in sys.argv[1:]] or list(range(7));sys.argv=['x','portadas','foto','0','--perfil',os.environ.get('PERFIL','produccion')]
import corto2 as C,numpy as np,cv2;from playwright.sync_api import sync_playwright
os.makedirs('capas',exist_ok=True);C.compila();js=open('portadas.js').read();Q=dict(C.P,hdri=C.hdris(js),jpg=1.0)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking'])
    g=b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('console',lambda m:print('CONSOLA',m.text[:500]) if m.type=='error' else None)
    g.set_content('<body></body>');g.add_script_tag(path='portadas.b.js');g.evaluate('([w,h,f,e,q])=>iniciar(w,h,f,e,q)',[C.W,C.H,{},[0]*300,Q])
    for n in N:
        im=[]
        for c in('#000000','#ffffff'):
            r=g.evaluate('([t,c])=>{window.BG=c;return fotograma(t)}',[n+.5,c]);im.append(cv2.imdecode(np.frombuffer(base64.b64decode(r['img'].split(',')[1]),np.uint8),1).astype(np.float32))
        a=1-np.clip((im[1]-im[0]).mean(2)/255,0,1);a=np.where(a<.02,0,np.where(a>.985,1,a));f=np.clip(im[0]/np.maximum(a,1e-3)[...,None],0,255)
        cv2.imwrite(f'capas/{n}.png',np.dstack([f,a*255]).astype(np.uint8));print(n,'ok',round(float(a.mean()),2),flush=True)
