import sys;sys.path.insert(0,'/home/claude/vn/voz')
from qvd import *
from normaliza import fonetica
m=carga('hf/qvd');T=fonetica(open('q/g1.txt').read().strip())
D={'a':"Voz masculina grave de barítono, hombre colombiano de 32 años, tono bajo y cálido, con cuerpo y un leve roce rasposo. Español latinoamericano neutro. Conversa con un amigo de confianza: relajado, pícaro, con la sonrisa puesta. Se sorprende de verdad con algo absurdo, pero sin subir a tonos agudos; baja la voz en los momentos de complicidad. Ritmo ágil, entonación variada y espontánea, como en una charla real.",
'b':"Hombre latino de 33 años con voz grave, cálida y masculina, ligeramente ronca. Humor seco e inteligente, sarcasmo elegante. Habla relajado y cercano, como quien cuenta un chisme increíble entre amigos, aguantándose la risa. Tono bajo estable, con subidas cortas de incredulidad. Español latinoamericano natural, nada de locutor."}
for s in (11,12,13,14,15):
    for k,i in D.items():di(m,T,i,s,f'q/d/{k}_{s}.wav')
