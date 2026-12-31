#!/usr/bin/env python3
"""Miniatura vertical 1080x1920 para Shorts.  miniatura2.py <foto.jpg> "LINEA 1" "*LINEA 2" <salida.jpg>
La foto limpia (sin subtítulos) sale de: corto2.py <video> foto <segundo>. El * pone la línea en amarillo.
Texto entre y=1200 y 1610: se ve completo aunque YouTube recorte al centro en 4:5."""
import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
G='/usr/share/fonts/truetype/google-fonts/'
def fuente(t):
    for n in('Poppins-Black.ttf','Poppins-ExtraBold.ttf','Poppins-Bold.ttf'):
        try:return ImageFont.truetype(G+n,t)
        except OSError:pass
    raise SystemExit('Falta la fuente Poppins')
def hacer(foto,l1,l2,sal):
    im=Image.open(foto).convert('RGB');assert im.size==(1080,1920),'La foto debe ser 1080x1920'
    s=Image.new('L',(1,1920));[s.putpixel((0,y),int(max(0,min(1,(y-1020)/330))*165)) for y in range(1920)]
    im.paste((8,8,14),(0,0),s.resize((1080,1920)))
    y=1610;cap=Image.new('RGBA',im.size);som=Image.new('RGBA',im.size)
    for l in(l2,l1):
        if not l:continue
        c=(255,214,40) if l[0]=='*' else (255,255,255);l=l.lstrip('*');t=230
        while fuente(t).getlength(l)>940:t-=4
        f=fuente(t);x0,a,x1,b=f.getbbox(l);p=(540-(x0+x1)/2,y-b)
        ImageDraw.Draw(som).text((p[0],p[1]+10),l,font=f,fill=(0,0,0,235),stroke_width=16,stroke_fill=(0,0,0,235))
        ImageDraw.Draw(cap).text(p,l,font=f,fill=c,stroke_width=9,stroke_fill=(12,12,18));y-=(b-a)+46
    im=im.convert('RGBA');im.alpha_composite(som.filter(ImageFilter.GaussianBlur(12)));im.alpha_composite(cap);im.convert('RGB').save(sal,quality=93)
if __name__=='__main__':hacer(*sys.argv[1:5])
