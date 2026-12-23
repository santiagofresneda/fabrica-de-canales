# Uso: sonido_corto.py <video>  → mezcla_<video>.wav (voz + efectos sintetizados + música propia)
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,lfilter,resample_poly
V=sys.argv[1];J=json.load(open(f'{V}.json'));B=[a for a,_,_ in J['T']];D=J['dur'];sr=48000;N=int(D*sr)+sr;rg=np.random.RandomState(5)
v=np.zeros(N);fx=np.zeros(N);mu=np.zeros(N);T=lambda d:np.arange(int(d*sr))/sr;s2=lambda f,t:np.sin(2*np.pi*f*t)
def fil(x,a,b=None):
    c=butter(2,[a/(sr/2),b/(sr/2)],'band') if a and b else butter(2,(b or a)/(sr/2),'low' if b else 'high');return lfilter(*c,x)
def pon(d,x,t,g=1):
    i=int(t*sr)
    if i<0 or i>=len(d):return
    x=x[:len(d)-i];d[i:i+len(x)]+=x*g
R=lambda t:rg.randn(len(t))
def pop():t=T(.16);return s2(420+900*np.minimum(1,t/.05),t)*np.exp(-t*28)
def golpe():t=T(.35);return (np.sin(2*np.pi*(55*t+70*(1-np.exp(-t*30))/30))*np.exp(-t*12)*1.4+fil(R(t),200,2500)*np.exp(-t*50))
def fiu(d=.4):t=T(d);return fil(R(t),700,5000)*np.sin(np.pi*t/d)**2
def papel(d=.5):t=T(d);return fil(R(t),1800,9000)*np.repeat(rg.rand(len(t)//400+1)**3,400)[:len(t)]*np.sin(np.pi*t/d)
def paso():t=T(.12);return fil(R(t),300,2600)*np.exp(-t*55)+.8*s2(95,t)*np.exp(-t*45)
def camp(f=880,d=1.6):t=T(d);return sum(a*s2(f*k,t)*np.exp(-t*q) for k,a,q in((1,1,2.5),(2.01,.5,4),(2.76,.35,5),(5.4,.15,9)))
def brillo(fs=(784,988,1175,1568)):
    o=np.zeros(int(1.5*sr))
    for i,f in enumerate(fs):t=T(1.1);pon(o,s2(f,t)*np.exp(-t*4),i*.06)
    return o
def boing():t=T(.6);return s2(180+60*np.sin(2*np.pi*11*t)*np.exp(-t*4)+80*t,t)*np.exp(-t*6)
def ale(d,f=36):t=T(d);return fil(np.sign(s2(f,t))*(.6+.4*s2(3,t)),120,1500)*np.sin(np.pi*t/d)
def cohete():t=T(.7);return fil(R(t),500,6000)*(t/.7)**.5*np.exp(-t*1.5)+.25*np.sin(2*np.pi*(500*t+900*t*t))*np.exp(-t*2)
def bum(g=1):t=T(1.6);return np.tanh((fil(R(t),0,350)*np.exp(-t*4.5)*3+fil(R(t),900,7000)*np.exp(-t*16)+.35*fil(R(t),3000,9000)*np.exp(-((t-.5)/.3)**2))*1.2)*g
def cris(d=.8):
    o=np.zeros(int((d+.4)*sr))
    for _ in range(26):t=T(.3);pon(o,s2(2400+rg.rand()*4200,t)*np.exp(-t*24),rg.rand()*d,.16)
    return o
def gente(d):t=T(d);x=sum(fil(R(t),f*.8,f*1.25)*(.6+.4*np.sin(2*np.pi*(2+i)*t+i)) for i,f in enumerate((500,900,1400,2100)));return x*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.5)*.7
def viento(d):t=T(d);return fil(R(t),250,1100)*(.5+.5*np.sin(2*np.pi*.6*t))*np.sin(np.pi*t/d)
def sirena(d):t=T(d);return np.tanh(2*np.sin(2*np.pi*np.cumsum(700+260*np.sign(s2(2.5,t)))/sr))*np.sin(np.pi*np.minimum(1,t/d))**.3
def tic():t=T(.05);return s2(1900,t)*np.exp(-t*90)
def pito(x=1):t=T(.13);return s2(1000,t)*np.sin(np.pi*t/.13)*.6
def raya(d=.5,a=250,b=900):t=T(d);return np.sin(2*np.pi*(a*t+(b-a)*t*t/2/d))*np.sin(np.pi*t/d)**.6
F=[]
f=lambda x,t,g:F.append((x,t,g))
if V=='uvas':
    f(papel(.8),B[0]+.45,.5);f(pop(),B[0]+1.2,.3)
    for i in range(4):f(pop(),B[1]+.1+i*.38,.35);f(papel(.3),B[1]+.1+i*.38,.35)
    for i in range(6):f(paso(),B[1]+.1+i*.33,.2)
    f(raya(.35,300,600),B[2]+.5,.25);f(raya(.3,350,700),B[2]+.75,.2);f(ale(3.2),B[3],.3);f(golpe(),B[3]+.85,.4);f(brillo(),B[4]+.1,.12)
    f(ale(2.6),B[5],.22)
    for k in(.69,1.69):f(boing(),B[5]+k,.4);f(papel(.3),B[5]+k,.5)
    f(papel(1.6),B[6]+.2,.3);f(brillo((523,622,740,880)),B[6]+1.2,.07)
    for i in range(7):f(tic(),B[7]+i*.5,.22)
    f(viento(2.4),B[8],.5);f(golpe(),B[8]+.05,.25);f(papel(.5),B[9]-.05,.6);f(brillo(),B[9]+.4,.14);f(viento(1.6),B[10],.2)
    for i in range(5):f(paso(),B[10]+.1+i*.33,.22)
    for i in range(3):f(camp(660),B[11]+i*.9,.13)
    f(bum(),B[11]+.15,.2);f(bum(),B[11]+.95,.2);f(papel(.5),B[12]+.8,.3)
if V=='bola':
    f(cohete(),B[1]+.6,.45);f(gente(1.4),B[0]-.1,.45)
    [f(bum(),x,.28) for x in(.02,.32,.82)]
    f(viento(2.2),B[0]+1.1,.35);f(golpe(),B[0]+1.25,.45);f(raya(.5,700,250),B[0]+1.25,.2);[f(bum(),B[1]-.35+i*.42,.2) for i in range(1,7)]
    f(gente(3.1),B[2],.22)
    for i in range(6):f(bum(),B[2]+i*.45,.16)
    f(fiu(),B[3]+1.0,.4);f(golpe(),B[3]+1.27,.7);f(raya(.9,1000,350),B[2]+1.7,.14);t=T(.45);f(fil(np.sign(s2(2300+80*np.sign(s2(35,t)),t)),1500,4000)*np.exp(-t*3),B[3]+.05,.12)
    for i in range(9):f(paso(),B[4]+.1+i*.38,.28)
    f(raya(.35,300,600),B[5]+.05,.25);f(raya(.3,350,720),B[5]+.25,.2);f(brillo(),B[6]+.35,.12);f(raya(1.0,900,300),B[6]+.8,.16);f(fiu(),B[7]-.05,.4);f(golpe(),B[7]+.02,.4)
    f(golpe(),B[7]+1.25,.45);f(pop(),B[7]+2.35,.4);f(brillo(),B[7]+2.55,.16);f(viento(4.4),B[9],.18);f(raya(.42,1200,300),B[9]+2.12,.25);f(golpe(),B[9]+2.5,.5)
    for i in range(9):f(tic(),B[9]+.2+i*.45,.18)
    for i in range(4):f(fil(R(T(.5)),300,1200)*np.sin(np.pi*T(.5)/.5),B[10]+.1+i*.9,.3)
    f(golpe(),B[10]+1.55,.35);f(gente(3.2),B[11]-.05,.55)
    for i in range(4):f(bum(),B[11]+.05+i*.4,.25)
    f(gente(2.8),B[12],.18);f(brillo(),B[12]+.3,.12);f(fil(R(T(1.6)),2500,8000),B[13]+.7,.05)
if V=='diciembre':
    f(raya(.5,300,800),B[0]+.1,.3);f(raya(.5,500,1400),B[0]+.9,.35);f(pop(),B[1]+.02,.3);f(fiu(.3),B[1]+1.15,.5);f(golpe(),B[1]+1.3,.5)
    for i in range(3):f(pop(),B[2]+.2+i*.16,.4)
    for k in(0,1.25,2.15):f(papel(.25),B[3]+k-.05,.5);f(golpe(),B[3]+k,.35)
    f(fiu(.4),B[4]+.5,.6);f(golpe(),B[4]+.85,.6);f(pop(),B[4]+1.0,.4)
    for i in range(3):f(raya(.3,300+60*i,600+90*i),B[5]+.05+i*.2,.22)
    for i,q in enumerate((392,523,659)):t=T(.5);f(fil(np.sign(s2(q,t))*np.exp(-t*3),200,2500),B[6]-.05+i*.12,.2)
    f(pop(),B[7]+1.7,.5)
    for i in range(9):f(pop(),B[7]+2.7+i*.15,.28)
    f(viento(3.8),B[8]-.05,.6);f(golpe(),B[9]+1.0,.45)
    for i in range(9):f(papel(.2),B[9]+.1+i*.1,.3)
    f(brillo((523,659,784,1046)),B[10]+.95,.1)
    for k in(2.35,3.05):f(fiu(.25),B[10]+k-.15,.4);f(golpe(),B[10]+k+.18,.5);f(brillo(),B[10]+k+.15,.1)
    f(fiu(.5),B[11]+.5,.6);f(golpe(),B[11]+.95,.5)
    for i in range(3):f(papel(.2),B[12]+.28+i*.15,.45)
    f(papel(.25),B[12]+.72,.5);f(raya(.3,400,250),B[12]+1.4,.2)
if V=='helado':
    t=T(.22);f(fil(R(t),700,4500)*np.exp(-t*20),B[0]+.18,.8);f(cris(.5),B[0]+1.38,.6);f(bum(),B[0]+1.42,.5);f(brillo((1568,1976,2349)),B[0]+1.45,.12)
    f(cris(1.2),B[1]-.05,.5);f(viento(1.7),B[1]-.05,.4);f(golpe(),B[2]-.02,.5);f(pop(),B[2]+.55,.45);f(brillo((523,659,784,1046)),B[2]+.75,.12)
    f(golpe(),B[3]+.15,.35);f(raya(.35,350,720),B[2]+2.15,.22);f(pop(),B[3]+2.4,.4);f(fiu(.3),B[3]+3.05,.5);t=T(.09);f(fil(R(t),600,5000)*np.exp(-t*60),B[3]+3.25,.8)
    for i in range(9):t=T(.12);f(s2(300+rg.rand()*500+900*t,t)*np.sin(np.pi*t/.12),B[4]+1.4+i*.27,.14)
    for i in range(4):f(cris(.15),B[4]+.4+i*.9,.2)
    for i in range(9):f(pito(),B[5]+.15+i*.35,.13)
    for i in range(5):f(golpe(),B[6]+.1+i*.32,.35)
    f(raya(.4,150,700),B[6]+1.5,.45);f(golpe(),B[6]+1.65,.8);t=T(2.3);f(fil(R(t),150,900)*np.sin(np.pi*t/2.3)**.5,B[7]-.05,.55)
    f(raya(.4,300,650),B[8]+.05,.2);f(pop(),B[8]+.5,.4);f(sirena(1.45),B[8]+1.85,.13)
    for i in range(8):f(golpe(),B[9]+.05+i*.33,.4)
    f(boing(),B[9]+1.8,.4);f(raya(.7,800,200),B[10]+.1,.2);t=T(.7);f(fil(R(t),400,2500)*np.sin(np.pi*t/.7)**2,B[10]+1.1,.5);f(pop(),B[11]+1.95,.5);f(brillo(),B[11]+2.1,.14);f(pop(),B[12]+.05,.3)
for x,t,g in F:pon(fx,x,t,g)
a,s=sf.read(f'{V}.wav');pon(v,resample_poly(a,sr//s,1),0)
# música propia por video
def piz(q,d=.5):t=T(d);return (s2(q,t)+.5*s2(2*q,t)+.2*s2(3*q,t))*np.exp(-t*8)
def cel(q,d=1.1):t=T(d);return (s2(q,t)+.3*s2(4*q,t)*np.exp(-t*12))*np.exp(-t*4)
H=lambda n:440*2**((n-69)/12)
P={'uvas':(.25,[(48,52,55),(53,57,60),(55,59,62),(48,52,55)],piz,[72,0,76,74,0,72,67,0,69,0,72,0,71,67,0,0]),'bola':(.235,[(45,52,57),(53,57,60),(48,52,55),(55,59,62)],piz,[76,0,0,74,72,0,71,0,72,74,0,76,0,0,69,0]),'diciembre':(.27,[(45,52,57),(50,53,57),(52,56,59),(45,52,57)],cel,[81,0,84,0,83,81,0,76,0,77,0,76,74,0,72,0]),'helado':(.22,[(48,52,55),(45,48,52),(53,57,60),(55,59,62)],cel,[84,0,79,0,81,84,0,0,83,0,79,76,0,79,0,0])}[V]
bp,ac,ins,me=P
for i in range(int(D/bp)):
    c=ac[(i//8)%4]
    if i%4==0:pon(mu,piz(H(c[0]-0 if i%8==0 else c[2]-12)),i*bp,.6)
    if i%4==2:
        for n in c:pon(mu,piz(H(n+12),.3),i*bp,.16)
    if (i//32)%2==0 or i%2==0:
        n=me[i%16]
        if n:pon(mu,ins(H(n),.6),i*bp,.2)
    t=T(.05)
    if i%2:pon(mu,fil(R(t),6000)*np.exp(-t*90),i*bp,.05)
fx=np.tanh(fx*.34*2.2)/2.2/.34
r=np.sqrt(np.mean(v[np.abs(v)>.01]**2));v*=.13/r
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same'));duck=1-.45*np.minimum(1,e/.08)
x=(v+fx*.34+mu*.16*duck)[:int(D*sr)];x[-int(.12*sr):]*=np.linspace(1,.6,int(.12*sr));sf.write(f'mezcla_{V}.wav',np.tanh(x*1.1),sr)
q=(fx*.34)[:len(x)];print(V,'voz',round(20*np.log10(.13),1),'efectos rms',round(20*np.log10(np.sqrt(np.mean(q**2))),1),'pico',round(float(np.abs(x).max()),2))
