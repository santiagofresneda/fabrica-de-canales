import os,sys;os.environ['MALLOC_ARENA_MAX']='2'
from dirige import *
import pausas,personaje as P,subprocess
A=Actor();SR=48000
sig=lambda n:torch.load(f'q/j/f2_{n}.pt',weights_only=False)
def km(nom,n):
    c=pickle.load(open(f'q/j/{nom}.pkl','rb'))[:-1];f=sig(n)[1];w=A.oye([x for _,x in c]+[f]);k=int(sum(len(x) for _,x in c)/(sum(len(x) for _,x in c)+len(f))*len(w));return U(w[:k]),U(w[k:])
def jl(nom,n):
    x=U(sf.read(f'q/j/{nom}.wav',dtype='float32')[0]);Z=[z for z in P.zonas(x,SR) if z[0]>0 and z[1]<len(x)-int(.35*SR)];L,o=oido.oye(x,SR);t=L[-8][1]   # 'a' de «Ah» (ahporeso = 8 letras)
    z=min(Z,key=lambda z:abs(z[1]/SR-(t-.15)));print(nom,'corte',round(z[0]/SR,2),round(z[1]/SR,2),'Ah en',round(t,2));return x[:z[0]+int(.06*SR)],U(sf.read(f'q/j/f2_{n}.wav',dtype='float32')[0])
def act(x,izq=.03,der=.10):
    e=np.abs(x);n=480;m=np.array([e[i:i+n].max() for i in range(0,len(x),n)]);i=np.where(m>m.max()*.02)[0];a=max(0,i[0]*n-int(izq*SR));b=min(len(x),(i[-1]+1)*n+int(der*SR));y=x[a:b].copy();k=int(.012*SR);y[:k]*=np.linspace(0,1,k);k=int(.05*SR);y[-k:]*=np.linspace(1,0,k);return y
rms=lambda s:np.sqrt((s[np.abs(s)>.02]**2).mean())
g=lambda a,b,c,d,e:f"A ver,{{.1}} espera.{{{a}}} ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano?{{.2}} ¿Y la otra?{{{b}}} Casi intacta.{{.36}} ¿Y sabes por qué?{{.2}} Porque su mamá le dijo que eso le iba a dar artritis.{{.22}} Y el hombre decidió comprobarlo.{{{c}}} Después de cincuenta años,{{.1}} ¿qué encontró?{{{d}}} Ninguna diferencia aparente entre sus manos.{{.34}} O sea,{{.14}} cincuenta años de investigación científica{{.1}} para poder decirle a su mamá:{{{e}}} ¿Viste?"
V={'J':('J - F humanizada',jl,'J_22','descubrimiento_01',g(.18,.34,.36,.45,.3),.42),'K':('K - F con humor inteligente',km,'K','sarcasmo_10',g(.3,.5,.46,.6,.45),.6),
'L':('L - F espontanea',jl,'L_43','complice_02',g(.2,.3,.3,.55,.25),.4),'M':('M - Candidato definitivo',km,'M','descubrimiento_12',g(.16,.42,.4,.62,.42),.55)}
G=open('q/guion.txt').read()
def lee(f):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'<f4')
for k,(n,fn,a,s,gu,gap) in V.items():
    x,f=fn(a,s);x=act(pausas.pausa(x,SR,gu,ver=True));f=act(f,.02,.2);f=f*min(1.3,rms(x)/rms(f))
    y=np.concatenate([x,np.zeros(max(0,int((gap-.15)*SR)),'f'),f,np.zeros(int(.15*SR),'f')]).astype('f');sf.write(f'q/fin2/{k}.wav',y,SR);m=P.maestro(y,SR,f'q/fin2/{n}.mp3');z=lee(f'q/fin2/{n}.mp3');j=P.juez(z,SR,G,A.h);print(n,m,{q:j[q] for q in('error','faltan','sobran','dur','ppm','rango','identidad','respiros','pausa_max','graves')},'|',j['oido'][-40:],flush=True)
for n,s in (('Cierre 1 - Descubrimiento divertido','descubrimiento_12'),('Cierre 2 - Sarcasmo sutil','sarcasmo_10'),('Cierre 3 - Revelacion complice','complice_02')):
    f=act(U(sf.read(f'q/j/f2_{s}.wav',dtype='float32')[0]),.02,.2);print(n,P.maestro(np.concatenate([np.zeros(9600,'f'),f,np.zeros(14400,'f')]),SR,f'q/fin2/{n}.mp3'),round(len(f)/SR,1),flush=True)
