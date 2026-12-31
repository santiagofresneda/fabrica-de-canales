#!/usr/bin/env python3
"""Studio 2.0 · Cabeza humana neutra (nadie en particular) en tres mallas: piel, cráneo y mandíbula. Mira hacia +z, y hacia arriba. → cabeza_malla.json"""
import numpy as np,json,base64
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
H=.0165;x=np.arange(-.84,.84,H,'f4');y=np.arange(-1.55,1.08,H,'f4');z=np.arange(-.95,1.05,H,'f4');X,Y,Z=np.meshgrid(x,y,z,indexing='ij');AX=np.abs(X)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def el(c,r,s=True):
    q=np.sqrt((((AX if s else X)-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (q-1)*min(r)
def co(a,b,ra,rb,e=(1,1,1)):
    a,b=np.array(a,float),np.array(b,float);d=b-a;px,py,pz=AX-a[0],Y-a[1],Z-a[2];t=np.clip((px*d[0]+py*d[1]+pz*d[2])/(d@d),0,1);return np.sqrt(((px-t*d[0])/e[0])**2+((py-t*d[1])/e[1])**2+((pz-t*d[2])/e[2])**2)-(ra+(rb-ra)*t)
# ---- piel ----
S=el((0,.38,-.10),(.58,.60,.74));S=smin(S,el((0,.32,.28),(.47,.48,.42)),.2)
S=smin(S,el((0,-.12,.30),(.43,.50,.36)),.2);S=smin(S,co((.36,-.28,.02),(.06,-.62,.50),.12,.13),.18);S=smin(S,el((0,-.62,.53),(.15,.12,.13)),.1)
S=smin(S,el((.27,-.07,.47),(.16,.12,.13)),.14)                                     # pómulos
S=smin(S,co((0,.12,.60),(0,-.13,.80),.045,.075),.07);S=smin(S,el((.075,-.15,.70),(.055,.05,.07)),.05)   # nariz
S=smin(S,co((.06,.20,.62),(.33,.20,.50),.055,.05),.08)                               # arco de las cejas
S=smax(S,-el((.20,.08,.70),(.13,.085,.12)),.08);S=smin(S,el((.195,.075,.545),(.105,.085,.085)),.025)  # cuenca y párpado
for yy,r in((-.325,.036),(-.395,.042)):S=smin(S,el((0,yy,.655),(.165,r,.07)),.04)   # labios
S=smax(S,-el((0,-.36,.735),(.15,.007,.06)),.02);S=smax(S,-el((0,-.245,.735),(.028,.05,.035)),.03);S=smax(S,-el((0,-.485,.70),(.13,.035,.05)),.06)
S=smin(S,co((0,-.45,-.14),(0,-1.75,-.22),.31,.36),.2);S=smin(S,co((.33,-.25,-.18),(.10,-1.45,.10),.07,.075),.09)
S=smin(S,co((0,-1.42,-.2),(.75,-1.62,-.2),.33,.24),.25)
o=el((.565,.0,-.05),(.065,.215,.135));o=smax(o,-el((.635,.02,-.035),(.05,.14,.08)),.03);o=smin(o,el((.565,.0,.02),(.035,.05,.03)),.03);o=smax(o,-co((.40,-.01,-.03),(.72,-.01,-.03),.032,.036),.02);S=smin(S,o,.045)
# ---- cráneo ----
def craneo():
    K=el((0,.38,-.10),(.52,.54,.68));K=smin(K,el((0,.32,.26),(.41,.42,.36)),.15);K=smin(K,el((0,-.02,.30),(.30,.32,.27)),.12)
    K=smin(K,co((.20,-.03,.50),(.47,-.03,.02),.042,.032),.05);K=smin(K,co((.10,.17,.55),(.33,.15,.44),.045,.05),.05);K=smin(K,co((.33,.15,.42),(.27,-.07,.46),.045,.06),.05)
    K=smin(K,el((0,-.24,.42),(.20,.10,.17)),.07);K=smin(K,co((.42,-.05,-.12),(.40,-.25,-.10),.09,.055),.06)
    K=smax(K,-el((.185,.05,.56),(.115,.10,.20)),.03);n=np.maximum(el((0,-.09,.60),(.075,.12,.16)),-(np.abs(X)-.006));K=smax(K,-n,.02)
    K=smax(K,-el((.44,.10,.24),(.10,.16,.17)),.06);K=smax(K,-el((0,.40,-.10),(.45,.47,.61)),.02)     # hueco del cerebro
    K=smax(K,-co((.38,-.01,-.03),(.72,-.01,-.03),.034,.036),.015)
    for i in range(5):K=smin(K,el((.028+.050*i,-.322,.572-.0115*i*i),(.031,.036,.034)),.02)
    return K
def mandibula():
    m=co((.40,-.08,.02),(.385,-.42,.06),.045,.062,(1,1,1.6));m=smin(m,co((.385,-.42,.08),(.10,-.60,.50),.062,.075,(.8,1.25,1)),.06);m=smin(m,el((0,-.60,.53),(.14,.085,.075)),.06)
    m=smin(m,co((.26,-.44,.33),(.0,-.46,.53),.05,.05),.06)
    for i in range(5):m=smin(m,el((.026+.048*i,-.418,.555-.0115*i*i),(.029,.036,.032)),.02)
    return m
def malla(F,k):
    F=gaussian_filter(F.astype('f4'),k);V,C,N,_=marching_cubes(F,0,spacing=(H,H,H));V+=np.array([x[0],y[0],z[0]]);b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode();print(len(V),len(C));return dict(n=len(V),v=b(np.round(V*16000),'<i2'),c=b(C,'<u4'))
json.dump(dict(piel=malla(S,.9),craneo=malla(craneo(),.55),mandibula=malla(mandibula(),.55)),open('cabeza_malla.json','w'))
