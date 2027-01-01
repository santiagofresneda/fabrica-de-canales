"""Aura-2 (Deepgram) por la cuota gratis de Workers AI.
El audio lo genera el Worker servicios/imagenes (src/voces.js) a partir de la tabla D1 voz_pedidos; aquí solo se arma y se termina.
  1) INSERT INTO voz_pedidos(nombre,voz,texto)   2) esperar al reloj (cada 15 min)   3) SELECT n,datos FROM voz_audio WHERE pedido=? ORDER BY n  (guardado como JSON)
  4) python3 voz/aura.py resultado.json salida.mp3 [lufs]
Tope: 3.600 caracteres al día (10.000 neuronas gratis, compartidas con las imágenes)."""
import sys,json,base64,subprocess,tempfile,os,re,numpy as np,soundfile as sf
def lee(j):
    r=sorted(json.load(open(j))[0]['results'],key=lambda x:x['n']);b=base64.b64decode(''.join(x['datos'] for x in r));sr=48000  # pedir 24 kHz: a 48 kHz el servicio interpola en línea recta y mete siseo. El FLAC llega en flujo, sin duración; desde el 1-ene se pide WAV de 24 kHz: se decodifica con ffmpeg
    return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','-','-ac','1','-ar',str(sr),'-f','f32le','-'],input=b,capture_output=True,check=True).stdout,'<f4').copy(),sr
def pausas(x,sr,tope=.7,borde=.12):
    """Acorta solo silencios reales; nunca toca la voz (deja 60 ms a cada lado)."""
    n=int(.01*sr);e=np.array([np.abs(x[i:i+n]).max() for i in range(0,len(x),n)]);q=e<e.max()*.006;o=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        s=x[i*n:j*n]
        if q[i]:
            m=int((borde if i==0 or j==len(q) else tope)*sr)
            if len(s)>m:s=s[-m:] if i==0 else np.concatenate([s[:m//2],s[-(m-m//2):]])
        o.append(s);i=j
    return np.concatenate(o)
def termina(x,sr,sal,lufs=-16):
    """Ganancia lineal hasta el volumen pedido y limitador de picos; sin efectos ni cambio de velocidad."""
    w=tempfile.mktemp('.wav');sf.write(w,x,sr,'PCM_24')
    def mide(f):return json.loads(re.search(r'\{[^{}]+\}\s*$',subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',f,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr).group())
    g=lufs-float(mide(w)['input_i'])
    for _ in range(3):
        subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',w,'-af',f'highpass=f=60,volume={g:.2f}dB,alimiter=limit=0.84:level=false:attack=4:release=60','-ar','48000','-b:a','192k',sal],check=True);m=mide(sal);d=lufs-float(m['input_i'])
        if abs(d)<.2:break
        g+=d
    os.remove(w);return dict(lufs=float(m['input_i']),pico=float(m['input_tp']))
if __name__=='__main__':
    x,sr=lee(sys.argv[1]);print(termina(pausas(x,sr),sr,sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else -16))
