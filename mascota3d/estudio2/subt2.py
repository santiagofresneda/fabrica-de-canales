"""Studio 2.0 · Subtítulos: máximo 2 líneas, aparecen palabra por palabra con el tiempo real de la voz y resaltan la clave.
J['sub']=[{'a':ini,'b':fin,'w':[[texto,ini,fin,clave,efecto],…]},…]  (lo crea voz2.py). Efectos: frio, rapido, crece, chico."""
import os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
def fuente(t):
    for p in ('/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf','/usr/share/fonts/truetype/google-fonts/Poppins-Black.ttf','/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p):return ImageFont.truetype(p,t)
def ease(x):x=min(1,max(0,x));return 1+2.2*(x-1)**3+1.2*(x-1)**2
class Subt:
    Y=.755
    def __init__(s,J,W,H):s.W,s.H,s.k=W,H,W/1080;s.L=J.get('sub',[]);s.c={}
    def pal(s,t,color,tam):
        q=(t,color,tam)
        if q in s.c:return s.c[q]
        f=fuente(int(tam*s.k));m=int(26*s.k);w=int(f.getlength(t))+2*m;h=int(tam*s.k*1.5)+2*m;st=int(11*s.k)
        som=Image.new('L',(w,h),0);ImageDraw.Draw(som).text((m,m+int(9*s.k)),t,font=f,fill=190,stroke_width=st+int(3*s.k));som=cv2.GaussianBlur(np.array(som),(0,0),max(.8,8*s.k))
        im=Image.new('RGBA',(w,h),(0,0,0,0));ImageDraw.Draw(im).text((m,m),t,font=f,fill=color+(255,),stroke_width=st,stroke_fill=(18,12,16,255));a=np.array(im).astype(np.float32)
        al=a[...,3:]/255;sa=(som.astype(np.float32)/255*.55)[...,None];A=al+sa*(1-al);rgb=a[...,2::-1]*al/np.maximum(A,1e-4);s.c[q]=(rgb,A,f.getlength(t));return s.c[q]
    def pega(s,im,rgb,A,cx,cy,e,op=1,rot=0):
        h,w=A.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,e);nw,nh=int(w*e)+4,int(h*e)+4;M[0,2]+=nw/2-w/2;M[1,2]+=nh/2-h/2
        c=cv2.warpAffine(rgb*A,M,(nw,nh),flags=cv2.INTER_AREA if e<1 else cv2.INTER_LINEAR);a=cv2.warpAffine(A,M,(nw,nh));a=(a if a.ndim==3 else a[...,None])*op;c*=op
        x0,y0=int(cx-nw/2),int(cy-nh/2);x1,y1=max(0,x0),max(0,y0);x2,y2=min(s.W,x0+nw),min(s.H,y0+nh)
        if x2<=x1 or y2<=y1:return
        z=im[y1:y2,x1:x2];im[y1:y2,x1:x2]=np.clip(z*(1-a[y1-y0:y2-y0,x1-x0:x2-x0])+c[y1-y0:y2-y0,x1-x0:x2-x0],0,255).astype(np.uint8)
    def pinta(s,im,t):
        for b in s.L:
            if not b['a']-.02<=t<b['b']:continue
            ws=b['w'];tam=96;f=fuente(int(tam*s.k));sp=.31*tam*s.k;mx=.84*s.W
            def parte(f):
                ls=[[]];an=0
                for w in ws:
                    l=f.getlength(w[0])
                    if ls[-1] and an+sp+l>mx:ls.append([]);an=0
                    an+=l+(sp if ls[-1] else 0);ls[-1].append(w)
                return ls
            ls=parte(f)
            while len(ls)>2 or any(f.getlength(w[0])>mx for w in ws):
                tam-=6;f=fuente(int(tam*s.k));sp=.31*tam*s.k;ls=parte(f)
            sal=min(1,max(0,(b['b']-t)/.07));y0=s.H*b.get('y',s.Y)-(len(ls)-1)*tam*.6*s.k
            for i,l in enumerate(ls):
                tot=sum(f.getlength(w[0]) for w in l)+sp*(len(l)-1);x=s.W/2-tot/2
                for w in l:
                    tx,a,_,cl=w[:4];ef=w[4] if len(w)>4 else None;lw=f.getlength(tx);u=(t-a+.04)/.16;cx,cy=x+lw/2,y0+i*tam*1.2*s.k;x+=lw+sp
                    if u<=0:continue
                    e=.62+.38*ease(u);rot=0;col=(255,214,40) if cl else (255,255,255)
                    if ef=='frio':col=(150,222,255);cx+=np.sin(t*60)*2.2*s.k
                    elif ef=='rapido':cx-=(1-min(1,u))**2*420*s.k
                    elif ef=='crece':e*=1+.22*min(1,max(0,(t-a)*5))*(1 if t-a<.35 else max(0,1-(t-a-.35)*4))+0
                    elif ef=='chico':e*=.72
                    if cl and not ef:e*=1+.07*np.exp(-max(0,t-a-.1)*7)
                    rgb,A,_=s.pal(tx,col,tam);s.pega(im,rgb,A,cx,cy,e*(.9+.1*sal),min(1,u*1.6)*sal,rot)
            break
        return im
