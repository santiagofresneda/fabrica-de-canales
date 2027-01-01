# la misma voz, cuatro historias, cuatro actuaciones (textos ya verificados de videos del canal)
import sys,json,soundfile as sf
sys.path.insert(0,'/home/claude/vn/voz');import narrador as N,maestro
H={'1 - Fracaso absurdo':('fracaso',[("Dos inventores querían papel de pared.",'explicacion',"Setting up the joke, innocent tone."),("Pegaron dos cortinas de baño con calor… y quedaron llenas de burbujas.",'incredulidad',"Can't believe the idea, amused."),("¿En la pared? Un fracaso.",'humor',"Dry, instant verdict."),("¿Para abrigar invernaderos? Otro fracaso.",'ironia',"Even drier, savoring the second failure.")]),
'2 - Misterio':('misterio',[("Cuando miras con un solo ojo… hay un hueco en lo que ves.",'intriga',"Hushed, as if revealing something forbidden."),("¿Y por qué nunca notas ese hueco?",'suspenso',"Slow, quiet, lets it hang."),("Porque tu cerebro lo rellena… con lo que hay alrededor.",'revelacion',"Whisper-close reveal, a little unsettling, fascinated.")]),
'3 - Peligro gracioso':('absurdo',[("Este helado va a atacar una cabeza.",'miedo',"Mock horror-movie narrator, hushed, playing."),("Él todavía no lo sabe.",'complicidad',"Complicit aside, feeling a bit sorry, amused."),("¡Se le congela el cerebro!",'sorpresa',"Bursts out, big energy."),("Pero ojo: el cerebro ni se enteró.",'ironia',"Drops down, dry.")]),
'4 - Ternura':('ternura',[("Tu dedo no es flojo.",'ternura',"Gently defending someone unfairly blamed."),("Está mal acompañado.",'humor',"Affectionate deadpan punchline."),("Su tendón está unido al del dedo del medio. Y como ese está doblado… no lo deja subir.",'ternura',"Kind, warm, explaining why it is not his fault.")])}
for n,(h,L) in H.items():
    F=[]
    for i,(t,e,a) in enumerate(L):
        for f in N.dirige(t,e):f.update(plano=i,historia=h,actua=a);F.append(f)
    r=N._narra([dict(f) for f in F],'personaje',1,None,[]);x=maestro.voz(r['x'],r['sr'],-14);sf.write(f'/home/claude/demo/{n}.wav',x,r['sr']);json.dump(r['informe'],open(f'/home/claude/demo/{n}.json','w'),ensure_ascii=False);print('##',n,r['informe']['dur'],r['informe']['error_total'],[(b['emociones'][0],b.get('ritmo'),b.get('tono'),b.get('rango'),b.get('identidad')) for b in r['informe']['bloques']],flush=True)
