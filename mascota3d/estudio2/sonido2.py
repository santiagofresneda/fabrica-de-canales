#!/usr/bin/env python3
"""Studio 2.0 · Mezcla en 5 capas (48 kHz): voz, música, ambiente, efectos físicos y efectos narrativos.  sonido2.py <video> → mezcla_<video>.wav
En cada plano del storyboard: "sfx":[["paso",t,vol?,arg?],…] y en la raíz: "musica":[[plano,"curiosidad"],…], "ambiente":[[plano,"cocina"],…]"""
import sys,json,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
sr=48000;rg=np.random.RandomState(5);T=lambda d:np.arange(int(d*sr))/sr;s2=lambda f,t:np.sin(2*np.pi*f*t);R=lambda t:rg.randn(len(t))
def fil(x,a=None,b=None):
    if a and b:q=butter(2,[a/(sr/2),b/(sr/2)],'band',output='sos')
    elif a:q=butter(2,a/(sr/2),'high',output='sos')
    else:q=butter(2,b/(sr/2),'low',output='sos')
    return sosfilt(q,x)
def suma(d,x,t,g=1):
    i=int(t*sr)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(d)-i)];d[i:i+len(x)]+=x*g
def eco(x,m=.25,d=.9):
    n=int(d*sr);ir=rg.randn(n)*np.exp(-np.arange(n)/sr*6/d);ir=fil(ir,300,6500);ir/=np.sqrt((ir**2).sum());y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n));y[:len(x)]+=0;return np.concatenate([x,np.zeros(n)])*(1-m*.4)+y*m
def nota(f,d,q=(1,.5,.25,.12),c=5,b=.0):t=T(d);return sum(a*s2(f*(k+1)*(1+b*k*k),t)*np.exp(-t*c*(1+.6*k)) for k,a in enumerate(q))*np.minimum(1,t/.004)
marimba=lambda f,d=.7:nota(f,d,(1,.02,.03,.28),6)+.3*fil(R(T(d)),900,3000)*np.exp(-T(d)*90)
campana=lambda f,d=1.8:sum(a*s2(f*k,T(d))*np.exp(-T(d)*q) for k,a,q in((1,1,2.5),(2.01,.5,4),(2.76,.35,5),(5.4,.15,9)))
E={}
def fx(f):E[f.__name__]=f;return f
@fx
def paso(a=1):t=T(.13);return fil(R(t),260,2400)*np.exp(-t*55)*.8+.9*s2(88+rg.rand()*14,t)*np.exp(-t*42)
@fx
def golpe(a=1):t=T(.4);return np.sin(2*np.pi*(52*t+70*(1-np.exp(-t*30))/30))*np.exp(-t*11)*1.4+fil(R(t),180,2600)*np.exp(-t*48)
@fx
def pop(a=1):t=T(.16);return s2((420+900*np.minimum(1,t/.05))*a,t)*np.exp(-t*28)
@fx
def fiu(a=1):d=.42*a;t=T(d);return fil(R(t),600,5200)*np.sin(np.pi*t/d)**2
@fx
def subida(a=1):d=.9*a;t=T(d);return (fil(R(t),900,7000)*(t/d)**2.4+.25*np.sin(2*np.pi*(240*t+380*t*t/d))*(t/d)**2)*np.minimum(1,(d-t)/.02)
@fx
def mordida(a=1):t=T(.34);x=fil(R(t),900,6500)*np.exp(-t*20)*1.1;[suma(x,fil(R(T(.03)),1500,9000)*np.exp(-T(.03)*130),.03+.04*i+rg.rand()*.015,.9) for i in range(5)];return x+.5*s2(130,t)*np.exp(-t*30)
@fx
def masticar(a=1):
    x=np.zeros(int(1.2*sr));[suma(x,fil(R(T(.14)),300,2600)*np.sin(np.pi*T(.14)/.14)**2,.05+.27*i,.5) for i in range(4)];return x
@fx
def hielo(a=1):
    x=np.zeros(int(1.3*sr))
    for i in range(34):q=T(.35);suma(x,s2(2300+rg.rand()*4600,q)*np.exp(-q*26),rg.rand()**.7*.75,.15)
    t=T(.6);suma(x,fil(R(t),2800,11000)*np.exp(-t*7),0,.22);return x
@fx
def latido(a=1):
    x=np.zeros(int(.6*sr));[suma(x,s2(58-6*i,T(.2))*np.sin(np.pi*T(.2)/.2)**2*1.3,.18*i,1-.3*i) for i in range(2)];return x
@fx
def zumbido(a=1):t=T(1.2*a);return fil(np.sign(s2(110+14*s2(7,t),t))*.4+R(t)*.12,200,1700)*np.sin(np.pi*t/t[-1])
@fx
def chispa(a=1):t=T(.5);return fil(R(t)*(rg.rand(len(t))>.982)*6,1400,10000)*np.exp(-t*4)
@fx
def boing(a=1):t=T(.6);return s2(180+60*np.sin(2*np.pi*11*t)*np.exp(-t*4)+80*t,t)*np.exp(-t*6)
@fx
def error(a=1):x=np.zeros(int(.8*sr));[suma(x,fil(np.sign(s2(f,T(.26)))*np.exp(-T(.26)*5),150,2000),i*.2,.5) for i,f in enumerate((233,185))];return x
@fx
def brillo(a=1):
    x=np.zeros(int(1.7*sr));[suma(x,campana(f*a,1.2),i*.055,.35) for i,f in enumerate((784,988,1175,1568))];return x
