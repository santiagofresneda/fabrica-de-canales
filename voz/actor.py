#!/usr/bin/env python3
"""El personaje de «Ah, por eso» (voz M + firma 3, elegidas por Santiago el 1-ene-2027).
partitura(): lee el guion y decide gancho, sorpresa, suspenso, revelación, ironía, remate y firma.
bloques(): genera con Qwen3-TTS CustomVoice (Apache 2.0) cada bloque OYENDO lo anterior, varias tomas por bloque, y elige la que cumple la intención.
Dos papeles en un archivo: importado = director (Python normal); con --obrero = genera dentro del entorno con torch (se reinicia solo si crece la memoria)."""
import os,sys,json,re,subprocess,time
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
REPO='Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice';ID=AQ+'/qwen/id.pt';FIRMA=AQ+'/firma.wav'
CASA=os.environ.get('VOZ_ACTOR',os.path.expanduser('~/voz_actor'))
B="Young Latin American man telling a close friend something absurd he just found out. "
# intención → instrucción y perfil buscado (ritmo letras/s, tono en semitonos sobre 125 Hz, rango en semitonos)
AC={'gancho':("Just found out, genuinely stunned, energetic, words tumbling out.",dict(ritmo=17,tono=4,rango=13)),
'sorpresa':("Amused disbelief, trying not to laugh.",dict(ritmo=15,tono=3,rango=12)),
'incredulidad':("Skeptical disbelief, eyebrow raised, amused.",dict(ritmo=16,tono=2,rango=12)),
'asombro':("Delighted fascination, emphasis on the surprising word.",dict(ritmo=14,tono=3,rango=12)),
'curiosidad':("Genuinely curious, playful question to a friend.",dict(ritmo=15,tono=2,rango=12)),
'complicidad':("Leans in, lowers his voice, complicit, quick.",dict(ritmo=17,tono=0,rango=10)),
'intriga':("Lowers his voice, intrigued, as if sharing a secret.",dict(ritmo=14,tono=0,rango=10)),
'suspenso':("Slows down, builds suspense.",dict(ritmo=12,tono=0,rango=10)),
'revelacion':("The reveal: clear, delighted, strong emphasis on the key word.",dict(ritmo=13,tono=1,rango=12)),
'humor':("Dry deadpan punchline, enjoying the joke.",dict(ritmo=13,tono=-1,rango=10)),
'ironia':("Clever irony, enjoying the joke, audible smile.",dict(ritmo=15,tono=1,rango=13)),
'explicacion':("Explains it simply to his friend, lively and close, never like a lecture.",dict(ritmo=17,tono=1,rango=11)),
'ternura':("Softens, tender and amused, as if talking about someone he is fond of.",dict(ritmo=13,tono=0,rango=10)),
'asco':("Playfully grossed out, can't believe it, almost laughing.",dict(ritmo=14,tono=2,rango=14)),
'miedo':("Mock fear, hushed and tense, playing with it.",dict(ritmo=13,tono=-1,rango=11)),
'reto':("Dares his friend playfully, cocky half smile, direct.",dict(ritmo=15,tono=1,rango=11)),
'instruccion':("Calm, clear, close, as if sitting next to him; short and inviting.",dict(ritmo=13,tono=0,rango=9)),
'frustracion':("Comic frustration on behalf of the character, exasperated, amused.",dict(ritmo=16,tono=2,rango=13)),
'orgullo':("Mock pride, celebrating something ridiculous.",dict(ritmo=14,tono=2,rango=13)),
'nostalgia':("Warm, slower, smiling at an old memory.",dict(ritmo=12,tono=-1,rango=9)),
'remate':("Final punchline with amused complicity, smiling.",dict(ritmo=14,tono=1,rango=13))}
# el color de toda la historia: cambia la base sobre la que actúa cada frase
HI={'absurdo':("He finds this story ridiculous and loves it.",dict(tono=1,rango=1)),'misterio':("This story has a secret he can't wait to reveal; restrained, hushed.",dict(tono=-1,ritmo=-1)),'reto':("He is making his friend try something right now.",dict(ritmo=-1)),
'ironia':("The facts are ironic and he savors it, dry humor.",dict(tono=-1,ritmo=-.5)),'asombro':("He is truly fascinated by how this works.",dict(tono=1,rango=1)),'ternura':("He has a soft spot for who this happened to.",dict(tono=-.5,ritmo=-1)),'asco':("This is gross and he enjoys telling it.",dict(rango=2,tono=.5)),'fracaso':("Everything keeps going wrong in this story and he enjoys each failure.",dict(ritmo=1,rango=1))}
es_firma=lambda t:bool(re.fullmatch(r'\W*a+h+\W+por\s+eso+\W*',t.strip(),re.I))
def prepara():
    """entorno y modelo; se reutilizan si ya están. ~4,3 GB la primera vez"""
    py=next((p for p in(CASA+'/env/bin/python','/home/claude/voz/juez/bin/python') if os.path.exists(p) and subprocess.run([p,'-c','import qwen_tts,sherpa_onnx,scipy,soundfile'],capture_output=True).returncode==0),None)
    if not py:
        os.makedirs(CASA,exist_ok=True);subprocess.run([sys.executable,'-m','venv',CASA+'/env'],check=True);py=CASA+'/env/bin/python';subprocess.run([py,'-m','pip','install','-q','qwen-tts==0.1.1','sherpa-onnx','scipy','soundfile','huggingface_hub'],check=True,timeout=1500)
    m=next((d for d in(CASA+'/modelo','/home/claude/voz/hf/qcv') if os.path.exists(d+'/model.safetensors') and os.path.getsize(d+'/model.safetensors')>3.5e9 and os.path.exists(d+'/speech_tokenizer/model.safetensors')),None)
    if not m:
        m=CASA+'/modelo'
        for _ in range(3):
            if subprocess.run([py,'-c',f"from huggingface_hub import snapshot_download as s;s('{REPO}',local_dir='{m}')"],timeout=2400).returncode==0:break
        else:raise RuntimeError('No pude bajar el modelo: revisa que huggingface.co, *.huggingface.co y *.hf.co estén permitidos')
    return py,m
