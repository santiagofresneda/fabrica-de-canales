from kokoro_onnx import Kokoro
import soundfile as sf, os, numpy as np
k=Kokoro(os.path.expanduser("~/kokoro/kokoro-v1.0.onnx"),os.path.expanduser("~/kokoro/voices-v1.0.bin"))
a,sr=k.create("Ah... ¡por eso ya no son de gas!",voice="em_alex",speed=1.0,lang="es")
v,_=sf.read("voz.wav")
sf.write("final.wav",a,sr); print(len(a)/sr,sr,len(v)/sr)
# envolvente por 1/30 s para ver pausas
for n,x in(("voz",v),("final",a)):
    h=sr//10; print(n,[int(1000*np.sqrt(np.mean(x[i:i+h]**2))) for i in range(0,len(x),h)])