@fx
def suspenso(a=1):t=T(1.6*a);return (s2(73.4,t)+.6*s2(77.8,t)+.3*fil(R(t),100,500))*np.maximum(0,np.sin(np.pi*t/t[-1]))**.7*.7
@fx
def tela(a=1):t=T(.3);return fil(R(t),1200,6500)*np.sin(np.pi*t/.3)**2*.6
@fx
def puerta(a=1):t=T(.7);x=fil(np.sign(s2(95+60*t+9*s2(6,t),t)),300,1600)*np.sin(np.pi*t/.7)*.35;suma(x,golpe(),.5,.5);return x
@fx
def agua(a=1):
    x=np.zeros(int(1.3*sr))
    for i in range(16):q=T(.1);suma(x,s2(500+900*rg.rand()+2600*q,q)*np.exp(-q*36),rg.rand(),.35)
    return x+fil(R(T(1.3)),500,3500)*.12*np.sin(np.pi*T(1.3)/1.3)
@fx
def cristal(a=1):return campana(1900*a,.9)*.7
@fx
def tic(a=1):t=T(.05);return s2(1900,t)*np.exp(-t*90)
@fx
def teclas(a=1):
    x=np.zeros(int(.9*sr));[suma(x,fil(R(T(.03)),1200,6000)*np.exp(-T(.03)*140),.02+i*.1+rg.rand()*.03,.6) for i in range(8)];return x
@fx
def risa(a=1):
    x=np.zeros(int(.9*sr));[suma(x,fil(np.sign(s2(300+60*(i%2)-14*i,T(.1))),400,2200)*np.sin(np.pi*T(.1)/.1),i*.14,.35) for i in range(5)];return x
@fx
def ahporeso(a=1):
    """identidad sonora del canal: tres notas que suben y una campana (el momento «Ah, por eso»)"""
    x=np.zeros(int(2.1*sr));[suma(x,marimba(f),t,.8) for f,t in((523.25,0),(659.25,.11),(987.77,.24))];suma(x,campana(1318.5,1.7),.38,.28);suma(x,campana(1975.5,1.4),.40,.1);return eco(x,.22,.8)
