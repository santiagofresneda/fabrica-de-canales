import sys, math, cv2, numpy as np
from PIL import Image
from personajes import W,H,subtitulo,explosion,humo,temblor,ease,fondo_zoom,a_bgr
FPS=30; DUR=9.4
bg=Image.open("calle.jpg").convert("RGB").resize((1920,1920),Image.LANCZOS)
A=cv2.imread("poseA.png",cv2.IMREAD_UNCHANGED); B=cv2.imread("poseB.png",cv2.IMREAD_UNCHANGED)
SUSTO=Image.open("susto.jpg").convert("RGB").resize((1080,1890),Image.LANCZOS)
CAPS=[(0,1.4,"Una noche de 1868"),(1.4,2.9,"un policía de Londres"),(2.9,4.3,"encendió algo"),
      (4.3,5.9,"que nadie había visto jamás"),(5.9,7.0,"Y semanas después…"),(7.0,9.4,"le explotó en la cara")]
def gelatina(spr,t,amp,lean=0.0,sx=1.0,sy=1.0):
    """Deforma el sprite como animación: balanceo desde los pies, respiración, squash/stretch."""
    h,w=spr.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    k=(1-yy/h)**1.6                                   # arriba se mueve más que los pies
    dx=(amp*math.sin(t*2*math.pi*0.9)+lean)*k*w*0.06
    resp=1+0.012*math.sin(t*2*math.pi*0.45)            # respiración
    mx=(xx-w/2)/sx+w/2-dx; my=h-(h-yy)/(sy*resp)
    return cv2.remap(spr,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def poner(fr,spr,cx,pies,alto):
    s=alto/spr.shape[0]; spr=cv2.resize(spr,(int(spr.shape[1]*s),int(alto)),interpolation=cv2.INTER_AREA)
    rgba=Image.fromarray(cv2.cvtColor(spr,cv2.COLOR_BGRA2RGBA))
    sh=Image.new("RGBA",(int(rgba.width*1.1),int(alto*.08)),(0,0,0,0))
    from PIL import ImageDraw,ImageFilter
    ImageDraw.Draw(sh).ellipse([0,0,sh.width,sh.height],fill=(0,0,0,130)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    fr.alpha_composite(sh,(int(cx-sh.width/2),int(pies-sh.height/2)))
    fr.alpha_composite(rgba,(int(cx-rgba.width/2),int(pies-alto)))
def luz(fr,cx,cy,r,al):
    from PIL import ImageDraw,ImageFilter
    g=Image.new("RGBA",(int(r*3),int(r*3)),(0,0,0,0)); ImageDraw.Draw(g).ellipse([r*.5,r*.5,r*2.5,r*2.5],fill=(255,190,80,int(al)))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*.3)),(int(cx-r*1.5),int(cy-r*1.5)))
def frame(t):
    if t<3.0:      # entra caminando: saltitos, inclinación hacia adelante, cámara acercándose
        p=t/3; fr=fondo_zoom(bg,1.0+.08*p,960,1000)
        x=W*(1.05-.55*ease(p)); paso=abs(math.sin(t*7)); camina=p<.95
        spr=gelatina(A,t,.15,lean=(-.5 if camina else 0),sy=1+.03*paso*camina,sx=1-.02*paso*camina)
        poner(fr,spr,x,H*.88-38*paso*camina,1050)
    elif t<6.0:    # cambia de pose con un "pop" y señala la luz
        p=(t-3)/3; fr=fondo_zoom(bg,1.3+.06*p,900,1120,blur=True)
        q=min(1,(t-3)/.25); pop=1+.12*math.sin(q*math.pi)*(1-q*.4)
        luz(fr,W*.72,H*.16,380*ease(min(1,p*2)),210)
        spr=gelatina(B,t,.35,sx=1/pop**.5,sy=pop)
        poner(fr,spr,W*.5,H*.95,1380)
    else:          # plano del susto: imagen generada + sacudida, zoom, explosión y humo
        p=(t-6)/3.4; dx,dy=temblor(t,22) if t>7.4 else (0,0)
        z=1.05+.12*ease(p); im=SUSTO.resize((int(1080*z),int(1890*z)))
        fr=Image.new("RGBA",(W,H),(0,0,0,255)); fr.paste(im,(int((W-im.width)/2+dx),int((H-im.height)/2+dy)))
        if 7.4<t<7.9: explosion(fr,W*.6,H*.25,(t-7.4)/.5,"¡BUM!")
        if t>7.9: humo(fr,W*.5,H*.22,min(1,(t-7.9)/1.2))
    for s,e,c in CAPS:
        if s<=t<e: subtitulo(fr,c,y=.80)
    return fr
if len(sys.argv)>1:
    ts=[.4,1.5,2.8,3.1,4.2,5.5,6.5,7.6,8.8]; th=[frame(t).convert("RGB").resize((360,640)) for t in ts]
    s=Image.new("RGB",(3240,640)); [s.paste(im,(i*360,0)) for i,im in enumerate(th)]; s.save("hoja2.jpg",quality=85)
else:
    vw=cv2.VideoWriter("video2.mp4",cv2.VideoWriter_fourcc(*"mp4v"),FPS,(W,H))
    for i in range(int(DUR*FPS)): vw.write(a_bgr(frame(i/FPS)))
    vw.release()
