import sys,numpy as np,soundfile as sf,json
sys.path.insert(0,'/home/claude/vn/voz');import aura,oido
R=lambda f:sf.read(f+'.wav',dtype='float32')[0];sr=48000
def medio(x,a,b):
    """punto más callado entre a y b"""
    n=480;s=x[int(a*sr):int(b*sr)];e=[np.abs(s[i:i+n]).max() for i in range(0,len(s)-n,n)];k=int(np.argmin(np.convolve(e,np.ones(9),'valid')))+4;print('corte',a+k*.01,'nivel',round(float(e[k]),5));return int(a*sr)+k*n
B=R('B');B2=R('B2');c=medio(B,9.2,9.7);d=medio(B2,len(B2)/sr-.2,len(B2)/sr)
rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean());b=np.concatenate([B2*(rms(B)/rms(B2)),B[c:]])
G=R('G');g=np.concatenate([G[:medio(G,4.3,4.65)],G[medio(G,5.3,5.7):]])
def une(*p):
    o=p[0]
    for y in p[1:]:
        n=720;r=np.linspace(0,1,n);o=np.concatenate([o[:-n],o[-n:]*(1-r)+y[:n]*r,y[n:]])
    return o.astype('f')
C=R('C');A=R('A');ga=g;G0=G
i1,i2,i3,i4,i5=medio(G,1.1,1.6),medio(G,4.3,4.65),medio(G,5.3,5.7),medio(G,9.0,9.45),medio(G,10.8,11.1)
g=une(C[:medio(C,1.05,1.5)]*(rms(G)/rms(C)),G[i1:i2],G[i3:i4],A[medio(A,7.2,7.6):medio(A,8.9,9.35)]*(rms(G)/rms(A)),G[i5:])
D=R('D');Q=R('E');d1=D[medio(D,10.36,10.62):medio(D,15.05,15.3)];q1=Q[medio(Q,12.53,12.66):medio(Q,17.87,18.07)]
d=une(D[:medio(D,10.36,10.62)],q1*(rms(d1)/rms(q1)),D[medio(D,15.05,15.3):])
V={'A':(R('A'),.55,'A - El amigo curioso'),'B':(b,.85,'B - El sarcastico inteligente'),'C':(R('C'),.8,'C - El contador de historias'),'D':(d,.4,'D - El cientifico rebelde'),'E':(g,.65,'E - El personaje de Ah por eso'),'E2':(R('R'),.7,'E extra - El personaje con risas')}
for k,(x,t,n) in V.items():
    y=aura.pausas(x,sr,t);sf.write(f'f{k}.wav',y,sr,'PCM_24');print(k,round(len(x)/sr,1),'→',round(len(y)/sr,1),aura.termina(y,sr,f'sal/{n}.mp3'))