# --- música original por emoción: acordes + pulso + bajo + percusión suave ---
AC={'curiosidad':(104,[[0,4,7,11],[9,12,16,19],[5,9,12,16],[7,11,14,17]],262),'ciencia':(100,[[0,3,7,10],[8,12,15,19],[3,7,10,14],[10,14,17,20]],247),'misterio':(84,[[0,3,7,11],[1,5,8,12],[0,3,7,10],[-1,3,6,9]],220),'comedia':(122,[[0,4,7,9],[2,5,9,12],[7,11,14,17],[0,4,7,12]],294),'suspenso':(92,[[0,3,6,10],[0,3,7,10],[1,4,8,11],[0,3,6,9]],208),'descubrimiento':(108,[[0,4,7,11],[7,11,14,18],[9,12,16,21],[5,9,12,16]],277),'sorpresa':(116,[[0,4,7,10],[5,9,12,15],[2,6,9,12],[7,11,14,17]],262),'aventura':(118,[[0,3,7,12],[8,12,15,20],[3,7,10,15],[10,14,17,22]],233)}
def musica(m,d,sem=0):
    bpm,A,f0=AC[m];r=np.random.RandomState(sem+len(m));f0*=2**(r.randint(-2,3)/12);b=60/bpm;x=np.zeros(int((d+2)*sr));H=lambda s:f0*2**(s/12);n=int(d/b)+1;gu=[r.permutation(4) for _ in range(4)];os=m in('misterio','suspenso')
    for i in range(n):
        c=A[(i//4)%4];t=i*b
        if i%4==0:
            q=T(4*b+.4);pad=sum(s2(H(s)/2*(1+.0015*k),q)+.4*s2(H(s)*(1-.001*k),q) for k,s in enumerate(c))*np.minimum(1,q/.35)*np.minimum(1,(q[-1]-q)/.4);suma(x,fil(pad,b=1400),t,.05)
        if i%2==0 or m in('comedia','aventura'):q=T(b*1.1);suma(x,(s2(H(c[0]-12)/2*(2 if m=='comedia' and i%2 else 1),q)+.3*s2(H(c[0]-12),q))*np.exp(-q*4)*np.minimum(1,q/.01),t,.32)
        g=gu[(i//4)%4]
        for h in(0,.5):
            if os and(h or i%2):continue
            if r.rand()<.82:suma(x,marimba(H(c[g[(i*2+int(h*2))%4]]+(12 if r.rand()<.3 else 0)),.6),t+h*b,.13 if h else .17)
        if not os:
            q=T(.06);suma(x,fil(R(q),6500)*np.exp(-q*70),t+b/2,.07)
            if i%2:q=T(.12);suma(x,fil(R(q),1200,5200)*np.exp(-q*34),t,.09)
            else:q=T(.18);suma(x,np.sin(2*np.pi*(48*q+4*(1-np.exp(-q*30))))*np.exp(-q*14),t,.3)
    return x[:int(d*sr)]
def ambiente(n,d):
    t=T(d);m=.6+.4*np.sin(2*np.pi*.13*t)
    if n in('cocina','habitacion','sala','oficina'):x=fil(R(t),b=240)*.5+fil(R(t),2000,6000)*.03;x+=.02*s2(100,t) if n!='habitacion' else 0
    elif n in('heladeria','restaurante','supermercado'):x=sum(fil(R(t),f*.8,f*1.25)*(.6+.4*np.sin(2*np.pi*(1.3+i*.7)*t+i)) for i,f in enumerate((420,800,1300)))*.5+fil(R(t),b=200)*.4
    elif n in('calle','ciudad'):x=fil(R(t),b=300)*m+.25*fil(R(t),500,1500)
    elif n in('parque','bosque'):
        x=fil(R(t),400,2600)*.25*m
        for i in range(int(d*1.4)):q=T(.16);suma(x,np.sin(2*np.pi*((2600+rg.rand()*1800)*q+np.sin(q*90)*2.5))*np.sin(np.pi*q/.16)**2,rg.rand()*d,.16)
    elif n in('laboratorio','hospital'):x=fil(R(t),b=300)*.4+.03*s2(120,t)+.02*s2(240,t);[suma(x,s2(1050,T(.07))*np.sin(np.pi*T(.07)/.07),i,.05) for i in np.arange(.6,d,1.7)]
    elif n=='cuerpo':x=fil(R(t),b=170)*1.1*m;[suma(x,latido(),i,.5) for i in np.arange(.2,d,.86)]
    elif n in('viento','frio'):x=fil(R(t),300,1300)*m*.7
    elif n in('agua','playa'):x=fil(R(t),300,3200)*(.5+.5*np.sin(2*np.pi*.16*t))**2*.6
    else:x=fil(R(t),b=250)*.4
    return x*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.15)
def main(V):
    J=json.load(open(V+'.json'));sb=json.load(open(V+'.sb.json'));D=J['dur'];N=int(D*sr);B=[a for a,*_ in J['T']]+[D];v=np.zeros(N);mu=np.zeros(N);am=np.zeros(N);ef=np.zeros(N)
    a,q=sf.read(V+'.wav');a=resample_poly(a,sr//np.gcd(sr,q),q//np.gcd(sr,q))
    if not J.get('maestro'):a=fil(a,75);a=a+.22*fil(a,2600,5200)-.12*fil(a,220,420);e=np.sqrt(np.maximum(1e-9,fil(a*a,b=18)));a*=np.minimum(1.6,(.11/np.maximum(e,.03))**.38)   # la voz nueva ya viene masterizada
    suma(v,a,0,1/np.abs(a).max()*.82)
    def tramos(L):
        for i,(p,n) in enumerate(L):yield n,B[p],B[L[i+1][0]] if i+1<len(L) else D
    for i,(n,x,y) in enumerate(tramos(sb.get('musica',[[0,'curiosidad']]))):
        if n=='silencio':continue
        m=musica(n,y-x+.25,sb.get('semilla',1)+i);k=np.minimum(1,np.arange(len(m))/(.12*sr))*np.minimum(1,np.arange(len(m))[::-1]/(.25*sr));suma(mu,m*k,x)
    for n,x,y in tramos(sb.get('ambiente',[[0,'sala']])):suma(am,ambiente(n,y-x+.1),x)
    ev=[]
    for i,P in enumerate(sb['planos']):
        for s in P.get('sfx',[]):
            n,t=s[0],s[1];g=s[2] if len(s)>2 else 1;ar=s[3] if len(s)>3 else 1
            if n not in E:raise SystemExit('No existe el sonido '+n+'. Hay: '+', '.join(E))
            x=E[n](ar);suma(ef,x/max(1e-6,np.abs(x).max()),B[i]+t,g*.42);ev.append((n,round(B[i]+t,2)))
    nv=np.sqrt(np.maximum(0,fil(v*v,b=5)));nv/=max(1e-6,np.percentile(nv,95));du=1-.62*np.clip(nv*1.3,0,1)   # la voz baja la música
    r=lambda x:np.sqrt((x**2).mean())+1e-9;mu*=.052/r(mu)*du;am*=.0085/r(am);ef*=1-.25*np.clip(nv,0,1)
    x=v+mu+am+ef;x=np.tanh(x*1.05)/1.05
    if not np.isfinite(x).all():raise SystemExit('el sonido tiene valores inválidos: revisa el último efecto agregado')
    sf.write(f'mezcla_{V}.wav',np.stack([x,x],1)*.92,sr,subtype='PCM_24');print('mezcla',V,'efectos',len(ev))
if __name__=='__main__':main(sys.argv[1])
