# E extra reparada: sin «jajaja», respiros atenuados, pausas proporcionales, −14 LUFS. Solo cortes en silencio.
import sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/vn/voz');import personaje as P,oido
x,sr=sf.read('/home/claude/voz/r3/R.wav',dtype='float32');Z=[(a/sr,b/sr) for a,b,m,r in P.zonas(x,sr)]
c=lambda t:int(sum(min(Z,key=lambda z:abs((z[0]+z[1])/2-t)))/2*sr)
print([round(c(t)/sr,2) for t in(25.25,23.9,28.9,30.1)])
a,_=sf.read('/home/claude/voz/r3/A.wav',dtype='float32');rm=lambda s:np.sqrt((s[np.abs(s)>.02]**2).mean());q=a[int(7.35*sr):int(9.1*sr)];q=q*(rm(x)/rm(q))  # misma voz: «La otra la dejó quieta» sin el «¡ja!»
y=np.concatenate([x[:c(10.7)],q,x[c(13.05):c(23.9)],x[c(25.25):c(28.9)],x[c(30.1):]])   # fuera «mmm» y «jajaja»
y=P.limpia(y,sr);print(oido.oye(y,sr)[1],round(len(y)/sr,1));sf.write('/home/claude/voz/r3/Erep.wav',y,sr)
f,_=sf.read('/home/claude/voz/r3/fir/14.wav',dtype='float32');f=f[int(.56*sr):int(1.55*sr)];f=f*(rm(y)/rm(f));n=int(.01*sr);f[:n]*=np.linspace(0,1,n);f[-n:]*=np.linspace(1,0,n)
Z=[(a,b) for a,b,m,r in P.zonas(y,sr) if a>0 and b<len(y)-int(.3*sr)];a,b=[z for z in Z if z[1]<len(y)-int(.6*sr)][-1];print('corte firma',a/sr,b/sr,oido.oye(y[b:],sr)[1])
y=np.concatenate([y[:a+(b-a)//2],np.zeros(int(.22*sr),'f'),f,np.zeros(int(.1*sr),'f')]).astype('f');print(oido.oye(y,sr)[1],round(len(y)/sr,1));sf.write('/home/claude/voz/r3/Erep.wav',y,sr)
print(P.maestro(y,sr,'/home/claude/voz/r3/s1/E extra reparada.mp3'),{k:v for k,v in P.juez(y,sr,oido.oye(y,sr)[1]).items() if k!='oido'})
for i,(k,a,b) in enumerate(((14,.5,1.6),(13,.7,2.05),(18,.5,1.8),(17,.55,2.1)),1):
    g,_=sf.read(f'/home/claude/voz/r3/fir/{k}.wav',dtype='float32');g=P.limpia(g[int(a*sr):int(b*sr)],sr);print(i,P.maestro(np.concatenate([np.zeros(int(.25*sr),'f'),g,np.zeros(int(.35*sr),'f')]),sr,f'/home/claude/voz/r3/s1/Firma {i}.mp3'))
