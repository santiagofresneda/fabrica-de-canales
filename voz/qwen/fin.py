import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0,'/home/claude/vn/voz');import personaje as P,oido
S={'F_2':'F - El amigo irreverente','G_2':'G - El sarcastico carismatico','H_3':'H - El curioso contagioso','I_4':'I - El personaje definitivo'}
G=open('q/guion.txt').read()
for k,n in S.items():
    x=resample_poly(sf.read(f'q/v/{k}.wav',dtype='float32')[0],2,1).astype('f');e=20*np.log10(np.abs(x[-960:]).max()+1e-6)
    y=P.limpia(x,48000,baja=8,largo=(0,1),borde=.08);y=np.concatenate([y,np.zeros(9600,'f')])
    m=P.maestro(y,48000,f'q/final/{n}.mp3')
    import subprocess;z=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f'q/final/{n}.mp3','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'<f4')
    j=P.juez(z,48000,G);d=np.abs(np.diff(z));print(n,m,'cola dB',round(float(e)),'dur',j['dur'],'err',j['error'],'ppm',j['ppm'],'rango',j['rango'],'graves',j['graves'],'salto',round(float(d.max()),2),'|',j['oido'][-70:])
