#!/usr/bin/env python3
"""portada.py <clave> <salida.jpg> → compone la portada 1080x1920: fondo de color con luz, titular grande detrás del personaje, personaje recortado, efectos.
Cada portada es una entrada de P: capa (escena de portadas.js), colores, titular, posición y efecto propio."""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1920;Q=os.path.dirname(os.path.abspath(__file__));FT=next(p for p in(Q+'/fuentes/Poppins-Black.ttf','/home/claude/fuentes/Poppins-Black.ttf','/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf') if os.path.exists(p))
hx=c=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def fondo(c1,c2,cx=.5,cy=.5,rayos=14,fr=.10,giro=.1):
    d=np.hypot((X-cx*W)/W,(Y-cy*H)/W);k=np.clip(d/1.05,0,1)**.9;a,b=np.array(hx(c1),np.float32),np.array(hx(c2),np.float32);im=a*(1-k[...,None])+b*k[...,None]
    if rayos:
        an=np.arctan2(Y-cy*H,X-cx*W)+giro;s=np.clip(np.sin(an*rayos)*6,-1,1)*.5+.5;im+=(255-im)*(s*fr*np.clip(d*2,0,1))[...,None]
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert('RGBA')
def motas(im,col,n=46,s=3,mx=26,al=150):
    r=np.random.RandomState(s);c=Image.new('RGBA',(W,H));d=ImageDraw.Draw(c)
    for _ in range(n):
        x,y,q=r.randint(0,W),r.randint(0,H),r.randint(4,mx);d.ellipse([x-q,y-q,x+q,y+q],fill=hx(col)+(int(al*r.rand()),))
    im.alpha_composite(c.filter(ImageFilter.GaussianBlur(5)))
def texto(lin,ancho,cols=('#ffffff','#ffd21f'),ext='#1a1030',rot=-4,tope=330,sep=44):
    """Titular con relieve: extrusión oscura, borde y degradado. Devuelve una capa recortada."""
    c=Image.new('RGBA',(1500,1300));y=80
    for i,l in enumerate(lin):
        t=tope
        while ImageFont.truetype(FT,t).getlength(l)>ancho:t-=3
        f=ImageFont.truetype(FT,t);b=f.getbbox(l);x=750-(b[0]+b[2])/2;yy=y-b[1]
        e=ImageDraw.Draw(c)
        for k in range(20,0,-1):e.text((x+k*.55,yy+k),l,font=f,fill=hx(ext),stroke_width=13,stroke_fill=hx(ext))
        e.text((x,yy),l,font=f,fill=hx(ext),stroke_width=13,stroke_fill=hx(ext))
        m=Image.new('L',c.size);ImageDraw.Draw(m).text((x,yy),l,font=f,fill=255);h=b[3]-b[1];a=np.array(hx(cols[min(i,len(cols)-1)]),np.float32)
        g=np.zeros((c.size[1],1,3),np.float32);v=np.clip((np.arange(c.size[1])-y)/h,0,1)[:,None,None];g[:]=a*(1-.07*v)+(255-a)*(.30*(1-v)**2);c.paste(Image.fromarray(np.repeat(np.clip(g,0,255),c.size[0],1).astype(np.uint8)),(0,0),m);y+=h+int(sep)
    c=c.rotate(rot,Image.BICUBIC,expand=True);return c.crop(c.getbbox())
def pon(im,capa,cx,y,sombra=True):
    x=int(cx-capa.width/2)
    if sombra:
        s=Image.new('RGBA',(W,H));s.paste((0,0,0,150),(x,y+16),capa.split()[3].point(lambda v:int(v*.6)));im.alpha_composite(s.filter(ImageFilter.GaussianBlur(20)))
    c=Image.new('RGBA',(W,H));c.paste(capa,(x,y),capa);im.alpha_composite(c)
def sujeto(n,esc=1,dx=0,dy=0,sat=1.22,con=1.08):
    s=Image.open(f'{Q}/capas/{n}.png').convert('RGBA');a=s.split()[3];r=ImageEnhance.Contrast(ImageEnhance.Color(s.convert('RGB')).enhance(sat)).enhance(con);r.putalpha(a)
    r=r.resize((int(W*esc),int(H*esc)),Image.LANCZOS);c=Image.new('RGBA',(W,H));c.paste(r,(int((W-r.width)/2+dx),int(dy)),r);return c
