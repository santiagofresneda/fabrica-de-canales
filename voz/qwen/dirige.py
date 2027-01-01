"""Director: interpreta una partitura por bloques con identidad fija. Cada bloque se genera OYENDO lo anterior (contexto) y se elige entre candidatos por su intención."""
import sys;sys.path.insert(0,'/home/claude/vn/voz')
from actua import *
import numpy as np,oido,pickle,gc,ctypes
def suelta():gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0)
from scipy.signal import resample_poly
U=lambda w:resample_poly(np.asarray(w,dtype='float32'),2,1).astype('f')
def mide(w):
    """ritmo (letras/s de habla), tono y rango en semitonos respecto a 125 Hz, nivel"""
    x=U(w);t,f0=oido.tono(x,48000);v=f0[(f0>60)&(f0<330)];n=480;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);a=e>max(e.max()*.04,1e-4)
    i=np.where(a)[0];st=12*np.log2(v/125) if len(v)>5 else np.zeros(6)
    return dict(habla=a.sum()/100,tono=float(np.median(st)),rango=float(np.percentile(st,92)-np.percentile(st,8)),nivel=float(20*np.log10(np.sqrt((e[a]**2).mean())+1e-6)),ini=i[0]/100 if len(i) else 9,fin=(len(e)-i[-1])/100 if len(i) else 9,sube=float(np.median(st[:max(3,len(st)//3)])-np.median(st[-max(3,len(st)//4):])))
class Actor:
    def __init__(s,modelo='hf/qcv',ident='q/id.pt'):
        s.m=carga(modelo);s.p=torch.load(ident,weights_only=False)['a11'];s.T=s.m._tokenize_texts;s.h=oido.huella(U(sf.read('q/v/F_2.wav',dtype='float32')[0]),48000)
    def cod(s,texto,instr,ctx,sem,**k):
        torch.manual_seed(sem);rc=torch.cat([s.p['ref_code']]+[c for _,c in ctx],0);rt=' '.join([s.p['ref_text']]+[fonetica(t) for t,_ in ctx])
        v=dict(ref_code=[rc],ref_spk_embedding=[s.p['ref_spk_embedding']],x_vector_only_mode=[False],icl_mode=[True]);g=s.m._merge_generate_kwargs(**{'max_new_tokens':400,**k})
        with torch.inference_mode():c,_=s.m.model.generate(input_ids=s.T([s.m._build_assistant_text(fonetica(texto))]),instruct_ids=[s.T([s.m._build_instruct_text(instr)])[0]] if instr else None,ref_ids=[s.T([s.m._build_ref_text(rt)])[0]],voice_clone_prompt=v,languages=['Spanish'],non_streaming_mode=True,**g)
        return c[0].cpu()
    def oye(s,cods,ctx=(),corto=False):
        """decodifica todo junto (identidad+contexto+nuevo) y devuelve solo lo nuevo: sin costuras"""
        a=torch.cat([s.p['ref_code']]+[c for _,c in ctx],0).cpu()
        if corto:a=a[-50:]   # para juzgar bastan 4 s de contexto
        c=torch.cat([a]+list(cods),0)
        with torch.inference_mode():w,_=s.m.model.speech_tokenizer.decode([{'audio_codes':c}])
        w=w[0];return w[int(a.shape[0]/c.shape[0]*len(w)):]
    def bloque(s,b,ctx,n,sem):
        C=[]
        for i in range(n):
            c=s.cod(b['t'],b['i'],ctx,sem*100+i,**b.get('k',{}));w=s.oye([c],ctx,True);suelta()
            if len(w)<4800:continue
            q=mide(w);_,o=oido.oye(U(w),48000);r=oido.compara(b['t'],o);L=len([x for x in b['t'] if x.isalpha()]);q['ritmo']=L/max(q['habla'],.1)
            P=b.get('p',{});d=sum(abs(q[k]-v)/{'ritmo':2.,'tono':2.,'rango':4.,'nivel':3.,'sube':4.}[k] for k,v in P.items())
            idn=float(s.h@oido.huella(U(w),48000)) if len(w)>36000 else .9
            nota=r['error']*25+d+max(0,.8-idn)*12+max(0,q['ini']-.35)*3
            C.append((nota,c,q,o,idn));print('   ',i,round(nota,2),{k:round(v,1) for k,v in q.items()},round(idn,2),o,flush=True)
        C.sort(key=lambda x:x[0]);return C
    def actua(s,plan,n,sem,nom,fijo=()):
        ctx=[];a=time.time()
        for j,b in enumerate(plan):
            if j<len(fijo):ctx.append((b['t'],s.cod(b['t'],b['i'],ctx,(sem+j)*100+fijo[j],**b.get('k',{}))));suelta();print(nom,j,'fijo',flush=True);continue
            C=s.bloque(b,ctx,n,sem+j);print(nom,j,'→',round(C[0][0],2),flush=True);ctx.append((b['t'],C[0][1]))
        w=s.oye([c for _,c in ctx]);sf.write(f'q/j/{nom}.wav',w,24000);pickle.dump(ctx,open(f'q/j/{nom}.pkl','wb'));print(nom,round(len(w)/24000,1),'s en',round(time.time()-a),flush=True);return ctx
