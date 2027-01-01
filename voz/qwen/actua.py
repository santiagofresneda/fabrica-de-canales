import sys;sys.path.insert(0,'/home/claude/vn/voz')
from qvd import *
from normaliza import fonetica
import os
def guarda(refs,dst):
    """refs: {nombre:(wav,texto)} → prompts con la identidad"""
    m=carga('hf/qbase');torch.save({k:m.create_voice_clone_prompt(ref_audio=w,ref_text=fonetica(t))[0].__dict__ for k,(w,t) in refs.items()},dst)
def actua(m,texto,instr,p,sem,nom,icl=True,**k):
    """Identidad (p) + instrucción actoral en la misma generación."""
    torch.manual_seed(sem);a=time.time();T=m._tokenize_texts
    v=dict(ref_code=[p['ref_code'] if icl else None],ref_spk_embedding=[p['ref_spk_embedding']],x_vector_only_mode=[not icl],icl_mode=[icl])
    g=m._merge_generate_kwargs(**k);ids=T([m._build_assistant_text(fonetica(texto))])
    with torch.inference_mode():
        c,_=m.model.generate(input_ids=ids,instruct_ids=[T([m._build_instruct_text(instr)])[0]] if instr else None,ref_ids=[T([m._build_ref_text(p['ref_text'])])[0]] if icl else None,voice_clone_prompt=v,languages=['Spanish'],non_streaming_mode=True,**g)
        c=c[0];n=0
        if icl:n=p['ref_code'].shape[0];c=torch.cat([p['ref_code'].to(c.device),c],0)
        w,sr=m.model.speech_tokenizer.decode([{'audio_codes':c}]);w=w[0]
        if n:w=w[int(n/c.shape[0]*len(w)):]
    sf.write(nom,w,sr);print(nom,round(len(w)/sr,1),'s en',round(time.time()-a),flush=True)
