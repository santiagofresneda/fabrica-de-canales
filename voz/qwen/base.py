import sys;sys.path.insert(0,'/home/claude/vn/voz')
from qvd import *
from normaliza import fonetica
import copy
m=carga('hf/qbase');R=fonetica(open('q/g1.txt').read().strip())
def ref(f):return m.create_voice_clone_prompt(ref_audio=f,ref_text=R)[0]
CAN=ref('q/d/a_11.wav');P={k:CAN for k in 'FGHI'};K={'F':dict(temperature=.95),'G':dict(temperature=.75,top_p=.9),'H':dict(temperature=1.05),'I':{}}
T={'F':"A ver, ¡espera! ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano? ¿Y la otra? ¡Casi intacta! ¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis. ¡Y el hombre decidió comprobarlo! Después de cincuenta años, ¿qué encontró? ¡Ninguna diferencia aparente entre sus manos! O sea, cincuenta años de investigación científica para poder decirle a su mamá: ¿Viste? Ah, ¡por eso!",
'G':"A ver, espera. ¿Este tipo se pasó cincuenta años tronándose los dedos, de una sola mano? ¿Y la otra? Casi intacta. ¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis. Y el hombre, decidió comprobarlo. Después de cincuenta años, ¿qué encontró? Ninguna diferencia aparente entre sus manos. O sea, cincuenta años de investigación científica, para poder decirle a su mamá: ¿Viste? Ah, por eso.",
'H':"¡A ver, espera! ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano? ¿Y la otra? ¡Casi intacta! ¿Y sabes por qué? ¡Porque su mamá le dijo que eso le iba a dar artritis! ¡Y el hombre decidió comprobarlo! Después de cincuenta años, ¿qué encontró? ¡Ninguna diferencia aparente entre sus manos! ¡O sea, cincuenta años de investigación científica para poder decirle a su mamá: ¿Viste?! ¡Ah, por eso!"}
T['I']="A ver, ¡espera! ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano? ¿Y la otra? Casi intacta. ¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis. ¡Y el hombre decidió comprobarlo! Después de cincuenta años, ¿qué encontró? ¡Ninguna diferencia aparente entre sus manos! O sea, cincuenta años de investigación científica, para poder decirle a su mamá: ¿Viste? Ah, ¡por eso!"
for s in eval(sys.argv[1]):
    for k in sys.argv[2]:
        torch.manual_seed(s);a=time.time()
        with torch.inference_mode():w,sr=m.generate_voice_clone(text=fonetica(T[k]),language='Spanish',voice_clone_prompt=[P[k]],**K[k])
        n=f'q/v/{k}_{s}.wav';sf.write(n,w[0],sr);print(n,round(len(w[0])/sr,1),'s en',round(time.time()-a),flush=True)