def grupos(F,mx=105):
    """frases → bloques de una sola intención; la firma y los cambios fuertes van aparte"""
    r=[]
    for i,f in enumerate(F):
        if r and not f.get('firma') and not F[r[-1][-1]].get('firma'):
            g=r[-1];a=F[g[-1]];n=sum(len(F[j]['dicho']) for j in g)+len(f['dicho']);mismo=f.get('plano')==a.get('plano');corta=mismo and (len(f['dicho'])<22 or len(a['dicho'])<22)
            if n<=mx and (f.get('antes') or 0)<.45 and (corta or f['emo']==a['emo']) and (mismo or f['emo']!='revelacion') and len(g)<3:g.append(i);continue
        r.append([i])
    return r
def critica(F,historia=None):
    """¿la partitura cuenta ESTA historia? → lista de problemas; vacía = lista para grabar"""
    E=[f['emo'] for f in F if not f.get('firma')];m=[]
    if not E:return m
    if historia not in HI:m.append('falta "historia": '+', '.join(HI))
    if any(not f.get('dirigida') for f in F if not f.get('firma')):m.append('hay frases sin "emo_voz" escrita por el director')
    if len(E)>=7 and len(set(E))<5:m.append(f'solo {len(set(E))} emociones distintas (mínimo 5)')
    k=1
    for a,b in zip(E,E[1:]):
        k=k+1 if a==b else 1
        if k==4:m.append(f'4 frases seguidas en «{b}»')
    t=max(set(E),key=E.count)
    if len(E)>=7 and E.count(t)/len(E)>.4:m.append(f'«{t}» ocupa {E.count(t)} de {len(E)} frases')
    if len(E)>=7 and not {'revelacion','asombro'}&set(E):m.append('ninguna frase es la revelación')
    if len(E)>=7 and not {'humor','ironia'}&set(E):m.append('no hay humor ni ironía')
    return m