def aura(im,s,col,r=46,al=1.0,borde=5):
    a=s.split()[3];g=a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*al)));c=Image.new('RGBA',(W,H),hx(col)+(0,));c.putalpha(g);im.alpha_composite(c)
    if borde:
        b=a.filter(ImageFilter.MaxFilter(borde*2+1)).filter(ImageFilter.GaussianBlur(1.2));c=Image.new('RGBA',(W,H),(255,255,255,0));c.putalpha(b);im.alpha_composite(c)
def suma(im,capa):
    a=np.asarray(im.convert('RGB')).astype(np.float32);b=np.asarray(capa.convert('RGBA')).astype(np.float32);o=255-(255-a)*(255-b[...,:3]*b[...,3:]/255)/255;return Image.fromarray(np.clip(o,0,255).astype(np.uint8)).convert('RGBA')
def vineta(im,k=.30):
    d=np.clip(np.hypot((X-W/2)/W,(Y-H*.5)/H)*1.35-.45,0,1)*k;return Image.fromarray((np.asarray(im.convert('RGB'))*(1-d[...,None])).astype(np.uint8)).convert('RGBA')
def velocidad(im,cx,cy,n=90,col='#ffffff',r0=.62,s=5,al=170):
    r=np.random.RandomState(s);c=Image.new('RGBA',(W,H));d=ImageDraw.Draw(c)
    for _ in range(n):
        a=r.rand()*2*math.pi;q=W*(r0+.35*r.rand());w=.006+.012*r.rand();R=W*1.6;d.polygon([(cx+q*math.cos(a),cy+q*math.sin(a)),(cx+R*math.cos(a-w),cy+R*math.sin(a-w)),(cx+R*math.cos(a+w),cy+R*math.sin(a+w))],fill=hx(col)+(int(al*(.4+.6*r.rand())),))
    im.alpha_composite(c.filter(ImageFilter.GaussianBlur(1.5)))
# ---------- portadas ----------
def dedo():
    im=fondo('#27c4ff','#0a2f9e',.42,.55);motas(im,'#c8f4ff');s=sujeto(0,1,0,60,1.3);pon(im,texto(['NO','PUEDES'],880),540,150);aura(im,s,'#bff1ff',40,.8,4);im.alpha_composite(s);return vineta(im)
def marca(im,x,y,r,col='#ff1f2d'):
    """Círculo dibujado para señalar un detalle pequeño que el ojo podría perderse (usar solo en ese caso)."""
    c=Image.new('RGBA',(W*2,H*2));d=ImageDraw.Draw(c);x,y,r=x*2,y*2,r*2
    d.ellipse([x-r-12,y-r*.93-12,x+r+12,y+r*.93+12],outline=(255,255,255,255),width=64);d.ellipse([x-r,y-r*.93,x+r,y+r*.93],outline=hx(col)+(255,),width=40)
    c=c.resize((W,H),Image.LANCZOS);s=Image.new('RGBA',(W,H),(0,0,0,0));s.putalpha(c.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.45)));im.alpha_composite(s);im.alpha_composite(c);return im
def boli():
    im=fondo('#ffd23a','#f0480f',.5,.62);motas(im,'#fff3b8');s=sujeto(1,1,0,130);pon(im,texto(['¿PARA QUÉ?'],985,('#ffffff',),'#5a1404'),540,290);aura(im,s,'#fff2a8',44,.8,4);im.alpha_composite(s);return marca(vineta(im),825,1408,118)
def punto():
    im=fondo('#b04bff','#25106e',.5,.55);motas(im,'#ff9df2');pon(im,texto(['BÓRRAME'],960,('#ffd21f',),tope=360),540,250);s=sujeto(2,1.04,-40,120);a=np.asarray(s).copy();N=30;r=np.random.RandomState(4);sal=a.copy();cap=np.zeros_like(a)
    for y in range(0,H,N):
        for x in range(0,W,N):
            q=(x-560+.10*(y-900))/430
            if q<=0 or a[y:y+N,x:x+N,3].max()==0:continue
            if r.rand()<q*1.5:
                sal[y:y+N,x:x+N,3]=0
                if r.rand()<1.05-q*.55:
                    k=N-int(q*14*r.rand());X2=int(x+q*260*r.rand());Y2=int(y+(r.rand()-.62)*q*300)
                    if 0<=X2<W-k and 0<=Y2<H-k:
                        b=a[y:y+k,x:x+k].copy()
                        if b.shape[:2]==(k,k):b[...,3]=(b[...,3]*(1-.45*q*r.rand())).clip(0,255);m=b[...,3:]>0;cap[Y2:Y2+k,X2:X2+k]=np.where(m,b,cap[Y2:Y2+k,X2:X2+k])
    s2=Image.fromarray(sal);cc=Image.fromarray(cap);aura(im,s2,'#ff9df2',40,.7,0);im.alpha_composite(s2);g=cc.filter(ImageFilter.GaussianBlur(14));im=suma(im,g);im.alpha_composite(cc);return vineta(im)
