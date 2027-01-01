"""Pausas con intención: ajusta SOLO los silencios entre frases según la partitura. La voz no se toca.
pausa(x,sr,guion) con marcas {0.45} en el guion = segundos de silencio en ese punto."""
import re,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import oido,personaje as P
def plan(g):
    """→ [(letras antes de la marca, segundos)] y guion limpio"""
    o=[];n=0;s=''
    for a,b in re.findall(r'([^{]*)(?:\{([\d.]+)\})?',g):
        s+=a;n+=sum(c.isalpha() for c in a)
        if b:o.append((n,float(b)))
    return o,re.sub(r'\s+',' ',s).strip()
def pausa(x,sr,g,respiro=14,ver=False):
    M,s=plan(g);L,o=oido.oye(x,sr);tot=sum(c.isalpha() for c in s);Z=[z for z in P.zonas(x,sr) if z[0]>0 and z[1]<len(x)-int(.03*sr)]
    usados={};k=len(L)/tot
    for n,seg in M:
        i=min(len(L)-1,int(round(n*k)));t0=L[max(0,i-1)][1];t1=L[i][1];c=[(abs((a+b)/2/sr-(t0+t1)/2),a,b) for a,b,_,_ in Z]
        if c and min(c)[0]<.45 and min(c)[1] not in usados:usados[min(c)[1]]=seg
        elif ver:print('  sin silencio en letra',n)
    y=[];p=0
    for a,b,m,r in Z:
        s=x[a:b].copy();h=int(.025*sr)
        if r and len(s)>3*h:
            g_=10**(-max(0,min(respiro,m+48))/20);w=np.full(len(s),g_);w[:h]=np.linspace(1,g_,h);w[-h:]=np.linspace(g_,1,h);s=s*w
        q=int(usados.get(a,min(len(s)/sr,.16))*sr)
        if len(s)>q+200:
            u=q//2;f=min(480,u//2);c=s[:u+f].copy();d=s[-(q-u):].copy();r1=np.linspace(0,1,f);c[-f:]=c[-f:]*(1-r1)+d[:f]*r1 if f else c[-f:];s=np.concatenate([c,d[f:]])
        elif q>len(s):
            u=len(s)//2;piso=s[max(0,u-240):u+240];rel=np.random.RandomState(0).randn(q-len(s))*float(np.std(piso))*.7;s=np.concatenate([s[:u],rel,s[u:]])
        y+=[x[p:a],s];p=b
    y.append(x[p:]);return np.concatenate(y).astype('float32')