def partitura(F,historia=None):
    G=grupos(F);r=[];ult=max([k for k,g in enumerate(G) if not F[g[0]].get('firma')] or [0])
    for k,g in enumerate(G):
        fr=[F[i] for i in g]
        if fr[0].get('firma'):r.append(dict(ix=g,firma=1,papel='firma'));continue
        e=max(fr,key=lambda f:len(f['dicho']))['emo'];papel='gancho' if k==0 else 'remate' if k==ult else e
        dirg=[f for f in fr if f.get('dirigida')]
        if dirg and papel in('gancho','remate'):papel=e if k else 'gancho' if e in('sorpresa','incredulidad','explicacion') else e
        ins,p=AC.get(papel,AC['explicacion']);hi,dp=HI.get(historia,('',{}));p={a:b+dp.get(a,0) for a,b in p.items()};ac=' '.join(dict.fromkeys(f['actua'] for f in fr if f.get('actua')))
        for f in fr:
            for a,b in (f.get('perfil') or {}).items():p[a]=b
        r.append(dict(ix=g,t=' '.join(f['dicho'] for f in fr),i=' '.join(x for x in(B.strip(),hi,ac or ins) if x),p=p,papel=papel))
    return r
def bloques(F,tomas=3,sem=7,historia=None,limite=3600,dirt=None):
    """→ [(audio 48 kHz, [índices de F], papel, informe)]"""
    import soundfile as sf,hashlib
    P=partitura(F,historia);d=dirt or CASA+'/trabajo/'+hashlib.md5(json.dumps([P,tomas,sem],ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:12];os.makedirs(d,exist_ok=True)   # mismo guion y partitura = retoma lo hecho
    json.dump(dict(plan=P,tomas=tomas,sem=sem),open(d+'/plan.json','w'),ensure_ascii=False);py,m=prepara();t=time.time();env=dict(os.environ,MALLOC_ARENA_MAX='2')
    while not os.path.exists(d+'/fin.json'):
        if time.time()-t>limite:raise RuntimeError('La voz tardó demasiado')
        a=len(os.listdir(d));c=subprocess.run([py,os.path.abspath(__file__),'--obrero',d,m],env=env,timeout=max(60,limite-(time.time()-t)),capture_output=True,text=True);print('\n'.join(l for l in c.stdout.splitlines() if l.startswith('·')),flush=True)
        if c.returncode not in(0,9) and len(os.listdir(d))==a:raise RuntimeError('obrero: '+c.stderr[-300:])
    R=json.load(open(d+'/fin.json'));o=[]
    for k,b in enumerate(P):x,_=sf.read(FIRMA if b.get('firma') else f'{d}/b{k}.wav',dtype='float32');o.append((x,b['ix'],b['papel'],R[k]))
    return o
def obrero(d,modelo):
    import torch,gc,ctypes,resource,numpy as np,oido,soundfile as sf;from scipy.signal import resample_poly;from qwen_tts import Qwen3TTSModel;from normaliza import fonetica
    torch.set_num_threads(os.cpu_count() or 2);J=json.load(open(d+'/plan.json'));P=J['plan'];U=lambda w:resample_poly(np.asarray(w,dtype='float32'),2,1).astype('f')
    m=Qwen3TTSModel.from_pretrained(modelo,device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa');T=m._tokenize_texts;p=torch.load(ID,weights_only=False)['a11'];h=np.array(json.load(open(AQ+'/identidad_personaje.json')))
    def oye(c,ctx,n=None):
        a=torch.cat([p['ref_code']]+[x for _,x in ctx],0).cpu();a=a[-n:] if n else a;z=torch.cat([a]+c,0)
        with torch.inference_mode():w,_=m.model.speech_tokenizer.decode([{'audio_codes':z}])
        return w[0],a.shape[0],z.shape[0]
    def di(t,ins,ctx,s):
        torch.manual_seed(s);rc=torch.cat([p['ref_code']]+[c for _,c in ctx],0);rt=' '.join([p['ref_text']]+[fonetica(x) for x,_ in ctx]);v=dict(ref_code=[rc],ref_spk_embedding=[p['ref_spk_embedding']],x_vector_only_mode=[False],icl_mode=[True]);g=m._merge_generate_kwargs(max_new_tokens=int(40+len(t)*1.6))
        with torch.inference_mode():c,_=m.model.generate(input_ids=T([m._build_assistant_text(fonetica(t))]),instruct_ids=[T([m._build_instruct_text(ins)])[0]],ref_ids=[T([m._build_ref_text(rt)])[0]],voice_clone_prompt=v,languages=['Spanish'],non_streaming_mode=True,**g)
        return c[0].cpu(),len(c[0])>=int(40+len(t)*1.6)-1
    def nota(w,b,cortado):
        x=U(w);t,f0=oido.tono(x,48000);v=f0[(f0>60)&(f0<330)];n=480;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);a=e>max(e.max()*.04,1e-4);hab=a.sum()/100;i=np.where(a)[0];st=12*np.log2(v/125) if len(v)>5 else np.zeros(6)
        _,o=oido.oye(x,48000);r=oido.compara(b['t'],o);q=dict(ritmo=sum(c.isalpha() for c in b['t'])/max(hab,.1),tono=float(np.median(st)),rango=float(np.percentile(st,92)-np.percentile(st,8)));dd=sum(abs(q[k]-b['p'][k])/{'ritmo':2.,'tono':2.,'rango':4.}[k] for k in b['p'])
        idn=float(h@oido.huella(x,48000)) if hab>1.5 else None;z=r['error']*25+dd+(max(0,.8-idn)*12 if idn is not None else 0)+(max(0,i[0]/100-.5)*3 if len(i) else 20)+8*cortado+4*bool(r['repite'])
        return dict(nota=round(float(z),2),error=r['error'],repite=r['repite'],faltan=r['faltan'],sobran=r['sobran'],oido=o,identidad=None if idn is None else round(idn,2),**{k:round(float(x),1) for k,x in q.items()})
    ctx=[];inf=[]
    for k,b in enumerate(P):
        if b.get('firma'):inf.append({'papel':'firma','texto':'Ah, por eso.','oido':'Ah, por eso.','faltan':[],'sobran':[],'error':0,'repite':[]});continue
        f=f'{d}/c{k}.pt'
        if not os.path.exists(f):
            C=[];s=0
            while s<J['tomas'] or (s<J['tomas']*2+1 and min(C,key=lambda c:c[0]['nota'])[0]['error']>.06):
                c,cor=di(b['t'],b['i'],ctx[-5:],J['sem']*1000+k*50+s);s+=1;w,a,z=oye([c],ctx,50);w=w[int(a/z*len(w)):];gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0)
                C.append((nota(w,b,cor) if len(w)>4800 else dict(nota=99,error=1,repite=[]),c))
            q,c=min(C,key=lambda c:c[0]['nota']);q.update(papel=b['papel'],texto=b['t'],tomas=s);torch.save((q,c),f);print('·',k,b['papel'],q['nota'],'error',q['error'],'|',b['t'],flush=True)
            rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9
            if rss>5.2 and k+1<len(P):os._exit(9)
        q,c=torch.load(f,weights_only=False);ctx.append((b['t'],c));inf.append(q)
    if ctx:
        w,a,z=oye([],ctx);L=[len(c) for _,c in ctx];u=len(w)/z;i=a-sum(L);j=0   # todo junto: sin costuras
        for k,b in enumerate(P):
            if b.get('firma'):continue
            sf.write(f'{d}/b{k}.wav',U(w[int(i*u):int((i+L[j])*u)]),48000);i+=L[j];j+=1
    json.dump(inf,open(d+'/fin.json','w'),ensure_ascii=False)
if __name__=='__main__' and '--obrero' in sys.argv:obrero(sys.argv[2],sys.argv[3])
