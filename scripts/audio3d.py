# voz + música + efectos (soplo suave en cada cambio de plano y golpe grave en los rótulos) -> loudnorm
import os,sys,subprocess,numpy as np,soundfile as sf
sys.argv=[sys.argv[0],'hoja','0']+sys.argv[1:]; out=sys.argv[3]; ns={'__name__':'x'}; src=open('v.py').read(); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); exec(compile(src,'v.py','exec'),ns)
args=src[src.index('Video('):src.index('.main()')]; V=eval(args,ns); SR=48000; N=int(V.fin*SR); fx=np.zeros(N+SR,np.float32); rg=np.random.RandomState(3)
from scipy.signal import butter,lfilter
for i,(a,b,f) in enumerate(V.pl):
    if i==0: continue
    n=int(.28*SR); w=rg.randn(n)*np.sin(np.linspace(0,np.pi,n))**2; bb,aa=butter(2,[500/(SR/2),(2200+900*(i%3))/(SR/2)],'band'); w=lfilter(bb,aa,w)*.10
    s=max(0,int((a-.12)*SR)); fx[s:s+n]+=w[:len(fx)-s]
    if f.__closure__ and f.__name__=='f' and i%3==0:
        n=int(.5*SR); t=np.arange(n)/SR; g=.30*np.exp(-t*9)*np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*22))/22*4)); s=int((a+.05)*SR); fx[s:s+n]+=g[:len(fx)-s]
sf.write('fx.wav',fx[:N],SR); d=V.fin
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'musica.py'),str(d+4)],check=True,stdout=subprocess.DEVNULL)
subprocess.run(f"ls parte*.mp4 | sort -V | sed 's/^/file /' > l.txt; ffmpeg -nostdin -y -v error -f concat -safe 0 -i l.txt -i narracion.wav -i musica.wav -i fx.wav -filter_complex \"[1:a]aresample=48000,volume=1.6,apad[v];[2:a]aresample=48000,volume=0.12[m];[3:a]volume=0.8[f];[v][m][f]amix=inputs=3:duration=longest:normalize=0,atrim=0:{d},loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]\" -map 0:v -map '[a]' -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest '{out}'",shell=True,check=True)
subprocess.run(f"ffprobe -v error -show_entries format=duration,size -of csv=p=0 '{out}'; ffmpeg -nostdin -i '{out}' -af volumedetect -vn -f null - 2>&1 | grep -E 'mean|max'",shell=True)
