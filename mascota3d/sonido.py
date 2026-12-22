import numpy as np,soundfile as sf
from scipy.signal import butter,lfilter,resample_poly
sr=48000;N=int(12.7*sr);rg=np.random.RandomState(3)
def fil(x,a,b=None): 
    c=butter(2,[a/(sr/2),b/(sr/2)],'band') if b and a else butter(2,(b or a)/(sr/2),'low' if b else 'high'); return lfilter(*c,x)
v=np.zeros(N);fx=np.zeros(N);mu=np.zeros(N)
def pon(d,x,t,g=1): i=int(t*sr);x=x[:len(d)-i];d[i:i+len(x)]+=x*g
for f,t in(('voz.wav',.3),('final.wav',9.95)): a,s=sf.read(f);pon(v,resample_poly(a,2,1),t)
T=lambda d:np.arange(int(d*sr))/sr
def paso(): t=T(.12);return fil(rg.randn(len(t)),300,2600)*np.exp(-t*55)+.8*np.sin(2*np.pi*95*t)*np.exp(-t*45)
for t in(.12,.4,.68,.97,1.27,1.6,2.05): pon(fx,paso(),t,.32)
t=T(.25);pon(fx,(np.sin(2*np.pi*2100*t)+np.sin(2*np.pi*3300*t))*np.exp(-t*60)+fil(rg.randn(len(t)),800,5000)*np.exp(-t*80),4.62,.35)
t=T(.7);pon(fx,fil(rg.randn(len(t)),200,1800)*np.sin(np.pi*np.minimum(1,t/.7))**2,4.7,.5)
for i,f in enumerate((784,988,1175,1568)): t=T(1.1);pon(fx,np.sin(2*np.pi*f*t)*np.exp(-t*4),4.9+i*.06,.08)
t=T(2.9);pon(fx,fil(rg.randn(len(t)),2500,7000)*.03,4.9)
t=T(.9);z=np.sign(np.sin(2*np.pi*50*t))*(np.sin(t*47)+np.sin(t*31)>.1);pon(fx,fil(z,300,4000),6.95,.12)
t=T(.45);pon(fx,fil(rg.randn(len(t)),1500,8000)*(t/.45)**3,7.41,.5)
t=T(2.4);b=fil(rg.randn(len(t)),0,420)*np.exp(-t*2.6)*2.6+np.sin(2*np.pi*(38*t+60*(1-np.exp(-t*9))/9))*np.exp(-t*3)*1.5+fil(rg.randn(len(t)),900,7000)*np.exp(-t*13)*1.1;pon(fx,np.tanh(b*1.6),7.86,.85)
for i in range(12): t=T(.3);f=2600+rg.rand()*3500;pon(fx,np.sin(2*np.pi*f*t)*np.exp(-t*22),8.25+rg.rand()*.75,.05)
for q in(8.95,9.12,9.3): t=T(.05);pon(fx,np.sin(2*np.pi*1900*t)*np.exp(-t*90),q,.3)
t=T(.9);pon(fx,fil(rg.randn(len(t)),2500,9000)*np.exp(-t*3),9.4,.07)
# música: pizzicato de misterio, se corta con la explosión
def piz(f,d=.5): t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-t*9)
bp=.3;ba=[110,0,165,0,131,0,165,0,117,0,175,0,104,0,165,0];me=[0,440,0,523,0,494,440,0,0,466,0,587,0,415,494,0]
for i in range(int(7.5/bp)):
    if ba[i%16]: pon(mu,piz(ba[i%16]),i*bp,.5)
    if me[i%16]: pon(mu,piz(me[i%16],.35),i*bp,.22)
for i,f in enumerate((262,330,392,523)): pon(mu,piz(f,1.2),12.0+i*.05,.35)
r=np.sqrt(np.mean(v[np.abs(v)>.01]**2));v*=.13/r
x=v+fx*.42+mu*.17;x=np.tanh(x*1.1);sf.write('mezcla.wav',x,sr)
