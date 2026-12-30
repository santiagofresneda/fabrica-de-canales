#!/usr/bin/env python3
"""Studio 2.0 · Pulmones con sus lóbulos (derecho 3, izquierdo 2 con hueco para el corazón). Vista de frente: +z hacia la cámara; el derecho queda a la izquierda de la pantalla."""
import numpy as np,json,base64
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
H=.016;x=np.arange(-.95,.95,H,'f4');y=np.arange(-1.0,.85,H,'f4');z=np.arange(-.5,.5,H,'f4');X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def el(c,r):
    q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (q-1)*min(r)
def pul(s,esc):
    q=smin(el((s*.44,.3,-.02),(.25,.44,.29)),el((s*.5,-.28,-.02),(.36*esc,.6,.37)),.22);q=smin(q,el((s*.45,.05,.0),(.31,.5,.34)),.15)
    q=smax(q,-el((s*.36,-1.12,.03),(.62,.52,.62)),.05)            # base cóncava sobre el diafragma
    return smax(q,-el((s*.02,-.1,.0),(.17,.95,.4)),.07)             # cara interna
D=pul(-1,1.);I=smax(pul(1,.93),-el((.16,-.42,.2),(.24,.36,.34)),.06)
def fis(q,p,n,w=.017,d=.05):
    n=np.array(n,float);n/=np.linalg.norm(n);h=np.abs((X-p[0])*n[0]+(Y-p[1])*n[1]+(Z-p[2])*n[2]+.02*np.sin(X*9));return q+d*np.exp(-(h/w)**2)
D=fis(D,(-.5,-.12,.0),(.12,1,.55));D=np.where(Y>-.16,fis(D,(-.5,.12,.0),(.05,1,-.05)),D);I=fis(I,(.5,-.02,0),(-.2,1,.6))
S=np.minimum(D,I);S=S+.0035*np.sin(X*41)*np.sin(Y*37)*np.sin(Z*39);S=gaussian_filter(S,.7)
V,C,N,_=marching_cubes(S,0,spacing=(H,H,H));V+=np.array([x[0],y[0],z[0]]);b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
json.dump(dict(n=len(V),v=b(np.round(V*16000),'<i2'),c=b(C,'<u4')),open('pulmones_malla.json','w'));print(len(V),len(C))
