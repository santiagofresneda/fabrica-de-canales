import torch,time,sys,json,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
def carga(p):
    t=time.time();m=Qwen3TTSModel.from_pretrained(p,device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');print('carga',round(time.time()-t),flush=True);return m
def di(m,t,ins,sem,nom,**k):
    torch.manual_seed(sem);a=time.time()
    with torch.inference_mode():w,sr=m.generate_voice_design(text=t,language='Spanish',instruct=ins,**k)
    sf.write(nom,w[0],sr);print(nom,round(len(w[0])/sr,1),'s en',round(time.time()-a),flush=True)
if __name__=='__main__':
    m=carga('hf/qvd');T="A ver, ¡espera! ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano? ¿Y la otra? Casi intacta."
    I="Hombre colombiano de unos 30 años, voz cálida y ligeramente grave, con una sonrisa que se nota al hablar. Habla en español latinoamericano neutro, con seseo. Le cuenta a un amigo, en confianza, algo absurdo que acaba de descubrir: incrédulo, divertido, aguantándose la risa. Ritmo conversacional y ágil, entonación muy variada y espontánea. Nada de locutor."
    di(m,T,I,1,'q/p1.wav')
