#!/usr/bin/env python3
"""Studio 2.0 · Escultura de la mano derecha (campo de distancias → malla). Dedos hacia -z, dorso hacia +y, pulgar hacia -x.
Escribe mano_malla.json: vértices, caras, dedo y posición a lo largo del dedo de cada vértice. Medidas en proporción humana."""
import numpy as np,json,base64
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
H=.0125
DED={ # nudillo, giro lateral, [falanges], [radios en nudillo, 2.ª, 3.ª, punta]
'indice':((-.30,.045,-.27),-.12,(.40,.245,.185),(.112,.096,.084,.066)),'medio':((-.095,.075,-.33),-.02,(.445,.285,.195),(.115,.099,.086,.068)),
'anular':((.108,.06,-.29),.09,(.41,.265,.19),(.110,.094,.082,.064)),'menique':((.285,.02,-.19),.23,(.325,.19,.17),(.096,.080,.070,.055)),'pulgar':((-.40,-.06,.16),-.62,(.33,.25,.02),(.135,.112,.1,.084))}
x=np.arange(-1.0,.78,H,'f4');y=np.arange(-.36,.36,H,'f4');z=np.arange(-1.42,1.5,H,'f4');X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cono(a,b,ra,rb,ey=1.):
    a,b=np.array(a),np.array(b);d=b-a;l=d@d;px,py,pz=X-a[0],Y-a[1],Z-a[2];t=np.clip((px*d[0]+py*d[1]+pz*d[2])/l,0,1);return np.sqrt((px-t*d[0])**2+((py-t*d[1])/ey)**2+(pz-t*d[2])**2)-(ra+(rb-ra)*t)
def elip(c,r):
    q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (q-1)*min(r)
def eje(ry):return np.array([np.sin(ry),0,-np.cos(ry)])
# palma: metacarpianos fundidos + eminencias
S=None
for n in('indice','medio','anular','menique'):
    m,ry,_,r=DED[n];c=(m[0]*.52,-.01,.5);q=cono(c,(m[0],m[1]-.035,m[2]+.03),.15,r[0]*1.12,.86);S=q if S is None else smin(S,q,.13)
S=smin(S,elip((-.25,-.10,.2),(.2,.13,.33)),.12);S=smin(S,elip((.24,-.085,.22),(.14,.12,.34)),.12);S=smin(S,elip((0,-.07,-.12),(.36,.085,.16)),.09)
S=smin(S,cono((0,-.005,.5),(0,0,.82),.225,.205,.74),.15);S=smin(S,cono((0,0,.8),(0,0,1.7),.205,.27,.86),.1)
S=np.maximum(S,-elip((.0,-.27,.12),(.13,.13,.3))+0)if False else S
# tendones apenas marcados y nudillos
for n in('indice','medio','anular','menique'):
    m,ry,_,r=DED[n];S=smin(S,cono((m[0]*.42,.105,.42),(m[0],m[1]+r[0]*.72,m[2]+.06),.02,.026),.055);S=smin(S,elip((m[0],m[1]+.022,m[2]),(r[0]*.92,r[0]*1.0,r[0]*1.05)),.05)
F=[]
for n,(m,ry,L,R) in DED.items():
    u=eje(ry);p=[np.array(m)];
    for l in L:p.append(p[-1]+u*l)
    tip=p[3]-u*R[3]*.55
    lx=np.array([np.cos(ry),0,np.sin(ry)]);ex=(X-m[0])*lx[0]+(Z-m[2])*lx[2];s=(X-m[0])*u[0]+(Z-m[2])*u[2];ey=Y-m[1]
    q=cono(p[0],p[1],R[0],R[1]*.97,.95);q=smin(q,cono(p[1],p[2],R[1]*.98,R[2]*.96,.93),.03)
    if n!='pulgar':q=smin(q,cono(p[2],tip,R[2]*.97,R[3],.9),.03);q=smin(q,elip(p[2]+(tip-p[2])*.62-np.array([0,.018,0]),(R[3]*1.12,R[3]*.92,L[2]*.52)),.03);J=[(L[0],R[1]),(L[0]+L[1],R[2])]
    else:q=smin(q,elip(p[1]+u*.15-np.array([0,.012,0]),(.112,.088,.17)),.05);J=[(L[0],R[1])]
    for sj,rj in J: # articulación: engrosamiento, arrugas del dorso y pliegue de la palma
        q=smin(q,elip(m+u*sj+np.array([0,.006,0]),(rj*1.02,rj*.95,rj*.9)),.03)
        do=np.clip(ey/rj,0,1)**1.5;ds=s-sj;q=q+.0075*do*np.exp(-(ds/(rj*.52))**2)*(np.cos(ds*2*np.pi/.043)*.5+.5);q=q+.011*np.clip(-ey/rj,0,1)*np.exp(-((ds)/.014)**2)
    F.append((n,q,ex,s,ey));S=smin(S,q,.05 if n!='pulgar' else .09)
S=gaussian_filter(S,.6);V,C,N,_=marching_cubes(S,0,spacing=(H,H,H));V+=np.array([x[0],y[0],z[0]])
S=None
# pertenencia: a qué dedo sigue cada vértice (suave en la membrana entre dedos)
K=list(DED);d=np.zeros((len(V),5));s=np.zeros((len(V),5))
for i,n in enumerate(K):
    m,ry,L,R=DED[n];u=eje(ry);w=V-np.array(m);s[:,i]=w@u;t=np.clip(s[:,i],0,sum(L));d[:,i]=np.linalg.norm(w-np.outer(t,u),axis=1)/R[0]
g=np.exp(-((d-d.min(1,keepdims=True))/.22));g/=g.sum(1,keepdims=True)
print(len(V),'vértices',len(C),'caras',V.min(0),V.max(0))
b=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode()
json.dump(dict(n=len(V),v=b(np.round(V*16000),'<i2'),c=b(C[:,::-1] if False else C,'<u4'),g=b(np.round(g*255),'u1'),dedos={n:dict(m=m,ry=ry,L=L,R=R) for n,(m,ry,L,R) in DED.items()}),open('mano_malla.json','w'))