def rosca():
    im=fondo('#ff7a3c','#a3123f',.5,.5);motas(im,'#ffe08a',80);s=sujeto(3,1,0,215);pon(im,texto(['¡NO','MUERDAS!'],930,ext='#4a0a22',tope=300,sep=34),540,140);aura(im,s,'#ffd9a0',42,.75,4);im.alpha_composite(s);return vineta(im)
def pasos():
    im=fondo('#2fe0b8','#064a5c',.5,.5);motas(im,'#d8fff4');s=sujeto(4,.93,0,300);pon(im,texto(['¿QUIÉN','LO DIJO?'],860,ext='#04323c',sep=36),540,150);aura(im,s,'#d8fff4',42,.8,4);im.alpha_composite(s);return vineta(im)
def miedo():
    im=fondo('#bfeaff','#1766d8',.5,.62,0);r=np.random.RandomState(8);c=Image.new('RGBA',(W,H));d=ImageDraw.Draw(c);cx,cy=540,1250
    for k in range(230):
        a=r.rand()*2*math.pi;q=90+1150*r.rand()**.8;w=16+q*.12*(.6+r.rand());x,y=cx+q*math.cos(a),cy+q*math.sin(a);g=r.randint(95,200);f=1.0-.10;tx,ty=cx+(x-cx)*f,cy+(y-cy)*f
        d.polygon([(tx-w*f/2,ty-w*f/2),(tx+w*f/2,ty-w*f/2),(x+w/2,y+w/2),(x-w/2,y+w/2)],fill=(g-50,g-30,g,255));d.rectangle([x-w/2,y-w/2,x+w/2,y+w/2],fill=(min(255,g+20),min(255,g+34),min(255,g+52),255))
    im=Image.blend(im,Image.alpha_composite(im,c.filter(ImageFilter.GaussianBlur(3))),.80);velocidad(im,540,1050);s=sujeto(5,1.18,0,170);pon(im,texto(['31','METROS'],860,('#ffd21f','#ffffff'),'#0a2458',sep=36),540,120);aura(im,s,'#ffffff',46,.8,4);im.alpha_composite(s);return vineta(im)
def regreso():
    a=fondo('#5f8dff','#1a2368',.25,.55,0);b=fondo('#ffc93a','#f2600c',.75,.55);m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon([(620,0),(W,0),(W,H),(460,H)],fill=255);im=Image.composite(b,a,m);motas(im,'#ffffff',40);ImageDraw.Draw(im).line([(620,-10),(460,H+10)],fill=(255,255,255,255),width=14)
    pon(im,texto(['IDA'],400,('#ffffff',),'#121a4c'),275,350);pon(im,texto(['VUELTA'],430,('#ffffff',),'#7a2a02',4),812,375);s=sujeto(6,1.03,4,190);aura(im,s,'#ffffff',36,.55,4);im.alpha_composite(s);return vineta(im)
def burbuja():
    im=fondo('#a6ec3f','#0a6b45',.5,.55);motas(im,'#f2ffd0');s=sujeto(7,1,0,225);pon(im,texto(['MAL','INVENTO'],930,ext='#0b3a24',tope=300,sep=34),540,115);aura(im,s,'#eaffc0',42,.8,4);im.alpha_composite(s);return vineta(im)
def voz():
    im=fondo('#ff6fb5','#7a0f55',.5,.55);motas(im,'#ffd9ee');s=sujeto(8,1,0,262);pon(im,texto(['¿ESE','SOY YO?'],860,ext='#430a30',tope=290,sep=30),540,110);aura(im,s,'#ffd9ee',42,.8,4);im.alpha_composite(s);return vineta(im)
if __name__=='__main__':
    k,o=sys.argv[1:3];globals()[k]().convert('RGB').save(o,quality=94)
