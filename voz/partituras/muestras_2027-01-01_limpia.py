import sys,glob,soundfile as sf,numpy as np,subprocess
sys.path.insert(0,'/home/claude/vn/voz');import aura
K={"01MuXbThN7e3":'E',"013fuwRPKe5M":'A',"012NViWtNz4C":'B',"01Kzr2RrEKw1":'C',"01X2gMEoWk5X":'D',"01WzbdGEQDRq":'G',"0157QM7fyJB3":'R',"011fmf1Vtw5C":'B1',"01LSFVaZrZqo":'B2'}
for k,f in K.items():
    x,sr=aura.lee(glob.glob(f'/tmp/claude-tool-results/*/toolu_{k}*')[0]);x=x.astype(float)
    r=[]
    for o in(0,1):   # ¿las muestras de fase contraria son el promedio de sus vecinas?
        a=x[o::2];b=x[o+1::2];n=min(len(a)-1,len(b));r.append(float(np.sqrt(np.mean((b[:n]-(a[:n]+a[1:n+1])/2)**2))/np.sqrt(np.mean(x**2))))
    o=int(np.argmin(r));print(f,'residuo',[f'{v:.5f}' for v in r],'fase',o)
    if min(r)>1e-3:print('  NO es interpolación lineal: se deja igual');y=x;s0=sr
    else:y=x[o::2];s0=24000
    sf.write('tmp.wav',y,s0,'PCM_24');subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i','tmp.wav','-af','aresample=48000:filter_size=64','-c:a','pcm_s24le',f+'.wav'],check=True)
