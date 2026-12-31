"""Acabado de la voz (igual en todos los videos): limpia, da cuerpo y claridad de celular, controla eses y picos. Suave a propósito."""
import subprocess,tempfile,os,json,re,numpy as np,soundfile as sf
def cadena(sr):
    f=['highpass=f=70','equalizer=f=230:t=q:w=1.1:g=-2','equalizer=f=120:t=q:w=1:g=1.2','equalizer=f=3000:t=q:w=1.2:g=2.2','equalizer=f=450:t=q:w=1.4:g=-1','deesser=i=0.28:m=0.5:f=0.5','acompressor=threshold=-21dB:ratio=2.2:attack=12:release=140:makeup=2:knee=5']
    if sr>=40000:f.append('treble=g=1.5:f=9000')
    return ','.join(f)
def voz(x,sr,lufs=-16.0):
    """voz limpia lista para mezclar (o para una muestra sin música con lufs=-14)"""
    d=tempfile.mkdtemp();a,b=d+'/a.wav',d+'/b.wav';sf.write(a,x,sr,subtype='FLOAT');subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',a,'-af',cadena(sr),'-c:a','pcm_f32le',b],check=True)
    m=mide(b);g=lufs-m['I'];subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',b,'-af',f'volume={g:.2f}dB,aresample={sr*4},alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample={sr}','-c:a','pcm_f32le',a],check=True)
    y,_=sf.read(a,dtype='float32');y=y[:len(x)];return np.pad(y,(0,len(x)-len(y)))
def mide(f):
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',f,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(re.findall(r'\{[^{}]*\}',r)[-1]);return {'I':float(j['input_i']),'TP':float(j['input_tp']),'LRA':float(j['input_lra'])}
