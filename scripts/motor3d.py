# Motor de escenas 3D generadas: imagen viva (cámara, respiración, profundidad falsa), sprites con gelatina, partículas y rótulos.
# Un video = lista de planos por frase. Sirve en horizontal y vertical con las mismas imágenes cuadradas (1344x1344, personaje centrado).
# Uso (en la carpeta del video, con tiempos.json y las imágenes en ../img/): PYTHONPATH=$CARPETA/scripts python3 v.py hoja 0 40   -> hoja de contacto
#   python3 v.py 0 2 &  python3 v.py 1 2 ; wait ; python3 $CARPETA/scripts/audio3d.py "Salida.mp4". Ejemplo de v.py: references/ejemplo_short_3d.py
import cv2, json, math, functools, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30
B="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
AM=(255,214,40); BL=(255,255,255); RO=(255,70,70); VE=(60,225,140); CY=(90,215,255)
W=H=0; VERT=False; IMG='../img/'
def formato(v):
    global W,H,VERT; VERT=v; W,H=(1080,1920) if v else (1920,1080)
def e(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def back(x):
    x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def fnt(s): return _f(int(s))
@functools.lru_cache(64)
def _f(s): return ImageFont.truetype(B,s)
@functools.lru_cache(5)
def foto(n):
    im=cv2.imread(IMG+n.rstrip('~')+'.jpg'); im=im[:,::-1].copy() if n[-1]=='~' else im; im=cv2.resize(im,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
@functools.lru_cache(8)
def spr(n): return cv2.imread(IMG+n+'.png',-1)
@functools.lru_cache(1)
def malla(): 
    y,x=np.mgrid[0:H:4,0:W:4].astype(np.float32); return x,y
def bgra(p): return cv2.cvtColor(np.array(p),cv2.COLOR_RGBA2BGRA)
def blit(fr,l,cx,cy,s=1,a=1,rot=0):
    if s<=.02 or a<=.02: return
    if rot:
        h,w=l.shape[:2]; d=int(math.hypot(h,w))+2; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=d*s/2-w/2; M[1,2]+=d*s/2-h/2
        l=cv2.warpAffine(l,M,(int(d*s),int(d*s)),flags=cv2.INTER_LINEAR)
    elif abs(s-1)>.004: l=cv2.resize(l,(max(1,int(l.shape[1]*s)),max(1,int(l.shape[0]*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    h,w=l.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    c=l[y0-y:y1-y,x0-x:x1-x]; al=c[...,3:].astype(np.float32)*(a/255); r=fr[y0:y1,x0:x1]
    r[:]=(r*(1-al)+c[...,:3]*al).astype(np.uint8)
@functools.lru_cache(600)
def texto(t,s,col=BL,borde=None,caja=None,maxw=None):
    f=fnt(s); bo=max(3,int(s*.13)) if borde is None else borde; ls=[]
    for p in t.split('\n'):
        cur=''
        for w in p.split(' '):
            if maxw and cur and f.getlength(cur+' '+w)>maxw: ls.append(cur); cur=w
            else: cur=(cur+' '+w).strip()
        ls.append(cur)
    lh=int(s*1.18); w=int(max(f.getlength(l) for l in ls))+bo*2+(int(s*.9) if caja else 8); h=lh*len(ls)+bo*2+int(s*(.55 if caja else .25))
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    if caja: d.rounded_rectangle([0,0,w-1,h-1],radius=int(s*.35),fill=caja); bo=0
    y0=(h-lh*len(ls))/2
    for i,l in enumerate(ls): d.text((w/2,y0+lh*(i+.5)),l,font=f,fill=col,anchor='mm',stroke_width=bo,stroke_fill=(12,12,22))
    return bgra(im)
# ---------- partículas ----------
def particulas(fr,k,t):
    n={'nieve':70,'polvo':45,'hojas':16,'fuego':0,'lluvia':60}.get(k,0); rg=np.random.RandomState(7)
    if k in('nieve','polvo'):
        ov=fr.copy()
        for i in range(n):
            x0,y0,v,r,ph=rg.rand(5); vy=.10+.16*v if k=='nieve' else -.02-.03*v
            x=(x0+.03*math.sin(t*1.3+ph*9)+t*(.02 if k=='nieve' else .008))%1; y=(y0+vy*t)%1
            cv2.circle(ov,(int(x*W),int(y*H)),int((2+5*r)*(1 if k=='nieve' else .7)),(255,250,240) if k=='nieve' else (170,225,255),-1,cv2.LINE_AA)
        cv2.addWeighted(ov,.62,fr,.38,0,fr)
    if k=='paginas':
        for i in range(12):
            x0,y0,v,r,ph=rg.rand(5); q=(t*(.35+.3*v)+ph)%1; an=ph*6.28+q*5; ra=.75*(1-q)
            blit(fr,pagina(),W*(.5+ra*math.cos(an)),H*(.5+ra*math.sin(an)),(.35+1.0*(1-q))*(H/1500),min(1,q*5,(1-q)*4),(t*160*(v-.5)+ph*360)%360)
    if k=='viento':
        ov=fr.copy()
        for i in range(34):
            x0,y0,v,r,ph=rg.rand(5); y=(y0-t*(2.2+v))%1.3-.15; x=int(x0*W)
            cv2.line(ov,(x,int(y*H)),(x,int(y*H+H*(.08+.14*r))),(255,255,255),2+int(3*r),cv2.LINE_AA)
        cv2.addWeighted(ov,.5,fr,.5,0,fr)
    if k=='chispas':
        for i in range(5):
            x0,y0,v,r,ph=rg.rand(5); q=(t*.7+ph)%1; cx,cy=int((.12+.76*x0)*W),int((.08+.28*y0)*H); col=tuple(int(c) for c in rg.randint(120,256,3))
            for j in range(22):
                an=j*6.283/22; ra=H*.12*(1-(1-q)**3)*(.7+.5*rg.rand()); p=(int(cx+ra*math.cos(an)),int(cy+ra*math.sin(an)+60*q*q))
                if q<.85: cv2.circle(fr,p,max(1,int(6*(1-q))),col,-1,cv2.LINE_AA)
@functools.lru_cache(1)
def pagina():
    im=Image.new('RGBA',(230,250),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([4,4,226,246],14,fill=(250,250,245)); d.rounded_rectangle([4,4,226,62],14,fill=(226,60,60))
    for i in range(5):
        for j in range(5): d.rounded_rectangle([24+j*38,82+i*31,48+j*38,102+i*31],4,fill=(170,175,190))
    return bgra(im)
@functools.lru_cache(60)
def hoja(mes,dia,col=(226,60,60)):
    im=Image.new('RGBA',(440,480),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([14,20,436,476],40,fill=(0,0,0,90)); d.rounded_rectangle([6,6,428,464],40,fill=(252,252,248)); d.rounded_rectangle([6,6,428,150],40,fill=col); d.rectangle([6,100,428,150],fill=col)
    d.text((217,76),mes,font=fnt(66 if len(mes)<8 else 54),fill=BL,anchor='mm'); d.text((217,306),dia,font=fnt(210 if len(dia)<3 else 120),fill=(25,25,40),anchor='mm'); return bgra(im)
# ---------- planos ----------
CAB={}  # centro de la cabeza por imagen (fracción) y radio, para que respire y tenga profundidad
def escena(n,t,D,z=(1,1.12),c=((.5,.5),(.5,.5)),cab=(.51,.4,.2),fx=(),sac=0,vivo=1,deco=None):
    im=foto(n)
    if deco: im=deco(im.copy(),t)
    ih,iw=im.shape[:2]; p=e(t/D) if D<3 else t/D; punch=.05*math.exp(-t*9)
    zz=z[0]+(z[1]-z[0])*p+punch; cx=c[0][0]+(c[1][0]-c[0][0])*p; cy=c[0][1]+(c[1][1]-c[0][1])*p
    base=min(iw/W,ih/H)/zz; vw,vh=W*base,H*base
    x0=min(max(cx*iw-vw/2,0),iw-vw); y0=min(max(cy*ih-vh/2,0),ih-vh)
    if sac: x0+=sac*8*math.sin(t*47)*base; y0+=sac*8*math.cos(t*39)*base
    X,Y=malla(); mx=X*base+x0; my=Y*base+y0
    if vivo:
        hx,hy,r=cab[0]*iw,cab[1]*ih,cab[2]*iw; g=np.exp(-(((mx-hx)/(1.25*r))**2+((my-hy)/(1.35*r))**2)**1.5)
        a=vivo*r*.045; dx=a*math.sin(t*2.6); dy=a*.8*math.sin(t*3.7+1); k=.035*p*vivo
        rot=vivo*.028*math.sin(t*2.6+.5)
        ux,uy=mx-hx,my-(hy+r*1.2)
        mx=mx-g*(dx+k*(mx-hx)-rot*uy); my=my-g*(dy+k*(my-hy)+rot*ux)
    mx=cv2.resize(mx,(W,H),interpolation=cv2.INTER_LINEAR); my=cv2.resize(my,(W,H),interpolation=cv2.INTER_LINEAR)
    fr=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    for f in fx: particulas(fr,f,t)
    return fr
def gelatina(s,t,amp,lean=0,sx=1,sy=1):
    h,w=s.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); k=(1-yy/h)**1.6
    dx=(amp*math.sin(t*5.6)+lean)*k*w*.06; r=1+.014*math.sin(t*3)
    return cv2.remap(s,(xx-w/2)/sx+w/2-dx,h-(h-yy)/(sy*r),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
@functools.lru_cache(6)
def desenfocada(n,k): return cv2.GaussianBlur(foto(n),(0,0),k)
def fondo(n,t,D,z=(1.05,1.15),c=((.5,.5),(.5,.5)),blur=0,osc=0,fx=()):
    im=desenfocada(n,blur) if blur else foto(n); ih,iw=im.shape[:2]; p=t/D; zz=z[0]+(z[1]-z[0])*p; b=min(iw/W,ih/H)/zz; vw,vh=W*b,H*b
    cx=c[0][0]+(c[1][0]-c[0][0])*p; cy=c[0][1]+(c[1][1]-c[0][1])*p; x0=min(max(cx*iw-vw/2,0),iw-vw); y0=min(max(cy*ih-vh/2,0),ih-vh)
    M=np.float32([[1/b,0,-x0/b],[0,1/b,-y0/b]]); fr=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if osc: fr=(fr*(1-osc)).astype(np.uint8)
    for f in fx: particulas(fr,f,t)
    return fr
def muneco(fr,n,t,x,pies,alto,amp=.35,entrada='pop',salto=0):
    s=spr(n); sx=sy=1
    if entrada=='pop':
        q=min(1,t/.3); k=back(q); sy=.75+.25*k; sx=1/max(.6,sy)**.5
    s=gelatina(s,t,amp,sx=sx,sy=sy); es=alto/s.shape[0]; dy=-abs(math.sin(t*7))*salto
    sh=np.zeros((60,300,4),np.uint8); cv2.ellipse(sh,(150,30),(130,20),0,0,360,(0,0,0,150),-1); sh=cv2.GaussianBlur(sh,(0,0),7)
    blit(fr,sh,x,pies,s.shape[1]*es*1.0/300); blit(fr,s,x,pies-alto/2+dy,es)
def pop(fr,l,x,y,t,t0=0,s=1,fin=None,rot=0):
    if t<t0: return
    q=(t-t0)/.32; a=min(1,q*2.5)
    if fin and t>fin: a*=max(0,1-(t-fin)/.2)
    blit(fr,l,x,y,s*(.55+.45*back(q))*(1+.012*math.sin(t*4)),a,rot)
def cifra(fr,num,sub,x,y,t,t0=0,col=AM,s=1):
    k=(1.0 if VERT else .92)*s; pop(fr,texto(num,190*k,col),x,y,t,t0)
    if sub: pop(fr,texto(sub,58*k,BL,caja=(12,14,30,215),maxw=560 if not VERT else 820),x,y+(150+(20 if len(sub)>22 else 0))*k,t,t0+.18)
def fuente(fr,txt): 
    l=texto(txt,30 if not VERT else 36,(235,235,240),caja=(0,0,0,130)); blit(fr,l,l.shape[1]/2+30,48 if not VERT else 150,1,.9)
# ---------- subtítulos ----------
def grupos(txt,s,en,n):
    ws=txt.split(' '); gs=[]; cur=[]
    for w in ws:
        cur.append(w)
        if len(' '.join(cur))>=n or (w[-1] in ',:;…?!.' and len(' '.join(cur))>n*.45): gs.append(cur); cur=[]
    if cur:
        if gs and len(' '.join(cur))<5: gs[-1]+=cur
        else: gs.append(cur)
    tot=sum(len(w)+1.5 for w in ws); out=[]; t=s
    for g in gs:
        pal=[]
        for w in g: d=(en-s)*(len(w)+1.5)/tot; pal.append((t,t+d,w)); t+=d
        out.append((pal[0][0],pal[-1][1],pal))
    return out
def subt(fr,gs,t,y,size):
    for i,(a,b,pal) in enumerate(gs):
        sig=gs[i+1][0] if i+1<len(gs) else b+.35
        if a<=t<min(sig,b+.35):
            f=fnt(size); fin=f.getlength(' '); an=[f.getlength(w[2]) for w in pal]; tot=sum(an)+fin*(len(an)-1); k=min(1,W*.9/tot); x=W/2-tot*k/2; q=.9+.1*back(min(1,(t-a)/.15))
            for (s,en,w),v in zip(pal,an):
                blit(fr,texto(w,size,AM if s<=t<en+.02 else BL),x+v*k/2,y,k*q); x+=(v+fin)*k
            return
@functools.lru_cache(1)
def vin():
    y,x=np.mgrid[0:H,0:W]; d=((x/W-.5)**2+(y/H-.5)**2)*1.1; return (1-np.clip(d,0,.42)).astype(np.float32)[...,None]
class Video:
    def __init__(s,vert,planos,suby,subs,subn,cola=.6):
        formato(vert); s.seg=[x for x in json.load(open('tiempos.json')) if 'marker' not in x]; s.y,s.sz=suby,subs
        s.gs=[g for x in s.seg for g in grupos(x['text'],x['start'],x['end'],subn)]
        s.fin=s.seg[-1]['end']+cola; s.pl=[]; ini=0
        idx=sorted(planos); 
        for j,i in enumerate(idx):
            a=0 if j==0 else s.seg[i]['start']-.08; b=s.seg[idx[j+1]]['start']-.08 if j+1<len(idx) else s.fin; L=planos[i]; n=len(L)
            pes=[p[0] if isinstance(p,tuple) else 1 for p in L]; fs=[p[1] if isinstance(p,tuple) else p for p in L]; T=sum(pes); q=a
            for w,f in zip(pes,fs): d=(b-a)*w/T; s.pl.append((q,q+d,f)); q+=d
    def frame(s,t):
        for a,b,f in s.pl:
            if a<=t<b: fr=f(t-a,b-a); break
        else: a,b,f=s.pl[-1]; fr=f(b-a-.01,b-a)
        fr=(fr*vin()).astype(np.uint8) if False else fr
        subt(fr,s.gs,t,H*s.y,s.sz); return fr
    def main(s):
        if sys.argv[1]=='hoja':
            n=int(sys.argv[2]); ts=[]
            for a,b,_ in s.pl: ts.append(a+(b-a)*.75)
            tw=(300,533) if VERT else (480,270); col=8 if VERT else 5; per=int(sys.argv[3]) if len(sys.argv)>3 else 30
            for k in range(0,len(ts),per):
                S=ts[k:k+per]; ro=-(-len(S)//col); sh=np.zeros((ro*tw[1],col*tw[0],3),np.uint8)
                for i,x in enumerate(S):
                    im=cv2.resize(s.frame(x),tw,interpolation=cv2.INTER_AREA); cv2.putText(im,f'{x:.1f}',(4,16),0,.5,(0,255,255),1); r,c=divmod(i,col); sh[r*tw[1]:(r+1)*tw[1],c*tw[0]:(c+1)*tw[0]]=im
                cv2.imwrite(f'hoja{k//per}.jpg',sh,[1,82])
            print(len(ts),'planos',round(s.fin,1),'s; plano medio',round(s.fin/len(ts),2)); return
        part,n=int(sys.argv[1]),int(sys.argv[2]); N=int(s.fin*FPS); a,b=N*part//n,N*(part+1)//n; cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',f'parte{part}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(s.frame(i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('listo',part)

# ---------- atajos para listas de planos ----------
E_=lambda n,**k: (lambda t,D: escena(n,t,D,**k))
F_=lambda n,**k: (lambda t,D: fondo(n,t,D,**k))
def con(base,*ov):
    def f(t,D):
        fr=base(t,D)
        for o in ov: o(fr,t,D)
        return fr
    return f
tx=lambda s,x,y,z=110,col=AM,t0=0,mw=None: (lambda fr,t,D: pop(fr,texto(s,z,col,maxw=mw or W*.88),x,y,t,t0))
cf=lambda n,sub,x,y,t0=0,col=AM,s=1: (lambda fr,t,D: cifra(fr,n,sub,x,y,t,t0,col,s))
fu=lambda s: (lambda fr,t,D: fuente(fr,s))
fecha=lambda mes,dia,x,y,col=(226,60,60),s=.9,t0=0: (lambda fr,t,D: pop(fr,hoja(mes,dia,col),x,y,t,t0,s,rot=-4*math.sin(t*2)))
def conta(ini,fin,x,y,dur=2.6,z=230,col=AM): return lambda fr,t,D: pop(fr,texto(str(int(ini+(fin-ini)*min(1,t/dur))),z,col),x,y,t)
def cron(a,b,x,y,col=BL,dur=.8,z=230):
    def f(fr,t,D): s=a+(b-a)*e(t/dur); pop(fr,texto(f'{int(s//60)}:{int(s%60):02d}',z,col),x,y,t)
    return f
def mu(n,x,pies,alto,amp=.35,salto=0): return lambda fr,t,D: muneco(fr,n,t,x,pies,alto,amp,salto=salto)
def numeros(rapido=True):
    "Dígitos rojos en la pantalla de la muñeca (se dibujan en la imagen fuente)."
    def d(im,t):
        v=np.random.RandomState(int(t*(24 if rapido else 2))).randint(0,10); l=texto(str(v),330,(255,50,40),borde=0); h,w=l.shape[:2]; cx,cy=int(703*1.6),int(628*1.6); x,y=cx-w//2,cy-h//2
        a=l[...,3:]/255.*(.95 if (not rapido or int(t*24)%2) else .45); im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+l[...,:3]*a).astype(np.uint8); return im
    return d
def cae(fr,t,D,y0=-.1,y1=1.15,x=.5,alto=.42,vel=1):
    q=(t/D)**1.6*vel; s=spr('p_cae'); s=gelatina(s,t*3,1.2); blit(fr,s,W*(x+.03*math.sin(t*5)),H*(y0+(y1-y0)*q),H*alto/s.shape[0],1,12*math.sin(t*4))
def flota(fr,t,D,alto=.5,x=.5,y=.45): s=gelatina(spr('p_cae'),t*3,1.4); blit(fr,s,W*x+14*math.sin(t*6),H*y+18*math.sin(t*4.3),H*alto/s.shape[0],1,10*math.sin(t*2.2))
def bici(fr,t,D,x0=-.2,x1=1.2,pies=.8,alto=.5,izq=False,al=1):
    s=spr('p_bici'); s=s[:,::-1] if izq else s; es=H*alto/s.shape[0]; x=(x0+(x1-x0)*t/D); x=1-x if izq else x
    blit(fr,s,W*x,H*pies-H*alto/2-abs(math.sin(t*9))*9,es,al,1.6*math.sin(t*9))
def rect(fr,x0,y0,x1,y1,col,r=18):
    if x1-x0<2*r: x1=x0+2*r
    l=np.zeros((int(y1-y0),int(x1-x0),4),np.uint8); im=Image.new('RGBA',(l.shape[1],l.shape[0]),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([0,0,l.shape[1]-1,l.shape[0]-1],r,fill=col); blit(fr,bgra(im),(x0+x1)/2,(y0+y1)/2)
def barras(a,b,va,vb,ca=(120,140,180,255),cb=AM+(255,),y=.3,eti=''):
    "Dos barras comparadas que crecen."
    def f(fr,t,D):
        x0=W*(.1 if VERT else .2); an=W*(.5 if VERT else .5); k=max(va,vb); hh=92 if VERT else 96; z=52
        rect(fr,W*.05 if VERT else W*.13,H*y-120,W*.95 if VERT else W*.87,H*y+hh*2+150,(12,14,30,225),36)
        for i,(n,v,c) in enumerate(((a,va,ca),(b,vb,cb))):
            yy=H*y-90+i*(hh+88); l=texto(n,z,BL); blit(fr,l,x0+l.shape[1]/2-6,yy+22); rect(fr,x0,yy+60,x0+an*v/k*e((t-.25*i)/.7),yy+60+hh*.8,c)
        if eti: pop(fr,texto(eti,78 if VERT else 110,cb[:3]),x0+an*vb/k+(150 if VERT else 200),H*y+hh+58,t,.8)
    return f
def iguales(x,y,s=.72,a='OTRO',b='LUNES',n=7,paso=.16):
    def f(fr,t,D):
        for i in range(n):
            q=t-paso*i
            if q>0: blit(fr,hoja(a,b,(90,100,120)),x+(i%2*2-1)*8,y+i*16*s/.72-(1-e(q/.2))*300,s,min(1,q*6),(i%3-1)*3)
    return f
